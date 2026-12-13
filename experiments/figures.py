"""Figures use the same per-start rows as the tables."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np
import pandas as pd

LABELS = {"dfs": "DFS", "greedy": "Greedy", "rwb": "Restricted", "full": "Full"}
COLORS = ["#526179", "#b44c1f", "#007669", "#5641a6"]


def plot(root: Path, main: pd.DataFrame, tables: dict) -> None:
    out = root / "figures"
    out.mkdir(exist_ok=True)
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                         "axes.titleweight": "bold", "font.size": 10, "text.color": "#17273f"})

    def save(name, caption):
        fig.text(.5, .012, caption, ha="center", fontsize=9)
        fig.tight_layout(rect=(0, .055, 1, 1))
        fig.savefig(out / (name + ".png"), dpi=160, bbox_inches="tight")
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 3.6))
    rates = main.groupby("algorithm").solved.mean().reindex(LABELS)
    bars = ax.bar(LABELS.values(), rates, color=COLORS, width=.6)
    ax.bar_label(bars, labels=[f"{v:.1%}" for v in rates], padding=4)
    ax.set(title="Validated tours by strategy", ylabel="Starts solved", ylim=(0, 1))
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    save("success", "Each bar includes all 458 starts on ten boards with a 10,000-visit cap.")

    for metric, label in [("nodes", "Node visits"), ("backtracks", "Backtracks")]:
        fig, ax = plt.subplots(figsize=(7, 3.8))
        for (key, name), color in zip(LABELS.items(), COLORS):
            x = np.sort(main.loc[main.algorithm == key, metric])
            ax.step(x, np.arange(1, len(x)+1)/len(x), where="post", label=name, color=color)
            ax.scatter(x[-1], 1, color=color, s=18)
        ax.set_xscale("symlog", linthresh=1)
        ax.set(title=label + " across all attempts", xlabel=label + " per start",
               ylabel="Fraction at or below count", ylim=(0, 1.08))
        ax.legend(loc="center left", bbox_to_anchor=(1, .5))
        ax.yaxis.set_major_formatter(PercentFormatter(1))
        save(metric, "All 458 starts per solver, including failures. Counts above one use a log scale.")

    fig, ax = plt.subplots(figsize=(8, 4))
    boards = main.sort_values(["area", "rows"]).board.unique()
    for i, (key, name) in enumerate(LABELS.items()):
        times = main[main.algorithm == key].groupby("board").ms.median().reindex(boards)
        ax.scatter(np.arange(len(boards)) + (i-1.5)*.11, times, label=name,
                   marker="os^D"[i], color=COLORS[i], s=40)
    ax.set_xticks(range(len(boards)), boards)
    ax.set(yscale="log", xlabel="Board (rows × columns)", ylabel="Median search time (ms)",
           title="Runtime by board at 10,000 visits")
    ax.legend(ncols=4, loc="upper center", bbox_to_anchor=(.5, 1.02))
    ax.set_ylim(.035, 130)
    save("runtime", "Median of three timings per start, then median across starts including failures.")

    fig, ax = plt.subplots(figsize=(7, 3.8))
    for key, marker, color in zip(["rwb", "full"], ["o", "s"], COLORS[2:]):
        sub = tables["budgets"].query("algorithm == @key")
        ax.plot(sub.node_limit, sub.success, marker=marker, label=LABELS[key], color=color)
    ax.set(xscale="log", xlabel="Allowed node visits", ylabel="Starts solved",
           title="Budget sensitivity on five boards")
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.legend()
    save("budgets", "Same 173 starts at every cap on 3×8, 4×6, 5×5, 6×6 and 8×8.")

    fig, ax = plt.subplots(figsize=(5.6, 4.8))
    pairs = tables["rwb_full"]
    for (outcome, label), color in zip([("neither", "Neither"), ("both", "Both"),
                                       ("rwb", "Restricted only"), ("full", "Full only")], COLORS):
        sub = pairs[pairs.outcome == outcome]
        ax.scatter(sub.nodes_b, sub.nodes_a, s=23, alpha=.68, color=color,
                   label=f"{label} ({len(sub)})")
    ax.plot([10, 10000], [10, 10000], "--", color="#64748b", lw=1)
    ax.set(xscale="log", yscale="log", xlabel="Full DFS visits", ylabel="Restricted DFS visits",
           title="Paired work at 10,000 visits")
    ax.legend(fontsize=8, loc="upper left")
    save("paired", "One point per start. Points overlap. The diagonal marks equal work.")

    for board in ["3×8", "8×8"]:
        fig, axes = plt.subplots(1, 4, figsize=(11, 3.7))
        for ax, (key, name) in zip(axes, LABELS.items()):
            sub = main[(main.board == board) & (main.algorithm == key)]
            matrix = sub.pivot(index="row", columns="col", values="coverage_pct")
            pixels = ax.imshow(matrix, vmin=50, vmax=100, cmap="viridis")
            for t in sub.itertuples():
                if not t.solved:
                    ax.text(t.col, t.row, "×", ha="center", va="center",
                            color="black" if t.coverage_pct > 78 else "white")
            ax.set(title=name, xlabel="Start column", xticks=range(8), yticks=matrix.index)
        axes[0].set_ylabel("Start row")
        fig.suptitle(f"{board}  ·  Maximum board coverage by starting square", fontweight="bold")
        fig.subplots_adjust(bottom=.29, top=.84, wspace=.28)
        fig.colorbar(pixels, cax=fig.add_axes([.32, .105, .36, .03]), orientation="horizontal",
                     format="%.0f%%", extend="min")
        fig.text(.5, .005, "× marks an unsolved start at 10,000 visits. Values below 50% share a colour.",
                 ha="center", fontsize=9)
        fig.savefig(out / f"starts-{board.replace('×', 'x')}.png", dpi=160, bbox_inches="tight")
        plt.close(fig)
