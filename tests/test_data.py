"""Data parser, database constraints and complete Phase 0 reconciliation tests."""

import csv
import json
import sqlite3
import unittest
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from ghostmiles.analysis import ranks
from ghostmiles.ingest import ROOT, STATES, build_database, disclosure, kind_of, nonnegative, profile_member


class ParserTests(unittest.TestCase):
    def test_disclosure_and_precision(self):
        self.assertEqual(disclosure("  Redacted "), "redacted")
        self.assertEqual(disclosure("0"), "present")
        self.assertEqual(disclosure("NULL"), "other_missing")
        self.assertEqual(disclosure(" "), "blank")
        self.assertEqual(disclosure("Not applicable"), "not_applicable")
        self.assertEqual(nonnegative("1,245.02", 100), 124502)
        for bad in ["-1", "NaN", "1,23", "1.001", "1e2", ""]:
            with self.subTest(value=bad), self.assertRaises(ValueError):
                nonnegative(bad, 100)

    def test_excludes_drivered_and_apple_metadata(self):
        name = "PSG0038152_2026_11_AV_Trips_Part0-Deployment-Public.csv"
        self.assertEqual(kind_of("Waymo/Driverless Deployment/" + name), "trip")
        self.assertIsNone(kind_of("Waymo/Drivered/" + name))
        self.assertIsNone(kind_of("__MACOSX/Driverless Deployment/" + name))

    def test_trailing_column_must_be_empty(self):
        with TemporaryDirectory() as directory:
            with ZipFile(Path(directory) / "fixture.zip", "w") as archive:
                archive.writestr("tract.csv", "TCPID,Year,Month,Tract,TripsStart,TripsEnd,\n"
                                 "PSG0038152,2025,1,6037139705,Redacted,0,ignored?\n")
                with self.assertRaisesRegex(ValueError, "Malformed"):
                    profile_member(archive, "tract.csv", "tract")

    def test_failed_publication_keeps_existing_database(self):
        with TemporaryDirectory() as directory:
            directory = Path(directory)
            path = directory / "database.sqlite"
            path.write_bytes(b"existing")
            manifest = directory / "source.json"
            source = directory / "source.zip"
            source.write_bytes(b"invalid")
            manifest.write_text(json.dumps({"retrieved_on": "2026-12-05", "files": [{
                "kind": "deployment", "quarter": "2025Q1", "filename": source.name,
                "sha256": "0" * 64, "bytes": 7, "url": "https://example.com",
            }]}))
            with self.assertRaisesRegex(ValueError, "fingerprint mismatch"):
                build_database(path, manifest, directory, workers=1)
            self.assertEqual(path.read_bytes(), b"existing")
            self.assertFalse(list(directory.glob("*.tmp")))

    def test_average_tied_ranks(self):
        self.assertEqual(ranks([5, 1, 5, 3]), [3.5, 1, 3.5, 2])


class FilingIntegrationTests(unittest.TestCase):
    def setUp(self):
        database = ROOT / "data/derived/ghostmiles.sqlite"
        self.db = sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)
        self.addCleanup(self.db.close)
        self.old = json.loads((ROOT / "reports/audit.json").read_text())

    def test_reconciles_all_source_field_profiles(self):
        for release in self.old["releases"]:
            for table in release["tables"]:
                key = release["archive"], table["member"]
                self.assertEqual(self.db.execute(
                    "SELECT rows FROM source_member WHERE filename=? AND member=?", key
                ).fetchone(), (table["rows"],))
                observed = self.db.execute("""
                    SELECT field, present, redacted, blank, not_applicable, other_missing
                    FROM field_profile WHERE filename=? AND member=?
                """, key)
                expected = {field: tuple(counts[state] for state in STATES)
                            for field, counts in table["fields"].items()}
                self.assertEqual({row[0]: row[1:] for row in observed}, expected)

    def test_month_values_coverage_and_quarter_totals(self):
        with (ROOT / "reports/monthly_vmt.csv").open(newline="") as stream:
            baseline = list(csv.DictReader(stream))
        metrics = list(self.db.execute("""
            SELECT month, completed_trips, p1_centimiles, p2_centimiles, p3_centimiles,
                   total_centimiles, empty_centimiles FROM monthly_metrics ORDER BY month
        """))
        self.assertEqual(len(metrics), 21)
        for data, source in zip(metrics, baseline):
            self.assertEqual(data, (source["month"], int(source["TotalTrips"]), *[
                int(100*Decimal(source[field])) for field in (
                    "TotalVMTPeriod1", "TotalVMTPeriod2", "TotalVMTPeriod3", "total_vmt", "empty_vmt"
                )
            ]))
        with (ROOT / "reports/county_month_coverage.csv").open(newline="") as stream:
            coverage = [(r["month"], r["county_fips"], int(r["reported_tracts"]))
                        for r in csv.DictReader(stream)]
        self.assertEqual(list(self.db.execute("SELECT * FROM county_month_coverage ORDER BY 1,2")), coverage)
        self.assertEqual(self.db.execute("SELECT count(*),count(DISTINCT geoid) FROM tract_month").fetchone(),
                         (49422, 6298))
        reconciliation = list(self.db.execute("SELECT * FROM quarterly_reconciliation ORDER BY 1"))
        self.assertEqual(len(reconciliation), 7)
        for row, old in zip(reconciliation, self.old["quarter_checks"]):
            self.assertEqual(row, (old["quarter"], int(old["completed_trips"]),
                                   old["trip_fulfilled_Y"], old["trip_fulfilled_N"], 0))
        self.assertEqual(self.db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
