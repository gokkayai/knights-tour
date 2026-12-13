# Knight’s Tour

An open knight’s tour visits every square exactly once by legal knight moves.
It can finish anywhere. How does restricting backtracking to equally ranked
candidates affect search effort and success on these Hamiltonian path problems?

Compare fixed-order DFS, greedy Warnsdorff, restricted minimum-degree
backtracking and full degree-ordered DFS. See the [research plan](docs/research_plan.md).

## Installation and tests

From the repository root with Python 3.11 or newer, run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test,analysis,web]'
python -m pytest -q
```

## Milestones

- [x] 0. Repository setup and research plan
- [x] 1. Board and independent validator
- [x] 2. Baseline DFS and metrics
- [x] 3. Greedy Warnsdorff
- [x] 4. Restricted Warnsdorff backtracking
- [x] 5. Full heuristic DFS
- [x] 6. Rectangular boards
- [x] 7. Benchmark CLI
- [x] 8. Experiments and figures
- [x] 9. FastAPI and bounded events
- [x] 10. Interactive playback
- [x] 11. Strategy comparison
- [ ] 12. Report and learning notes
- [ ] 13. Final quality assurance

## Benchmark CLI

Run `python -m experiments.benchmark` for two corner starts or use
`--preset extended` for all starts on five square boards. For example,

```bash
python -m experiments.benchmark --boards 3x8 5x5 --starts 0,3 0,0 \
  --algorithms greedy rwb full --nodes 1000 10000 --seeds 2 7 --reps 3 --out runs/sample
```

Replace --starts and its arguments with --all-starts for a full sweep.
Omit --seeds for fixed ties. Add --seconds 0.02 to also stop at 20 ms per
solver. The default cap is 1,000 visits. Output overwrites runs.csv and
metadata.json in the selected directory. Each row is an attempt. Seeds
are pairing labels for fixed-order DFS. A false valid flag on an unsuccessful
run means there was no certificate. See [metric definitions](docs/algorithms.md).

## Reproducing the study

Install with `python -m pip install -e '.[test,analysis,web]'` for the full suite.
Run `python -m experiments.study` then `python -m experiments.analyze`.
Fresh outputs go to runs/study. See the [archived measurements](results/README.md).
At 10,000 visits restricted search solved 352/458 starts and full ordered
search solved 315/458. On the five-board sweep, full search overtook
restricted search as the cap increased.

## Local API

Run `python -m uvicorn backend.app:app` and open http://127.0.0.1:8000/docs.
GET /api/health checks availability. POST /api/solve accepts e.g.
`{"rows":5,"cols":5,"start":[0,2],"algorithm":"rwb","record":true}`.
For /api/compare replace algorithm with algorithms, a list of distinct keys.
Each solver has a 1 s default deadline and 10,000-node cap. The API accepts
up to 24×24, three seconds, one million nodes and 10,000 events per solver.
Recording adds overhead. Benchmarks omit it. A truncated event list is a
prefix only and leaves the final status, path and metrics available.

Open http://127.0.0.1:8000/ after launching the API. The initial solution
is paused. Pick a square, set the strategy and press Run search. Search
steps shows candidate degrees, branches and undos. The slider and arrows
work in either mode. To run the optional browser check with Google Chrome
installed, use `python -m pip install -e '.[browser]'` then
`python tests/browser_check.py` with local port 18764 free.

Compare runs all four strategies on the current board. Change the selection
and rerun to compare a subset. Choose an algorithm name for individual
playback and the reason it stopped. Side by side synchronizes two recordings
by event index, which differs from elapsed time and node count.
