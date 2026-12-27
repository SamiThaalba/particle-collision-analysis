"""Visualize measured local performance and chunk benchmarks."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    perf = pd.read_csv(REPORTS / "performance_benchmark.csv")
    chunk = pd.read_csv(REPORTS / "chunk_benchmark.csv")
    labels = [f"{n:,}" for n in perf["events"]]
    x = np.arange(len(labels))
    colors = ["#52657a", "#157f83"]

    fig, (ax, speed) = plt.subplots(1, 2, figsize=(10, 3.8), layout="constrained")
    for i, (column, label) in enumerate([
        ("scalar_ms", "Python loop"), ("vectorized_ms", "NumPy")
    ]):
        bars = ax.bar(x + (i - 0.5) * 0.35, perf[column], width=0.35,
                      color=colors[i], label=label)
        ax.bar_label(bars, fmt="%.3f", padding=3, fontsize=8)
    ax.set_yscale("log")
    ax.set_ylim(0.015, 500)
    ax.set_xticks(x, labels)
    ax.set_xlabel("Events")
    ax.set_ylabel("Median runtime (ms, log scale)")
    ax.legend(loc="upper left", frameon=False)
    ax.grid(axis="y", alpha=0.2)

    bars = speed.bar(x, perf["speedup"], color=colors[1], width=0.55)
    speed.bar_label(bars, labels=[f"{v:.1f}×" for v in perf["speedup"]], padding=4)
    speed.set_ylim(0, 82)
    speed.set_xticks(x, labels)
    speed.set_xlabel("Events")
    speed.set_ylabel("Speedup (scalar / NumPy)")
    speed.grid(axis="y", alpha=0.2)
    fig.suptitle("Physics calculations: measured vectorization speedup", fontweight="bold")
    fig.savefig(FIGURES / "performance_comparison.png", dpi=140)
    plt.close(fig)

    fig, (mem, runtime) = plt.subplots(1, 2, figsize=(10, 4.1), layout="constrained")
    labels = [s.replace("Chunks of ", "") for s in chunk["method"]]
    y = np.arange(len(labels))
    for axis, column, title, color in [
        (mem, "estimated_memory_mib", "Estimated DataFrame footprint (MiB)", colors[1]),
        (runtime, "execution_ms", "Single-run execution time (ms)", colors[0])
    ]:
        bars = axis.barh(y, chunk[column], color=color, height=0.6)
        axis.bar_label(bars, fmt="%.1f", padding=3, fontsize=9)
        axis.set_yticks(y, labels)
        axis.invert_yaxis()
        axis.set_xlabel(title)
        axis.set_xlim(0, chunk[column].max() * 1.26)
        axis.grid(axis="x", alpha=0.2)
    mem.set_ylabel("Batch size")
    runtime.tick_params(axis="y", labelleft=False)
    fig.suptitle("Chunk processing: memory–runtime trade-off", fontweight="bold")
    fig.savefig(FIGURES / "chunk_tradeoff.png", dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    main()
