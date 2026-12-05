"""Render repository figures from the recorded 100-prompt aggregate."""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


INK = "#17283b"
SLATE = "#475a6e"
PAPER = "#fbfaf5"
GRID = "#deded7"
SMALL = "#426789"
LARGE = "#a04124"
ROUTE_LABELS = ("Lookup", "Answer", "Abstain", "Clarify", "Reject")


def frame(title, subtitle, *, height):
    fig, ax = plt.subplots(figsize=(7.4, height), facecolor=PAPER)
    fig.subplots_adjust(left=.20, right=.89, top=.74, bottom=.20)
    fig.text(.06, .925, title, color=INK, fontsize=21, weight="bold", va="top")
    fig.text(.06, .825, subtitle, color=SLATE, fontsize=10, va="top")
    ax.set_facecolor(PAPER)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=GRID, linewidth=.8)
    ax.tick_params(colors=INK, labelsize=10, length=0, pad=8)
    ax.spines[:].set_visible(False)
    ax.invert_yaxis()
    return fig, ax


def save(fig, output, filename):
    fig.savefig(output / filename, dpi=150)
    plt.close(fig)


def main():
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", type=Path, default=root / "evidence/followup-100-summary.json")
    parser.add_argument("--output", type=Path, default=root / "figures")
    args = parser.parse_args()
    runs = json.loads(args.summary.read_text())["runs"]
    args.output.mkdir(parents=True, exist_ok=True)

    fig, ax = frame("Routing accuracy by model", "Exact-match passes out of 100 synthetic course prompts per run", height=3.8)
    ax.set_xlim(0, 106)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_yticks([0, 1, 2.35, 3.35], ["Lemonade · 0.6B", "Ollama · 0.6B", "Lemonade · 4B", "Ollama · 4B"])
    for y, key in zip((0, 1, 2.35, 3.35), ("lemonade", "ollama", "lemonade-4b", "ollama-4b"), strict=True):
        passes = runs[key]["passed"]
        ax.barh(y, passes, height=.52, color=LARGE if "4b" in key else SMALL)
        ax.text(passes + 2, y, str(passes), color=INK, fontsize=11, weight="bold", va="center")
    save(fig, args.output, "routing-accuracy.png")

    fig, ax = frame("Where the models differ", "Lemonade runs, with 20 labeled prompts per route", height=4.8)
    ax.set_xlim(0, 21.3)
    ax.set_xticks([0, 5, 10, 15, 20])
    ax.set_yticks(range(len(ROUTE_LABELS)), ROUTE_LABELS)
    for y, route in enumerate(ROUTE_LABELS):
        for offset, key, color in ((-.17, "lemonade", SMALL), (.17, "lemonade-4b", LARGE)):
            score = runs[key]["passes_by_route"][route.lower()]
            ax.barh(y + offset, score, height=.27, color=color)
            ax.text(score + .28, y + offset, str(score), color=INK, fontsize=9, va="center")
    fig.text(.20, .075, "Qwen3-0.6B", color=SMALL, weight="bold")
    fig.text(.43, .075, "Qwen3-4B Instruct", color=LARGE, weight="bold")
    save(fig, args.output, "accuracy-by-route.png")

    fig, ax = frame("End-to-end routing latency", "Seconds per prompt on the same AMD EPYC CPU", height=4.1)
    ax.set_xlim(0, 3.5)
    ax.set_xticks([0, 1, 2, 3], ["0 s", "1 s", "2 s", "3 s"])
    ax.set_yticks([0, 1, 2.35, 3.35], ["Lemonade · 0.6B", "Ollama · 0.6B", "Lemonade · 4B", "Ollama · 4B"])
    for y, key in zip((0, 1, 2.35, 3.35), ("lemonade", "ollama", "lemonade-4b", "ollama-4b"), strict=True):
        run = runs[key]
        mid, high = run["median_seconds"], run["p95_seconds"]
        ax.hlines(y, mid, high, color=SLATE, linewidth=1.1)
        ax.plot(mid, y, "o", color=SMALL, markersize=6)
        ax.plot(high, y, "D", color=LARGE, markersize=5)
        for point, offset, align in ((mid, -.07, "right"), (high, .07, "left")):
            ax.text(point + offset, y, f"{point:.2f}", color=INK, fontsize=9, va="center", ha=align)
    fig.text(.20, .075, "●  Median", color=SMALL, weight="bold")
    fig.text(.41, .075, "◆  P95", color=LARGE, weight="bold")
    save(fig, args.output, "routing-latency.png")


if __name__ == "__main__":
    main()
