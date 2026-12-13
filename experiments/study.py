"""The fixed study design. Output goes to runs/study unless explicitly changed."""

import argparse
from pathlib import Path
from time import perf_counter

from .benchmark import main as benchmark

BOARDS = "3x8 4x6 5x5 3x12 4x9 6x6 7x7 4x16 8x8 10x10"
FOCUS = "3x8 4x6 5x5 6x6 8x8"
DESIGN = {
    "pilot": "--boards 3x8 5x5 8x8 --starts 0,0 0,3 2,2 --reps 3 --nodes 10000",
    "main": f"--boards {BOARDS} --all-starts --nodes 10000 --reps 3",
    "budget": (f"--boards {FOCUS} --all-starts --algorithms rwb full "
               "--nodes 1000 10000 100000"),
    "deep": "--boards 3x8 --all-starts --algorithms rwb full --nodes 1000000",
    "ties": (f"--boards {FOCUS} --all-starts --algorithms greedy rwb full "
             "--nodes 10000 --seeds 11 23 37 53 71"),
    "wall": f"--boards {FOCUS} --all-starts --nodes 1000000 --seconds 0.01 --reps 3",
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("runs/study"))
    parser.add_argument("--parts", nargs="+", choices=list(DESIGN), default=list(DESIGN))
    args = parser.parse_args()
    for part in args.parts:
        before = perf_counter()
        benchmark([*DESIGN[part].split(), "--out", str(args.out / part)])
        print(f"{part} finished in {perf_counter() - before:.2f} s", flush=True)
