"""Reproducible descriptive analysis for the Data Analysis dashboard.

Run ``python -m ghostmiles.dashboard --grain quarter`` to inspect the same JSON
served by the web API. Only the existing analytical SQLite database is read.
"""
import argparse
import json
import math
from statistics import correlation, linear_regression
import sqlite3

import pandas as pd

from .ingest import ROOT

def regression(rows, x_key, y_key):
    points = [{"period": row["period"], "x": row[x_key], "y": row[y_key]}
              for row in rows if all(isinstance(row.get(key), (int, float)) and math.isfinite(row[key])
                                    for key in (x_key, y_key))]
    result = {"x": x_key, "y": y_key, "n": len(points), "excluded": len(rows)-len(points),
              "points": points, "r": None, "r2": None, "slope": None, "intercept": None}
    if len(points) < 3:
        return result | {"reason": "At least three reporting observations are required."}
    x, y = [p["x"] for p in points], [p["y"] for p in points]
    if len(set(x)) < 2 or len(set(y)) < 2:
        return result | {"reason": "Both variables must vary in the selected range."}
    slope, intercept = linear_regression(x, y)
    r = correlation(x, y)
    return result | {"r": r, "r2": r*r, "slope": slope, "intercept": intercept, "reason": None}


def aggregate(months, coverage):
    """Sum integer source units first, then calculate ratios and daily averages."""
    totals = {key: sum(row[key] for row in months) for key in
              ("completed_trips", "p1_centimiles", "p2_centimiles", "p3_centimiles", "days")}
    empty = totals["p1_centimiles"] + totals["p2_centimiles"]
    total = empty + totals["p3_centimiles"]
    trips, days = totals["completed_trips"], totals["days"]
    return {"completed_trips": trips, "total_miles": total/100, "empty_miles": empty/100,
            "occupied_miles": totals["p3_centimiles"]/100,
            "pre_request_miles": totals["p1_centimiles"]/100, "pickup_miles": totals["p2_centimiles"]/100,
            "empty_share": empty/total if total else None,
            "empty_per_trip": empty/100/trips if trips else None,
            "calendar_days": days, "month_count": len(months),
            "trips_per_day": trips/days if days else None,
            "counties": sorted({row["county_fips"] for row in coverage}),
            "reported_tract_months": sum(row["reported_tracts"] for row in coverage)}


def aggregate_frame(frame, coverage):
    """Use Pandas to sum exact source units, then reuse the metric definitions."""
    fields = ["completed_trips", "p1_centimiles", "p2_centimiles", "p3_centimiles", "days"]
    totals = {key: int(value) for key, value in frame[fields].sum().items()}
    return aggregate([totals], coverage) | {"month_count": len(frame)}


def dashboard(db_path=ROOT/"data/derived/ghostmiles.sqlite", *, grain="month", start=None, end=None):
    if grain not in {"month", "quarter"}:
        raise ValueError("Choose monthly or quarterly observations")
    with sqlite3.connect(db_path.resolve().as_uri()+"?mode=ro", uri=True) as conn:
        conn.row_factory = sqlite3.Row
        months = [dict(row) for row in conn.execute("SELECT * FROM monthly_metrics ORDER BY month")]
        coverage = [dict(row) for row in conn.execute("SELECT * FROM county_month_coverage ORDER BY month,county_fips")]
    if not months:
        raise ValueError("The analytical database contains no reporting months")
    periods = [row["month"] for row in months]
    start, end = start or periods[0], end or periods[-1]
    if start not in periods or end not in periods or start > end:
        raise ValueError("Select an ordered range within the available reporting months")
    if grain == "quarter" and (start[-2:] not in {"01", "04", "07", "10"} or end[-2:] not in {"03", "06", "09", "12"}):
        raise ValueError("Quarterly views require complete calendar quarters")
    chosen = [row for row in months if start <= row["month"] <= end]
    selected_coverage = [row for row in coverage if start <= row["month"] <= end]
    frame = pd.DataFrame(chosen)
    frame["period"] = frame["month"] if grain == "month" else frame["quarter"]
    series = []
    for period, group in frame.groupby("period", sort=True):
        names = set(group["month"])
        if grain == "quarter" and len(names) != 3:
            raise ValueError("A selected quarter is missing reporting months")
        period_coverage = [row for row in selected_coverage if row["month"] in names]
        series.append({"period": period, **aggregate_frame(group, period_coverage)})
    fits = {x: {y: regression(series, x, y) for y in ("empty_share", "empty_per_trip")}
            for x in ("completed_trips", "trips_per_day")}
    county_reference = json.loads((ROOT/"configs/v11/california-counties.json").read_text())
    return {"query": {"grain": grain, "start": start, "end": end},
            "available_months": periods, "available_quarters": sorted({row["quarter"] for row in months}),
            "summary": aggregate_frame(frame, selected_coverage), "series": series, "regressions": fits,
            "coverage": selected_coverage, "county_names": {k:v["name"] for k,v in county_reference["counties"].items()},
            "source": json.loads((ROOT/"data/real/sources.json").read_text())["source_index"],
            "data_class": "observed_regulatory_filing"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grain", choices=("month", "quarter"), default="month")
    parser.add_argument("--start")
    parser.add_argument("--end")
    args = parser.parse_args()
    print(json.dumps(dashboard(**vars(args)), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
