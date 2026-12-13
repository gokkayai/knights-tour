# Knight’s Tour

**Restricted Warnsdorff Backtracking (RWB) ranked first for success rate
in the main benchmark.** With a limit of 10,000 node visits per search,
it solved **352 of 458 starts (76.9%)** across ten boards. That was
**37 more starts (+8.1 percentage points)** than the runner-up, full
Warnsdorff-guided DFS.

An open knight’s tour visits every square exactly once by legal knight
moves. This project asks how much it helps to backtrack only among moves
tied for the fewest onward options.

[Research report](docs/research_report.md) · [Learning notes](docs/learning_notes.md) ·
[Research plan](docs/research_plan.md) · [Data and figures](results/README.md)

## Main benchmark · 10,000 node visits per search

| Strategy | Solved / 458 | Success rate | Median visits | Median ms | Complete without limits |
|---|---:|---:|---:|---:|---|
| **Restricted Warnsdorff** (`rwb`) | **352** | **76.9%** | 100 | 0.371 | No |
| Full Warnsdorff DFS (`full`) | 315 | 68.8% | 100 | 0.449 | Yes |
| Greedy Warnsdorff (`greedy`) | 282 | 61.6% | 42 | 0.164 | No |
| Fixed-order DFS (`dfs`) | 16 | 3.5% | 10,000 | 17.107 | Yes |

Each strategy ran from the [same 458 starts](results/overall.csv).
Only independently validated tours counted as successes. Medians include
failed searches. Greedy had the lowest median runtime.

![RWB led the ten-board benchmark with 76.9% of starts solved](results/figures/success.png)

### Where did the lead come from?

RWB recovered 70 of 176 greedy failures. Against full DFS, [41 starts
were solved only by RWB and four only by full DFS](results/rwb_full.csv).
The [3×12, 4×9 and 4×16 boards](results/boards.csv) accounted for 35
of the 37 additional starts solved overall.

### When did full search do better?

On the [five-board subset](results/budgets.csv), full DFS solved 144 of
173 starts at the same 10,000-visit cap, one more than RWB. At 100,000
visits it solved 147 while RWB stayed at 143. RWB can discard every
valid tour from a start. Only exhaustive failure by `dfs` or `full`
proves that no tour exists.

![Success at three budgets on the same 173 starts](results/figures/budgets.png)

## Install on Fedora Linux

Use Python 3.11 or newer. If needed, install Git and Python with
`sudo dnf install git python3 python3-pip`. From a new working directory,

```bash
git clone https://github.com/gokkayai/knights-tour.git
cd knights-tour
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test,analysis,web]'
python -m pytest -q
```

Use the repository root for all commands. Activate the environment in
each new shell. The core itself uses only the Python standard library.

## Run all four solvers

```bash
python - <<'PY'
from knights_tour.solvers import ALGORITHMS, solve

for name in ALGORITHMS:
    run = solve(3, (0, 3), cols=8, algorithm=name, node_limit=10_000)
    print(name, run.status, run.metrics.nodes, run.path)
PY
```

Coordinates are zero-based (row, column). Omit cols for a square.
Try 5×5 from (0,2) for greedy failure and recovery by RWB. On 3×8
from (0,3), RWB exhausts all its options but full DFS finds a tour.
See the [algorithm and metric definitions](docs/algorithms.md).

## Launch the visualizer

![A paused validated tour in the visualizer](docs/visualizer.png)

```bash
python -m uvicorn backend.app:app
```

Open [the visualizer](http://127.0.0.1:8000/) or [interactive API docs](http://127.0.0.1:8000/docs).
Choose a start, set the strategy and press **Run search**. Inspect the
numbered solution or switch to **Search steps** for degrees and backtracks.
Use **Compare** for the same start and budgets, select an algorithm name
to inspect its run, or scrub two recordings together with **Side by side**.
The boards synchronize by event count. A recording can stop at 5,000
events while the solver continues. The API accepts boards up to 24×24,
three seconds and one million visits per solver. Recording affects timing.

For the optional browser smoke test, install Google Chrome, leave port
18764 free and run

```bash
python -m pip install -e '.[browser]'
python tests/browser_check.py
```

## Reproduce the study

```bash
python -m experiments.study
python -m experiments.analyze
```

Fresh measurements, summaries and figures go to `runs/study/`. Rerunning
overwrites that directory's study files. To replot only the archived
measurements in a separate directory, run

```bash
mkdir -p runs/archive
cp -r results/{pilot,main,budget,deep,ties,wall} runs/archive/
python -m experiments.analyze runs/archive
```

The measured solver revision was `8c5c664`. Later changes add optional
event recording. Compare statuses and node counts for fixed budgets.
Timings and deadline outcomes depend on the machine. Each experiment
includes metadata and one row per attempt, including failures.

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


## Repository guide

- `src/knights_tour/` contains the graph, traversal, ranking policies, metrics and validator.
- `backend/` serves FastAPI and the plain HTML, CSS and JavaScript in `frontend/`.
- `experiments/` contains the CLI, study design, pandas analysis and matplotlib figures.
- `results/` contains the measurements, paired comparisons, summaries and figures.
- `tests/` includes regression cases, API tests, data checks and browser automation.
- `docs/` contains the plan, explanations and research report.

## Limits and next steps

The study covers open tours on ten boards with one CPU and five random
seeds in the tie experiment. Starts on the same board are related.
The findings depend on shape and budget. Useful extensions include
retaining two degree groups, testing static versus per-step tie orders
and investigating which board properties predict restricted failure.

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
- [x] 12. Report and learning notes
- [x] 13. Final quality assurance
