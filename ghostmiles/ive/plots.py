"""Render static economic trade-offs and the versioned Idle Value Map."""
import argparse
import csv
import json
from pathlib import Path
from statistics import mean

from ghostmiles.ingest import ROOT


def rows(path):
    with path.open(newline="",encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def draw(folder):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import TwoSlopeNorm

    plt.rcParams.update({"font.size":10,"font.family":"DejaVu Sans","text.color":"#213044",
                         "axes.spines.top":False,"axes.spines.right":False,
                         "axes.grid":True,"axes.axisbelow":True,"grid.color":"#e4e9ef"})
    runs = rows(folder/"runs.csv")
    outputs = rows(folder/"idle_value_map.csv")
    fig,ax = plt.subplots(figsize=(8.7,5.4),layout="constrained")
    names = {"stay":"Stay","reposition":"Passenger reposition","dedicated":"Dedicated","offpeak":"Off-peak",
             "greedy":"Greedy","opportunity":"Opportunity","ive":"IVE"}
    offsets = {"offpeak":(5,-14),"greedy":(5,5),"ive":(-14,12),"opportunity":(10,-17),
               "stay":(6,-12),"reposition":(-20,10),"dedicated":(5,-4)}
    colors = ["#4b5a70","#617ca3","#ae5273","#d18831","#496a8c","#5c619c","#00796b"]
    for (key,label),color in zip(names.items(),colors):
        subset = [row for row in runs if row["scenario"]=="base" and row["policy"]==key]
        x,y = (mean(float(row[field]) for row in subset)
               for field in ("incremental_system_miles","incremental_contribution"))
        failures = sum(row["service_violation"]=="True" for row in subset)
        ax.scatter(x,y,c=color,s=72,marker="D" if key=="ive" else "o")
        ax.annotate(f"{label} ({failures}/16)",(x,y),xytext=offsets[key],textcoords="offset points",fontsize=9)
    ax.margins(x=.18,y=.20)
    ax.axhline(0,color="#546270",lw=.8)
    ax.axvline(0,color="#546270",lw=.8)
    ax.set(xlabel="Incremental system miles per day vs passenger-only Stay",
           ylabel="Incremental modeled contribution (USD/day)")
    ax.set_title("Delivery can add contribution and still add miles",loc="left",fontsize=16)
    ax.text(0,-.19,"West LA synthetic baseline · Mean across 16 paired days · Labels show passenger guard violations",
            transform=ax.transAxes,fontsize=9)
    fig.savefig(folder/"economic_tradeoffs.png",dpi=180)
    plt.close(fig)

    config = json.loads((ROOT/"configs/phase3/west-la.json").read_text())
    zones = [z for z in config["zones"] if any(r["merchant_zone"]==z["id"] and int(r["offered"]) for r in outputs)]
    hours = [8,12,16,20]
    by_cell = {(r["merchant_zone"],int(r["hour_block"])):r for r in outputs}
    fig,(left,right) = plt.subplots(1,2,figsize=(10.5,5.8),layout="constrained",
                                  gridspec_kw={"width_ratios":[1.15,1]})
    matrix = [[float(cell["mean_value"]) if (cell:=by_cell[z["id"],h])["mean_value"] else float("nan")
               for h in hours] for z in zones]
    extent = max(abs(v) for line in matrix for v in line if v==v)
    norm = TwoSlopeNorm(vmin=-extent,vcenter=0,vmax=extent)
    image = left.imshow(matrix,cmap="BrBG",norm=norm,aspect="auto")
    left.grid(False)
    left.set_yticks(range(len(zones)),[z["name"] for z in zones])
    left.set_xticks(range(len(hours)),[f"{h:02d}–{h+4:02d}" for h in hours])
    left.set_xlabel("Request hour block")
    left.set_title("Mean decision-time value (USD)",loc="left",fontsize=12)
    for i,line in enumerate(matrix):
        for j,value in enumerate(line):
            if value==value:
                color="white" if abs(value)>.62*extent else "#173042"
                left.text(j,i,f"{value:+.1f}",ha="center",va="center",color=color)
    fig.colorbar(image,ax=left,shrink=.7,label="USD per quoted offer")
    for z in config["zones"]:
        offers = sum(int(by_cell[z["id"],h]["offered"]) for h in hours)
        right.scatter(z["longitude"],z["latitude"],s=26+offers*.18,color="#00796b" if offers else "#a1adba")
        if offers:
            dx,dy = (5,-10) if z["id"]=="culver_city" else (4,7)
            right.annotate("Culver City" if z["id"]=="culver_city" else z["name"],(z["longitude"],z["latitude"]),xytext=(dx,dy),
                           textcoords="offset points",fontsize=8)
    right.margins(.18)
    right.set_xticks([-118.48,-118.44,-118.40])
    right.set(xlabel="Longitude",ylabel="Latitude")
    right.set_title("Synthetic merchant locations",loc="left",fontsize=12)
    fig.suptitle("Idle Value Map · first technically feasible quote per offer",x=.02,ha="left",fontsize=15)
    fig.savefig(folder/"idle_value_map.png",dpi=180)
    plt.close(fig)

    fig,ax = plt.subplots(figsize=(8.5,4.4),layout="constrained")
    profile = []
    for h in hours:
        stage = [r for r in outputs if int(r["hour_block"])==h]
        profile.append([sum(int(r[k]) for r in stage) for k in ("offered","quoted","completed")])
    for j,(label,color) in enumerate(zip(("Offered","Feasible quote","Completed"),("#526b83","#ac7b2e","#00796b"))):
        ax.plot(hours,[p[j]/16 for p in profile],"o-",color=color,label=label)
    ax.set_xticks(hours,[f"{h:02d}–{h+4:02d}" for h in hours])
    ax.set(xlabel="Offer arrival window",ylabel="Orders per day")
    ax.set_title("Feasible and completed orders vary across the day",loc="left",fontsize=15)
    ax.legend(frameon=False)
    fig.savefig(folder/"idle_opportunity_profile.png",dpi=180)
    plt.close(fig)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder",type=Path,default=ROOT/"reports/phase4")
    draw(parser.parse_args().folder)
