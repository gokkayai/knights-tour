import httpx
import pytest

from backend.app import app
from knights_tour.validation import valid_tour

pytestmark = pytest.mark.anyio
case = dict(rows=5, cols=5, start=[0, 2], algorithm="rwb")


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as session:
        yield session


async def test_replay_tied_branch(client):
    assert (await client.get("/api/health")).json() == {"status": "ok"}
    response = (await client.post("/api/solve", json=dict(case, record=True))).json()
    path = []
    alternatives = 0
    for event in response["events"]:
        if event["kind"] == "VISIT":
            path.append(tuple(event["square"]))
            alternatives += event["branch"] > 0
        if event["kind"] == "BACKTRACK":
            assert path.pop() == tuple(event["square"])
        if event["kind"] == "EVALUATE_CANDIDATES":
            scores = event["scores"]
            assert event["kept"] == [s for d, s in scores if d == min(scores)[0]]
    assert alternatives == response["metrics"]["alternative_ties"] > 0
    assert response["events"][-1]["kind"] == "SOLUTION"
    assert valid_tour(5, (0, 2), path) and not response["truncated"]
    assert path == list(map(tuple, response["path"]))


async def test_limits_and_compare(client):
    data = dict(case, event_limit=2, record=True, node_limit=3)
    result = (await client.post("/api/solve", json=data)).json()
    assert result["status"] == "BUDGET_EXCEEDED"
    assert len(result["events"]) == 2 and result["truncated"]
    shared = dict(rows=3, cols=8, start=[0, 3], algorithms=["rwb", "full"])
    rwb, full = (await client.post("/api/compare", json=shared)).json()
    assert rwb["status"] == "EXHAUSTED" and not rwb["path"]
    assert full["status"] == "SOLVED" and not full["events"]
    shared["algorithms"] = ["full", "full"]
    assert (await client.post("/api/compare", json=shared)).status_code == 422


@pytest.mark.parametrize("bad", [dict(rows=0), dict(cols=25), dict(start=[0, -1]),
                                 dict(seed=True), dict(algorithm="invalid"), dict(record="true"),
                                 dict(start=[5, 0]), dict(time_limit=4), dict(event_limit=10001),
                                 dict(node_limit=0), dict(unknown=1)])
async def test_bad_request(client, bad):
    assert (await client.post("/api/solve", json=case | bad)).status_code == 422


async def test_visualizer_assets(client):
    assert 'id="board"' in (await client.get("/")).text
    for asset in ["app.js", "board.js", "style.css"]:
        assert (await client.get("/" + asset)).status_code == 200
