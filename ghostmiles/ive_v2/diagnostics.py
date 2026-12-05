"""Analyze locked runs without retuning the policy or changing exogenous cohorts."""
import argparse
import csv
from pathlib import Path

from ghostmiles.ingest import ROOT
from ghostmiles.phase3.evaluate import interval, write_csv

from .benchmark import ABLATIONS


def diagnose(items):
    base={(r["policy"],r["seed"]):r for r in items if r["case"]=="base"}
    seeds=sorted(seed for policy,seed in base if policy=="ive2")
    out=[]
    for p in ABLATIONS:
        pairs=[(base[p,seed],base["ive2",seed]) for seed in seeds]
        if any(a["px_sha"]!=b["px_sha"] or a["parcel_sha"]!=b["parcel_sha"] for a,b in pairs):
            raise ValueError("Unpaired ablation")
        for m in ("contribution","total_miles","served_rate","resolution_mean_s","parcels_delivered"):
            delta=[float(a[m])-float(b[m]) for a,b in pairs]
            out.append({"case":"base","policy":p,"reference":"ive2","metric":m,**interval(delta,94825)})
    for comparison in ("stay","ive1"):
        pairs=[(base["ive2",seed],base[comparison,seed]) for seed in seeds]
        # Cancel the difference in the cost of fleet-hours after the same nominal close.
        delta=[float(a["contribution"])-float(b["contribution"])+6*(
               float(a["fleet_hours"])-float(b["fleet_hours"])) for a,b in pairs]
        out.append({"case":"base","policy":"ive2","reference":comparison,
                    "metric":"fixed_nominal_fleet_hour_contribution",**interval(delta,94825)})
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder",type=Path,default=ROOT/"reports/phase45")
    folder=parser.parse_args().folder
    with (folder/"runs.csv").open(newline="",encoding="utf-8") as stream:
        write_csv(folder/"diagnostics.csv",diagnose(list(csv.DictReader(stream))))
