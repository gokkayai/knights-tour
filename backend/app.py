from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, model_validator

from knights_tour.events import Recorder
from knights_tour.solvers import solve

app = FastAPI(title="Knight’s Tour")
Algorithm = Literal["dfs", "greedy", "rwb", "full"]
Dimension = Annotated[int, Field(ge=1, le=24)]


class Search(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    rows: Dimension
    cols: Dimension
    start: list[int] = Field(min_length=2, max_length=2)
    seed: int | None = Field(default=None, ge=-2**31, lt=2**31)
    node_limit: int = Field(default=10_000, ge=1, le=1_000_000)
    time_limit: float = Field(default=1, gt=0, le=3)
    record: bool = False
    event_limit: int = Field(default=5000, ge=1, le=10_000)

    @model_validator(mode="after")
    def in_bounds(self):
        r, c = self.start
        if not (0 <= r < self.rows and 0 <= c < self.cols):
            raise ValueError("Choose a starting square inside the board")
        return self


class Single(Search):
    algorithm: Algorithm


class Comparison(Search):
    algorithms: list[Algorithm] = Field(min_length=2, max_length=4)

    @model_validator(mode="after")
    def unique(self):
        if len(set(self.algorithms)) != len(self.algorithms):
            raise ValueError("Choose distinct algorithms")
        return self


def run(request: Search, algorithm: Algorithm) -> dict:
    recorder = Recorder(request.event_limit) if request.record else None
    result = solve(request.rows, tuple(request.start), cols=request.cols,
                   algorithm=algorithm, seed=request.seed, node_limit=request.node_limit,
                   time_limit=request.time_limit, recorder=recorder)
    return dict(algorithm=algorithm, status=result.status, path=result.path,
                metrics={**vars(result.metrics), "mean_retained": result.metrics.mean_retained,
                         "max_path_length": result.metrics.max_path_length,
                         "coverage_pct": 100 * result.metrics.max_depth / (request.rows * request.cols)},
                events=recorder.events if recorder else [],
                truncated=recorder.truncated if recorder else False)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/solve")
def single(request: Single):
    return run(request, request.algorithm)


@app.post("/api/compare")
def compare(request: Comparison):
    return [run(request, algorithm) for algorithm in request.algorithms]


app.mount("/", StaticFiles(directory=Path(__file__).resolve().parents[1] / "frontend", html=True))
