"""Make graphs from the benchmark results.

Usage:
    python3 visualize.py                                  # reads results/raw_data/benchmarks.csv
    python3 visualize.py --csv other.csv --out other_dir/

Saves to results/graphs/:
    runtime.png          how long each algorithm takes as the job count grows
    error.png            how far each algorithm's schedule is from optimal
    genetic_success.png  how often the genetic algorithm finds the optimum
and a table of the same numbers to results/raw_data/summary.csv.

Every point is a summary of several runs: the median runtime, and the mean
error and success rate, over all datasets of that size (5 datasets, and for
the genetic algorithm 10 trials on each). Each graph's subtitle says which.
"""

import argparse
import csv
import os
import statistics
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")  # save files only; no window needed
import matplotlib.pyplot as plt  # noqa: E402

ALGORITHMS = ["brute_force", "sjf", "genetic"]
LABELS = {"brute_force": "Brute force", "sjf": "SJF (greedy)",
          "genetic": "Genetic"}
# Fixed color and marker per algorithm, the same in every graph. The marker
# shapes mean the lines can be told apart without color (colorblind/print).
COLORS = {"brute_force": "#2a78d6", "sjf": "#eb6834", "genetic": "#1baf7a"}
MARKERS = {"brute_force": "o", "sjf": "s", "genetic": "^"}
DISTRIBUTIONS = {"uniform": "Uniform random jobs (1–100 s)",
                 "real": "Real jobs (SDSC-SP2 log)"}

TEXT = "#1f1f1e"
MUTED = "#6b6a63"
GRID = "#e4e3dd"

plt.rcParams.update({
    "font.size": 13, "axes.titlesize": 14, "axes.labelsize": 13,
    "xtick.labelsize": 12, "ytick.labelsize": 12, "legend.fontsize": 12,
    "text.color": TEXT, "axes.labelcolor": TEXT, "axes.edgecolor": MUTED,
    "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "figure.facecolor": "white", "axes.facecolor": "white",
})


# ---------------------------------------------------------------- data

def load(path):
    """Read the benchmark CSV and keep only the successful runs."""
    with open(path) as f:
        rows = [r for r in csv.DictReader(f) if r["status"] == "ok"]
    for r in rows:
        r["n"] = int(r["n"])
        r["runtime_sec"] = float(r["runtime_sec"])
        r["error_pct"] = float(r["error_pct"])
        r["optimal_found"] = r["optimal_found"] == "True"
    return rows


def summarize(rows):
    """Group runs by (distribution, algorithm, n) and summarize each group."""
    groups = defaultdict(list)
    for r in rows:
        groups[(r["distribution"], r["algorithm"], r["n"])].append(r)

    summary = []
    for (dist, alg, n), runs in sorted(groups.items()):
        summary.append({
            "distribution": dist, "algorithm": alg, "n": n, "runs": len(runs),
            "median_runtime_sec": statistics.median(r["runtime_sec"] for r in runs),
            "mean_error_pct": statistics.mean(r["error_pct"] for r in runs),
            "max_error_pct": max(r["error_pct"] for r in runs),
            "optimal_pct": 100 * sum(r["optimal_found"] for r in runs) / len(runs),
        })
    return summary


def series(summary, dist, alg, field):
    """Return (job counts, values) for one line on a graph."""
    points = [(s["n"], s[field]) for s in summary
              if s["distribution"] == dist and s["algorithm"] == alg]
    return [p[0] for p in points], [p[1] for p in points]


# -------------------------------------------------------------- graphs

def panels(summary, title, subtitle, sharey=True):
    """One panel per distribution in the data, side by side."""
    dists = [d for d in DISTRIBUTIONS if any(s["distribution"] == d for s in summary)]
    fig, axes = plt.subplots(1, len(dists), figsize=(6.5 * len(dists), 5.6),
                             sharey=sharey, squeeze=False)
    fig.text(0.01, 0.975, title, fontsize=17, fontweight="bold", va="top")
    fig.text(0.01, 0.915, subtitle, fontsize=12, color=MUTED, va="top")
    return fig, list(zip(dists, axes[0]))


def legend_row(fig, summary):
    """One legend for the whole figure, in a single row under the subtitle."""
    algs = [a for a in ALGORITHMS if any(s["algorithm"] == a for s in summary)]
    handles = [plt.Line2D([], [], color=COLORS[a], marker=MARKERS[a],
                          markersize=8, linewidth=2) for a in algs]
    fig.legend(handles, [LABELS[a] for a in algs], loc="upper left",
               bbox_to_anchor=(0.005, 0.87), ncol=len(algs), frameon=False)


def job_count_axis(ax, sizes):
    """Log-scale x-axis with a tick at every job count we tested."""
    ax.set_xscale("log")
    ticks = [n for n in sizes if n not in (7, 8, 9)]  # too close together on a log axis
    ax.set_xticks(ticks)
    ax.set_xticklabels([str(n) for n in ticks])
    ax.minorticks_off()
    ax.set_xlabel("Number of jobs")


def draw_lines(ax, summary, dist, field, end_labels=True):
    """Draw one line per algorithm, optionally labelled at its last point."""
    for alg in ALGORITHMS:
        xs, ys = series(summary, dist, alg, field)
        if not xs:
            continue
        ax.plot(xs, ys, color=COLORS[alg], marker=MARKERS[alg], markersize=8,
                linewidth=2, label=LABELS[alg], markeredgecolor="white",
                markeredgewidth=1.5)
        if end_labels:
            ax.annotate(LABELS[alg], (xs[-1], ys[-1]), xytext=(8, 0),
                        textcoords="offset points", va="center", fontsize=11,
                        color=TEXT)


def save(fig, path):
    fig.tight_layout(rect=(0, 0, 1, 0.8))
    fig.savefig(path, dpi=200)
    plt.close(fig)
    print(f"saved {path}")


def runtime_graph(summary, sizes, path):
    fig, plots = panels(summary, "Runtime as the number of jobs grows",
                        "Median time per schedule across 5 datasets per size "
                        "(genetic: 10 trials each). Log scales on both axes.")
    for dist, ax in plots:
        draw_lines(ax, summary, dist, "median_runtime_sec")
        ax.set_yscale("log")
        ax.set_title(DISTRIBUTIONS[dist], loc="left", color=TEXT)
        job_count_axis(ax, sizes)
        brute_max = max(series(summary, dist, "brute_force", "n")[0], default=None)
        if brute_max:
            ax.axvline(brute_max, color=MUTED, linestyle=":", linewidth=1)
            ax.text(brute_max * 1.08, 0.03, f"brute force not run\nabove {brute_max} jobs",
                    transform=ax.get_xaxis_transform(), va="bottom", fontsize=10,
                    color=MUTED)
    plots[0][1].set_ylabel("Runtime (seconds, log scale)")
    legend_row(fig, summary)
    save(fig, path)


def error_graph(summary, sizes, path):
    fig, plots = panels(summary, "Schedule quality: distance from optimal",
                        "Mean % above the optimal average waiting time across "
                        "5 datasets per size (genetic: 10 trials each). 0% = optimal; "
                        "y-axes differ between panels.", sharey=False)
    for dist, ax in plots:
        draw_lines(ax, summary, dist, "mean_error_pct", end_labels=False)
        exact = [LABELS[a] for a in ("brute_force", "sjf")
                 if series(summary, dist, a, "max_error_pct")[1]
                 and max(series(summary, dist, a, "max_error_pct")[1]) == 0]
        if exact:
            ax.text(0.02, 0.92, f"{' and '.join(exact)}: always 0% (optimal)",
                    transform=ax.transAxes, fontsize=11, color=TEXT)
        ax.set_title(DISTRIBUTIONS[dist], loc="left", color=TEXT)
        ax.set_ylim(bottom=0)
        job_count_axis(ax, sizes)
    plots[0][1].set_ylabel("Average wait above optimal (%)")
    legend_row(fig, summary)
    save(fig, path)


def success_graph(summary, sizes, path):
    fig, plots = panels(summary, "How often the genetic algorithm finds the optimum",
                        "Share of genetic runs whose schedule matched the optimal "
                        "average wait (5 datasets × 10 trials per size).")
    for dist, ax in plots:
        xs, ys = series(summary, dist, "genetic", "optimal_pct")
        positions = range(len(xs))
        ax.bar(positions, ys, width=0.7, color=COLORS["genetic"])
        for x, y in zip(positions, ys):
            ax.text(x, y + 1.5, f"{y:.0f}%", ha="center", fontsize=10, color=TEXT)
        ax.set_xticks(list(positions))
        ax.set_xticklabels([str(n) for n in xs])
        ax.set_xlabel("Number of jobs")
        ax.set_ylim(0, 108)
        ax.grid(axis="x", visible=False)
        ax.set_title(DISTRIBUTIONS[dist], loc="left", color=TEXT)
    plots[0][1].set_ylabel("Runs that found the optimum (%)")
    save(fig, path)


# ----------------------------------------------------------------- main

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", default="results/raw_data/benchmarks.csv")
    parser.add_argument("--out", default="results/graphs")
    parser.add_argument("--summary", default="results/raw_data/summary.csv")
    args = parser.parse_args()

    rows = load(args.csv)
    if not rows:
        raise SystemExit(f"no successful runs in {args.csv}; run benchmark.py first")
    summary = summarize(rows)
    sizes = sorted({r["n"] for r in rows})
    os.makedirs(args.out, exist_ok=True)

    with open(args.summary, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=summary[0].keys())
        writer.writeheader()
        writer.writerows(summary)
    print(f"saved {args.summary}")

    runtime_graph(summary, sizes, os.path.join(args.out, "runtime.png"))
    error_graph(summary, sizes, os.path.join(args.out, "error.png"))
    if any(s["algorithm"] == "genetic" for s in summary):
        success_graph(summary, sizes, os.path.join(args.out, "genetic_success.png"))
    else:
        print("skipped genetic_success.png (no genetic results yet)")
