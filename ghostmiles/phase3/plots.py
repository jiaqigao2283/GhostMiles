"""Render publication-ready benchmarks from deterministic Phase 3 report tables."""
import argparse
import csv
from pathlib import Path

from ghostmiles.ingest import ROOT

LABELS = {"stay": "Stay", "cruise": "Cruise", "demand": "Demand", "balance": "Balance",
          "flow": "Flow (selected)", "flow_alternate": "Flow (low penalty)"}
COLORS = {"stay": "#36475a", "cruise": "#ad653e", "demand": "#aa3e68", "balance": "#00867e",
          "flow": "#095f9b", "flow_alternate": "#6058af"}


def read(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def render(folder: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    effects = read(folder / "paired_effects.csv")
    points = read(folder / "pareto.csv")
    plt.rcParams.update({
        "font.size": 10, "font.family": "DejaVu Sans", "axes.spines.top": False,
        "axes.spines.right": False, "axes.grid": True, "grid.color": "#e2e7ed",
        "axes.axisbelow": True, "axes.labelcolor": "#223040", "text.color": "#223040",
    })
    fig, axes = plt.subplots(1, 2, figsize=(10.3, 4.1), sharey=True, layout="constrained")
    policies = [p for p in LABELS if p != "stay"]
    for ax, metric, units, title in zip(axes, ("empty_miles", "served_rate"), (1, 100),
                                          ("Empty vehicle miles per day", "Completion (percentage points)")):
        for position, policy in enumerate(policies):
            row = next(r for r in effects if (r["scenario"],r["policy"],r["metric"]) == ("medium",policy,metric))
            value, lo, hi = (units*float(row[k]) for k in ("mean","ci95_low","ci95_high"))
            ax.errorbar(value, position, xerr=[[value-lo],[hi-value]], color=COLORS[policy],
                        fmt="o", capsize=4, lw=1.6)
        ax.axvline(0, color="#546270", linestyle="--", linewidth=1)
        ax.set_xlabel("Change relative to Stay")
        ax.set_title(title, loc="left", weight="medium")
        ax.grid(axis="y", visible=False)
    axes[0].set_yticks(range(len(policies)), [LABELS[p] for p in policies])
    axes[0].invert_yaxis()
    fig.suptitle("Paired policy effects in the medium-demand scenario", x=0.01, ha="left", fontsize=16)
    axes[0].text(0, -0.23, "Synthetic cohort  ·  24 paired days  ·  95% percentile intervals",
                 transform=axes[0].transAxes, fontsize=9)
    fig.savefig(folder / "medium_policy_effects.png", dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(10.3, 7), layout="constrained")
    panels = [("low", "Low demand"), ("high", "High demand"), ("event", "Unanticipated demand spike"),
              ("one_charger", "Single charger")]
    for ax, (scenario, title) in zip(axes.flat, panels):
        for p in LABELS:
            row = next(x for x in points if (x["scenario"],x["policy"]) == (scenario,p))
            on_front = row["pareto_service_empty"] == "True"
            ax.scatter(float(row["empty_miles"]), 100*float(row["completion"]),
                       s=67, marker="o" if on_front else "x", color=COLORS[p], label=LABELS[p])
        ax.set(xlabel="Mean empty vehicle miles per day", ylabel="Mean completion (%)")
        ax.set_title(title, loc="left", weight="medium")
    handles = [Line2D([], [], marker="s", linestyle="none", color=COLORS[p], label=LABELS[p])
               for p in LABELS]
    fig.legend(handles=handles, loc="outside lower center", ncols=3, frameon=False)
    fig.suptitle("Service–mileage trade-offs across operating conditions", x=0.01, ha="left", fontsize=16)
    axes[0,0].text(0, 1.12, "Circle: on the empirical two-metric frontier   ×: dominated",
                   transform=axes[0,0].transAxes, fontsize=9)
    fig.savefig(folder / "service_mileage_frontiers.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default=ROOT / "reports/phase3")
    render(parser.parse_args().folder)
