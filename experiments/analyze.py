"""Collapse deterministic timing repeats, describe paired outcomes and draw figures."""

import argparse
from pathlib import Path

import pandas as pd

from .study import DESIGN

KEY = ["rows", "cols", "row", "col", "node_limit", "seed"]
FOCUS_BOARDS = ["3×8", "4×6", "5×5", "6×6", "8×8"]


def location(r: int, c: int, rows: int, cols: int) -> str:
    borders = int(r in (0, rows - 1)) + int(c in (0, cols - 1))
    if borders:
        return "corner" if borders == 2 else "edge"
    if abs(2*r - rows + 1) <= 1 and abs(2*c - cols + 1) <= 1:
        return "centre"
    return "interior"


def read(root: Path, part: str) -> pd.DataFrame:
    d = pd.read_csv(root / part / "runs.csv")
    d["seed"] = d.seed.fillna(-1).astype(int)  # fixed ties in this design
    d["board"] = d.rows.astype(str) + "×" + d.cols.astype(str)
    d["area"] = d.rows * d.cols
    d["zone"] = [location(t.row, t.col, t.rows, t.cols) for t in d.itertuples()]
    d["ms"] = d.elapsed_ns / 1e6
    d["solved"] = d.status == "SOLVED"
    d["capped"] = d.status == "BUDGET_EXCEEDED"
    if not d.valid.equals(d.solved) or (d.status == "INVALID_INPUT").any():
        raise ValueError(f"Bad outcome in {part}")
    if d.duplicated(KEY + ["algorithm", "rep"]).any():
        raise ValueError(f"Duplicate observation in {part}")
    return d


def collapse(data: pd.DataFrame) -> pd.DataFrame:
    """One row per fixed case or case and seed. Wall runs are kept separate."""
    groups = data.groupby(KEY + ["algorithm"], sort=False)
    if (groups[["status", "nodes", "backtracks"]].nunique() > 1).any().any():
        raise ValueError("Non-reproducible node-limited run")
    d = groups.first()
    d["ms"] = groups.ms.median()
    d["spread_ms"] = groups.ms.max() - groups.ms.min()
    return d.reset_index()


def summary(d: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    groups = d.groupby(keys + ["algorithm"], sort=False)
    table = groups.agg(attempts=("solved", "size"), solved=("solved", "sum"),
                       success=("solved", "mean"), cap_rate=("capped", "mean"))
    for metric in ["ms", "nodes", "backtracks", "coverage_pct"]:
        for label, q in [("q1", .25), ("median", .5), ("q3", .75)]:
            table[f"{metric}_{label}"] = groups[metric].quantile(q)
    return table.reset_index()


def paired(d: pd.DataFrame, a: str, b: str) -> pd.DataFrame:
    first = d[d.algorithm == a].set_index(KEY)
    second = d[d.algorithm == b].set_index(KEY)
    if not first.index.sort_values().equals(second.index.sort_values()):
        raise ValueError("Mismatched paired instances")
    joined = first.merge(second, left_index=True, right_index=True, suffixes=("_a", "_b"), validate="1:1")
    joined["outcome"] = "neither"
    joined.loc[joined.solved_a, "outcome"] = a
    joined.loc[joined.solved_b, "outcome"] = b
    joined.loc[joined.solved_a & joined.solved_b, "outcome"] = "both"
    for metric in ["nodes", "ms", "backtracks"]:
        joined[metric + "_delta"] = joined[metric + "_a"] - joined[metric + "_b"]
    fields = ["outcome", "nodes_a", "nodes_b", "nodes_delta", "ms_a", "ms_b", "ms_delta",
              "backtracks_delta", "status_a", "status_b"]
    return joined[fields].reset_index()


def analyze(root: Path) -> None:
    data = {part: read(root, part) for part in DESIGN}
    main = collapse(data["main"])
    budget = collapse(data["budget"])
    focus = main[main.board.isin(FOCUS_BOARDS)]
    ties = pd.concat([focus[focus.algorithm != "dfs"], collapse(data["ties"])])
    squares = main[(main.rows == main.cols) & main.parity_ok]
    tables = {
        "overall": summary(main, []),
        "success_only": summary(main[main.solved], []),
        "boards": summary(main, ["board"]),
        "locations": summary(squares, ["zone"]),
        "locations_by_board": summary(squares, ["board", "zone"]),
        "budgets": summary(budget, ["node_limit"]),
        "deep": summary(data["deep"], []),
        "seeds": summary(ties, ["seed"]),
        "wall_attempts": summary(data["wall"], []),
        "timing": main.groupby("algorithm").spread_ms.describe().reset_index(),
    }
    for a, b in [("greedy", "rwb"), ("rwb", "full"), ("dfs", "full")]:
        comparison = paired(main, a, b)
        tables[a + "_" + b] = comparison
        both = comparison.query("outcome == 'both'")
        tables[a + "_" + b + "_both"] = summary(
            main.merge(both[KEY], on=KEY).query("algorithm in [@a, @b]"), [])
    for name, table in tables.items():
        table.to_csv(root / (name + ".csv"), index=False, float_format="%.8g")

    from .figures import plot
    plot(root, main, tables)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=Path("runs/study"))
    analyze(parser.parse_args().root)
