"""Export exploratory longitudinal statistics and publication-ready figures."""

import argparse
import csv
import json
import math
import sqlite3
from collections import defaultdict
from pathlib import Path
from statistics import correlation

from .ingest import ROOT


def ranks(values: list[float]) -> list[float]:
    """Assign average ranks to tied values."""
    order = sorted(range(len(values)), key=values.__getitem__)
    output = [0.0] * len(values)
    start = 0
    while start < len(order):
        end = start + 1
        while end < len(order) and values[order[start]] == values[order[end]]:
            end += 1
        for index in order[start:end]:
            output[index] = (start + 1 + end) / 2
        start = end
    return output


def compare(volume: list[float], efficiency: list[float]) -> dict:
    """Describe association and leave-one-month-out sensitivity."""
    leave_one_out = [correlation(volume[:i] + volume[i+1:], efficiency[:i] + efficiency[i+1:])
                     for i in range(len(volume))]
    return {
        "n": len(volume), "pearson": correlation(volume, efficiency),
        "spearman": correlation(ranks(volume), ranks(efficiency)),
        "pearson_leave_one_out": [min(leave_one_out), max(leave_one_out)],
    }


def analyze(months: list[dict]) -> dict:
    windows = {
        "full": months,
        "before_2026Q3_coverage_break": [row for row in months if row["month"] < "2026-07"],
    }
    result = {}
    for name, rows in windows.items():
        x = [math.log(row["trips_per_day"]) for row in rows]
        summaries = {}
        for field in ("empty_share", "empty_miles_per_trip"):
            y = [row[field] for row in rows]
            summaries[field] = {
                "levels": compare(x, y),
                "first_differences": compare(
                    [b-a for a, b in zip(x, x[1:])], [b-a for a, b in zip(y, y[1:])]
                ),
            }
        result[name] = summaries
    by_period = defaultdict(list)
    for row in months:
        name = "2025" if row["month"] < "2026" else ("2026_H1" if row["month"] < "2026-07" else "2026_Q3")
        by_period[name].append(row)
    return {
        "data_class": "observed_regulatory_filing",
        "associations": result,
        "periods": {
            period: {
                "months": len(rows),
                "completed_trips": sum(row["completed_trips"] for row in rows),
                "empty_share": sum(row["empty_centimiles"] for row in rows) /
                               sum(row["total_centimiles"] for row in rows),
                "empty_miles_per_trip": sum(row["empty_centimiles"] for row in rows) / 100 /
                                        sum(row["completed_trips"] for row in rows),
            }
            for period, rows in by_period.items()
        },
    }


def export_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def figures(rows: list[dict], output: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    blue, green, orange, gray = "#0072B2", "#008A69", "#C15319", "#425666"
    months = [row["month"] for row in rows]
    x = list(range(len(months)))
    break_index = months.index("2026-07")
    with plt.rc_context({
        "font.family": "DejaVu Sans", "text.color": "#172A38", "axes.labelcolor": "#172A38",
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
        "axes.grid.axis": "y", "grid.color": "#E1E6EB", "grid.linewidth": 0.8, "axes.axisbelow": True,
    }):
        fig, axes = plt.subplots(3, 1, figsize=(10.7, 8.6), sharex=True, layout="constrained")
        axes[0].stackplot(x, *[[row[f"p{i}_centimiles"] / 1e8 for row in rows] for i in (3, 2, 1)],
                          labels=["P3 occupied", "P2 to pickup", "P1 before acceptance"],
                          colors=[blue, orange, green], alpha=0.90)
        axes[0].set_ylabel("Monthly VMT (million mi)")
        axes[0].legend(loc="upper left", frameon=False, ncols=3)
        axes[1].plot(x, [row["trips_per_day"]/1000 for row in rows], color=blue, marker="o", ms=3)
        axes[1].set_ylabel("Completed trips/day (000s)")
        axes[2].plot(x, [row["empty_share"] for row in rows], color=orange, marker="o", ms=3)
        axes[2].yaxis.set_major_formatter(PercentFormatter(1, 0))
        axes[2].set_ylabel("Empty share of VMT")
        axes[2].set_xticks(x[::2], [m[2:].replace("-", "/") for m in months[::2]])
        axes[2].set_xlabel("Reporting month (YY/MM)")
        for ax in axes:
            ax.axvspan(break_index-0.5, len(rows)-0.5, color=gray, alpha=0.10, lw=0)
            ax.set_xlim(-0.35, len(rows)-0.5)
        fig.suptitle("Waymo’s California driverless deployment", x=0.02, ha="left", fontsize=18)
        axes[0].set_title("Source: CPUC public filings  |  Shaded: expanded reported operating domain",
                          loc="left", fontsize=10)
        fig.savefig(output / "monthly_operations.png", dpi=180)
        plt.close(fig)

        fig, axes = plt.subplots(1, 2, figsize=(10.7, 4.4), layout="constrained")
        for ax in axes:
            ax.grid(axis="x")
        for start, end, color, marker, label in [
            (0, 12, blue, "o", "2025"), (12, break_index, green, "^", "2026 H1"),
            (break_index, len(rows), orange, "s", "2026 Q3"),
        ]:
            batch = rows[start:end]
            volume = [row["trips_per_day"]/1000 for row in batch]
            axes[0].scatter(volume, [row["empty_miles_per_trip"] for row in batch],
                            color=color, marker=marker, label=label, s=45)
        axes[0].set(xlabel="Completed trips/day (000s)", ylabel="Empty miles / completed trip",
                    title="A. Monthly levels")
        axes[0].legend(frameon=False)
        changes = [(100*math.log(b["trips_per_day"]/a["trips_per_day"]),
                    b["empty_miles_per_trip"]-a["empty_miles_per_trip"])
                   for a, b in zip(rows, rows[1:])]
        for index, (dx, dy) in enumerate(changes, start=1):
            axes[1].scatter(dx, dy, c=orange if index >= break_index else blue,
                            marker="s" if index >= break_index else "o", s=36)
        axes[1].axhline(0, color=gray, lw=0.7)
        axes[1].axvline(0, color=gray, lw=0.7)
        axes[1].set(xlabel="Change in log daily trips (×100)", ylabel="Change in empty miles / trip",
                    title="B. Month-to-month changes")
        fig.suptitle("More trips and lower empty mileage per trip do not move in lockstep",
                     x=0.02, ha="left", fontsize=15)
        fig.savefig(output / "volume_efficiency.png", dpi=180)
        plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=ROOT / "data/derived/ghostmiles.sqlite")
    parser.add_argument("--output", type=Path, default=ROOT / "reports/phase1")
    parser.add_argument("--skip-figures", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True) as db:
        db.row_factory = sqlite3.Row
        months = [dict(row) for row in db.execute("SELECT * FROM monthly_metrics ORDER BY month")]
        quarters = [dict(row) for row in db.execute("SELECT * FROM quarterly_metrics ORDER BY quarter")]
    export_csv(args.output / "quarterly_metrics.csv", quarters)
    (args.output / "statistics.json").write_text(json.dumps(analyze(months), indent=2) + "\n")
    if not args.skip_figures:
        figures(months, args.output)


if __name__ == "__main__":
    main()
