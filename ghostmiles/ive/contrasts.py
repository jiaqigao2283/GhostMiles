"""Reproduce prewritten exploratory policy-to-policy contrasts from run records."""
import argparse
import csv
from pathlib import Path

from ghostmiles.ingest import ROOT
from ghostmiles.phase3.evaluate import interval, write_csv


def contrast(rows):
    base = {(row["policy"],row["seed"]):row for row in rows if row["scenario"]=="base"}
    seeds = sorted(seed for policy,seed in base if policy=="ive")
    for reference in ("greedy","reposition","no_adaptive","no_uncertainty"):
        pairs = [(base["ive",seed],base[reference,seed]) for seed in seeds]
        if any(any(a[k]!=b[k] for k in ("passenger_sha256","parcel_sha256")) for a,b in pairs):
            raise ValueError("Unpaired demand in contrast")
        for metric in ("contribution","total_miles","served_rate"):
            values = [float(a[metric])-float(b[metric]) for a,b in pairs]
            yield {"policy":"ive","reference":reference,"metric":metric,**interval(values,81800)}


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder",type=Path,default=ROOT/"reports/phase4")
    folder = parser.parse_args().folder
    with (folder/"runs.csv").open(newline="",encoding="utf-8") as stream:
        write_csv(folder/"exploratory_contrasts.csv",list(contrast(csv.DictReader(stream))))
