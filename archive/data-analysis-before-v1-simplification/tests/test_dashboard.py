"""Analytical regression checks for the Data Analysis entry point."""
import json
from math import isclose
from unittest import TestCase
from zipfile import ZipFile

from ghostmiles.dashboard import dashboard, regression
from ghostmiles.ingest import ROOT, kind_of, nonnegative, profile_member, source_path


class DashboardTests(TestCase):
    def test_full_series_matches_original_release_months(self):
        raw = []
        manifest = json.loads((ROOT/"data/real/sources.json").read_text())
        for metadata in manifest["files"]:
            if metadata["kind"] != "deployment":
                continue
            with ZipFile(source_path(ROOT/"data/real/raw/cpuc", metadata)) as archive:
                for name in archive.namelist():
                    if kind_of(name) == "month":
                        raw.extend(profile_member(archive, name, "month").records)
        result = dashboard()
        self.assertEqual(len(result["series"]), len(raw))
        by_month = {row["period"]: row for row in result["series"]}
        for source in raw:
            month = f"{int(source['Year']):04d}-{int(source['Month']):02d}"
            row = by_month[month]
            p1, p2, p3 = [nonnegative(source[key], 100) for key in
                          ("TotalVMTPeriod1", "TotalVMTPeriod2", "TotalVMTPeriod3")]
            self.assertEqual(row["completed_trips"], nonnegative(source["TotalTrips"], 1))
            self.assertEqual(row["total_miles"], (p1+p2+p3)/100)
            self.assertEqual(row["empty_miles"], (p1+p2)/100)
            self.assertEqual(row["empty_share"], (p1+p2)/(p1+p2+p3))
        self.assertEqual(result["summary"]["completed_trips"], sum(r["completed_trips"] for r in result["series"]))

    def test_quarters_weight_ratios_and_calendar_days(self):
        monthly = dashboard(start="2025-01", end="2025-03")
        quarterly = dashboard(grain="quarter", start="2025-01", end="2025-03")
        row = quarterly["series"][0]
        self.assertEqual(row["calendar_days"], 90)
        self.assertEqual(row["month_count"], 3)
        self.assertEqual(row["completed_trips"], monthly["summary"]["completed_trips"])
        self.assertAlmostEqual(row["empty_share"], row["empty_miles"]/row["total_miles"])
        self.assertAlmostEqual(row["empty_per_trip"], row["empty_miles"]/row["completed_trips"])
        self.assertAlmostEqual(row["trips_per_day"], row["completed_trips"]/90)
        unweighted = sum(r["empty_share"] for r in monthly["series"])/3
        self.assertFalse(isclose(row["empty_share"], unweighted, abs_tol=1e-5))

    def test_unequal_duration_and_invalid_ranges(self):
        a, b = dashboard(start="2025-01", end="2025-01"), dashboard(start="2025-02", end="2025-03")
        self.assertEqual(a["summary"]["calendar_days"], 31)
        self.assertEqual(b["summary"]["calendar_days"], 59)
        for query in ({"start":"2024-01"}, {"start":"2026-09", "end":"2025-01"},
                      {"grain":"quarter", "start":"2025-02", "end":"2025-03"}, {"grain":"year"}):
            with self.assertRaises(ValueError):
                dashboard(**query)

    def test_known_ols_and_unavailable_samples(self):
        rows = [{"period":str(i), "x":i, "y":7-2*i} for i in range(1,5)]
        fit = regression(rows, "x", "y")
        self.assertEqual(fit["slope"], -2)
        self.assertEqual(fit["intercept"], 7)
        self.assertEqual(fit["r"], -1)
        self.assertEqual(fit["r2"], 1)
        self.assertIsNone(regression(rows[:2], "x", "y")["r"])
        self.assertIsNone(regression([r|{"y":1} for r in rows], "x", "y")["r"])
        filtered = regression(rows+[{"period":"missing", "x":None, "y":3}], "x", "y")
        self.assertEqual(filtered["excluded"], 1)
        self.assertEqual(filtered["n"], 4)
        json.dumps(dashboard(), allow_nan=False)
