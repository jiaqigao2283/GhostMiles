"""Static report figures for IVE 2.0 paired effects and calibration."""
import argparse
import csv
import json
from pathlib import Path

from ghostmiles.ingest import ROOT


def read(file):
    with file.open(newline="",encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def render(folder):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    effects=read(folder/"paired_effects.csv")
    risk=read(folder/"service_risk.csv")
    receipt=json.loads((folder/"receipt.json").read_text())
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9.5,"axes.spines.top":False,
                         "axes.spines.right":False,"axes.axisbelow":True,"grid.color":"#e0e7ed",
                         "text.color":"#203548"})
    cases=["base","surge","forecast_failure","parcel_surge","charger_failure",
           "slow_roads","handoff_tail","small_fleet","weak_margin","compound"]
    labels=["Base","Passenger surge","Forecast error","Parcel surge","Charger stress",
            "Slow roads","Handoff tail","Small fleet","Weak margin","Compound"]
    fig,axes=plt.subplots(1,3,figsize=(12.6,5.3),sharey=True,layout="constrained")
    for ax,field,u,title in zip(axes,("contribution","total_miles","served_rate"),(1,1,100),
                                ("Modeled contribution (USD/day)","Total fleet miles/day","Completion (pp)")):
        for i,case in enumerate(cases):
            r=next(r for r in effects if r["case"]==case and r["policy"]=="ive2"
                   and r["reference"]=="ive1" and r["metric"]==field)
            a,b,c=(float(r[k])*u for k in ("mean","ci95_low","ci95_high"))
            ax.errorbar(a,i,xerr=[[max(0,a-b)],[max(0,c-a)]],color="#007969",fmt="o",capsize=3)
        ax.axvline(0,color="#5c6e80",linestyle="--",lw=1)
        ax.set(title=title,xlabel="IVE 2.0 minus IVE 1.0")
        ax.grid(axis="x")
    axes[0].set_yticks(range(len(cases)),labels)
    axes[0].invert_yaxis()
    fig.suptitle("The effect of multi-action control depends on the operating condition",fontsize=15)
    fig.savefig(folder/"paired_tradeoffs.png",dpi=180)
    plt.close(fig)

    fig,axes=plt.subplots(1,2,figsize=(12,5.2),layout="constrained")
    axis=axes[0]
    entries=[("matched_stay","Matched Stay","#365d87"),("surge_stay","Surge Stay","#bd7e37"),
             ("ive2_policy_shift","IVE 2.0 policy shift","#007969")]
    for key,label,color in entries:
        row=receipt["prediction_validation"][key]["horizons"][1]
        axis.plot([x["mean_prediction"] for x in row["bins"]],[x["frequency"] for x in row["bins"]],
                  marker="o",label=label,color=color)
    axis.plot([0,1],[0,1],ls="--",color="#78899a")
    axis.set(xlabel="Predicted 20-minute idle survival",ylabel="Observed synthetic frequency",
             title="Calibration shifts with the operating regime",xlim=(0,1),ylim=(0,1))
    axis.legend(frameon=False)
    axis.grid()
    axis=axes[1]
    for i,case in enumerate(cases):
        for policy,delta,color in (("ive1",-.14,"#365d87"),("ive2",.14,"#007969")):
            r=next(row for row in risk if row["case"]==case and row["policy"]==policy
                   and float(row["completion_tolerance_pp"])==1)
            p,lo,hi=[100*float(r[k]) for k in ("rate","ci95_low","ci95_high")]
            axis.errorbar(p,i+delta,xerr=[[max(0,p-lo)],[max(0,hi-p)]],color=color,fmt="o",capsize=3,
                          label=policy.upper().replace("IVE","IVE ") if i==0 else None)
    axis.set_yticks(range(len(cases)),labels)
    axis.invert_yaxis()
    axis.set(xlabel="Daily passenger threshold violations (%)",title="Uncertainty remains across 32 days")
    handles,labels_risk=axis.get_legend_handles_labels()
    fig.legend(handles,labels_risk,frameon=False,loc="outside lower right",ncol=2)
    axis.grid(axis="x")
    fig.savefig(folder/"risk_and_calibration.png",dpi=180)
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder",type=Path,default=ROOT/"reports/phase45")
    render(parser.parse_args().folder)
