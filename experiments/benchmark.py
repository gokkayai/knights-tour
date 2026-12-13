"""Serial, paired solver comparisons with bounded searches and tidy output."""

import argparse
import csv
from dataclasses import asdict
from importlib.metadata import PackageNotFoundError, version
from itertools import product
import json
import math
from pathlib import Path
import platform
import subprocess

from knights_tour.solvers import ALGORITHMS, solve
from knights_tour.validation import parity_possible, valid_tour


def arguments(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preset", choices=["quick", "extended"], default="quick")
    parser.add_argument("--algorithms", choices=ALGORITHMS, nargs="+", default=list(ALGORITHMS))
    parser.add_argument("--boards", nargs="+", metavar="RxC")
    positions = parser.add_mutually_exclusive_group()
    positions.add_argument("--starts", nargs="+", metavar="R,C")
    positions.add_argument("--all-starts", action="store_true")
    parser.add_argument("--seeds", nargs="+", type=int, default=[None])
    parser.add_argument("--nodes", nargs="+", type=int, default=[1000])
    parser.add_argument("--seconds", type=float)
    parser.add_argument("--reps", type=int, default=1)
    parser.add_argument("--out", type=Path, default=Path("runs/quick"))
    args = parser.parse_args(argv)
    extended = args.preset == "extended"
    boards = args.boards or (["5x5", "6x6", "7x7", "8x8", "10x10"] if extended else ["5x5", "8x8"])
    args.all_starts = args.all_starts or (extended and not args.starts)
    try:
        args.boards = [tuple(map(int, b.lower().split("x"))) for b in boards]
        args.starts = [tuple(map(int, s.split(","))) for s in args.starts or ["0,0"]]
        for rows, cols in args.boards:
            if min(rows, cols) < 1:
                parser.error("dimensions must be positive")
            for r, c in args.starts:
                if not (0 <= r < rows and 0 <= c < cols):
                    parser.error("start outside board")
    except ValueError:
        parser.error("use RxC for dimensions and R,C for starts")
    if min(args.nodes + [args.reps]) < 1:
        parser.error("node limits and repetitions must be positive")
    if args.seconds is not None and (not math.isfinite(args.seconds) or args.seconds <= 0):
        parser.error("seconds must be positive and finite")
    for group in (args.boards, args.starts, args.seeds, args.nodes, args.algorithms):
        if len(set(group)) != len(group):
            parser.error("duplicate selection, use --reps for repeats")
    return args


def metadata(args: argparse.Namespace) -> dict:
    cpu = platform.processor() or platform.machine()
    info = Path("/proc/cpuinfo")
    if info.exists():
        cpu = next((line.split(":", 1)[1].strip() for line in info.read_text().splitlines()
                    if line.startswith("model name")), cpu)
    packages = {}
    for package in ("knights-tour", "pytest", "pandas", "matplotlib", "numpy"):
        try:
            packages[package] = version(package)
        except PackageNotFoundError:
            pass
    try:
        git = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        dirty = bool(subprocess.check_output(["git", "status", "--porcelain", "-uno"]))
    except (OSError, subprocess.CalledProcessError):
        git, dirty = None, None
    return dict(python=platform.python_version(), os=platform.platform(), cpu=cpu,
                packages=packages, git=git, tracked_changes=dirty, config=vars(args))


def measurements(args: argparse.Namespace):
    rotation = 0
    for rows, cols in args.boards:
        starts = product(range(rows), range(cols)) if args.all_starts else args.starts
        for start in starts:
            for seed, limit, rep in product(args.seeds, args.nodes, range(1, args.reps + 1)):
                order = args.algorithms[rotation:] + args.algorithms[:rotation]
                rotation = (rotation + 1) % len(order)
                for position, algorithm in enumerate(order, 1):
                    result = solve(rows, start, cols=cols, algorithm=algorithm, seed=seed,
                                   node_limit=limit, time_limit=args.seconds)
                    m = result.metrics
                    valid = valid_tour(rows, start, result.path, cols=cols)
                    yield dict(algorithm=algorithm, rows=rows, cols=cols, row=start[0], col=start[1],
                               parity_ok=parity_possible(rows, cols, start),
                               ties_order="fixed" if seed is None or algorithm == "dfs" else "seeded",
                               seed=seed, node_limit=limit, seconds=args.seconds, rep=rep,
                               position=position, status=result.status, valid=valid, **asdict(m),
                               mean_retained=m.mean_retained, max_path_length=m.max_path_length,
                               coverage_pct=100 * m.max_depth / (rows * cols))


def main(argv=None) -> None:
    args = arguments(argv)
    data = metadata(args)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "metadata.json").write_text(json.dumps(data, indent=2, default=str) + "\n")
    with (args.out / "runs.csv").open("w", newline="") as output:
        for i, record in enumerate(measurements(args)):
            if i == 0:
                writer = csv.DictWriter(output, fieldnames=record, lineterminator="\n")
                writer.writeheader()
            writer.writerow(record)


if __name__ == "__main__":
    main()
