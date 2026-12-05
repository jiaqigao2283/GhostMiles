"""Build the analytical database directly from the pinned CPUC public releases."""

import argparse
import calendar
import csv
import hashlib
import io
import json
import os
import re
import sqlite3
import tempfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from decimal import Decimal
from itertools import islice
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
STATES = ("present", "redacted", "blank", "not_applicable", "other_missing")
MISSING = {
    "redacted": {"redacted", "[redacted]"},
    "blank": {""},
    "not_applicable": {"not applicable", "n/a"},
    "other_missing": {"na", "nan", "null", "unknown"},
}
MONTH_FIELDS = {
    "TotalTrips": 1, "TotalWaiting": 100, "TotalVMTPeriod1": 100,
    "TotalVMTPeriod2": 100, "TotalVMTPeriod3": 100, "TotalVMTZEV": 100,
    "TotalPassengersCarried": 1, "TotalPMT": 100, "TotalWAVsAvail": 1,
    "TotalWAVsRequested": 1, "TotalWAVsDeclinedUnavail": 1, "TotalWAVsFulfilled": 1,
}
TRIP_FIELDS = tuple("""
TCPID RideID Waybill1 Waybill2 Waybill3 Waybill4 Waybill5 Waybill6 Waybill7
TripStartDate TripReqRequesterTract TripReqRequesterZip TripFulfilled ReasonUnfulfilled
VIN VehicleFuelType VehicleWav NumberPassengers TripAcceptDate TripPickupDate TripDropoffDate
VMTP1 VMTP2 VMTP3 EVMT PassengerMilesTraveled PickupTract DropoffTract PickupZip DropoffZip
WAVReq PoolRequest SharedProvided FaredRide RideIDMilesTraveledP23 RideIDMilesTraveledP3
""".split())
HEADERS = {
    "month": ("TCPID", "Year", "Month", *MONTH_FIELDS),
    "tract": ("TCPID", "Year", "Month", "Tract", "TripsStart", "TripsEnd"),
    "trip": TRIP_FIELDS,
}
PATTERNS = {
    "month": r"_av_+month(?:_level)?(?:_part\d+)?(?:_deployment)?",
    "tract": r"_av_+monthly_tract(?:_part\d+)?(?:_deployment)?_public",
    "trip": r"_av_+trips_part\d+(?:_deployment)?_public",
}


@dataclass
class Member:
    """Validated report rows and disclosure summaries for one ZIP member."""

    path: str
    kind: str
    count: int
    profile: dict
    records: list
    fulfilled: Counter


def disclosure(value: str) -> str:
    normalized = value.strip().casefold()
    return next((kind for kind, markers in MISSING.items() if normalized in markers), "present")


def nonnegative(value: str, scale: int = 1) -> int:
    """Use exact integer counts, centimiles, or centihours."""
    raw = value.strip()
    if not re.fullmatch(r"(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.[0-9]+)?", raw):
        raise ValueError(f"Invalid nonnegative decimal {value!r}")
    scaled = Decimal(raw.replace(",", "")) * scale
    if scaled != scaled.to_integral_value() or scaled > 2**63 - 1:
        raise ValueError(f"Unrepresentable value {value!r} at scale {scale}")
    return int(scaled)


def source_path(raw: Path, metadata: dict) -> Path:
    path = raw / metadata["filename"]
    checksum = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            checksum.update(chunk)
    if (checksum.hexdigest(), path.stat().st_size) != (metadata["sha256"], metadata["bytes"]):
        raise ValueError(f"Pinned source fingerprint mismatch: {path}")
    return path


def kind_of(path: str) -> str | None:
    parts = path.split("/")
    if "__MACOSX" in parts or "driverless" not in "/".join(parts[:-1]).lower():
        return None
    normalized = re.sub(r"[ -]+", "_", parts[-1].lower())
    return next((kind for kind, pattern in PATTERNS.items()
                 if re.fullmatch(r"psg0038152_\d{4}_\d{2}" + pattern + r"\.csv", normalized)), None)


def profile_member(archive: ZipFile, path: str, kind: str) -> Member:
    with io.TextIOWrapper(archive.open(path), encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader, [])
        trailer = header[-1:] == [""]
        canonical = header[:-1] if trailer else header
        if len(set(canonical)) != len(canonical) or set(canonical) != set(HEADERS[kind]):
            raise ValueError(f"Unrecognized {kind} schema: {path}")
        profile = {field: Counter(dict.fromkeys(STATES, 0)) for field in canonical}
        fulfilled, records, count = Counter(), [], 0
        while batch := list(islice(reader, 8192)):
            for row in batch:
                if len(row) != len(header) or (trailer and row[-1]):
                    raise ValueError(f"Malformed record in {path} after row {count}")
                count += 1
            for field, values in zip(canonical, zip(*batch)):
                frequency = Counter(values)
                if field == "TripFulfilled":
                    fulfilled.update(frequency)
                # Identifiers have high cardinality. The only disclosure markers are short.
                disclosed = 0
                for value, amount in frequency.items():
                    state = disclosure(value) if len(value.strip()) <= 14 else "present"
                    if state != "present":
                        profile[field][state] += amount
                        disclosed += amount
                profile[field]["present"] += len(batch) - disclosed
            if kind != "trip":
                records.extend(dict(zip(canonical, row)) for row in batch)
    if count == 0 or (kind == "trip" and set(fulfilled) - {"Y", "N"}):
        raise ValueError(f"Empty member or invalid fulfillment codes: {path}")
    return Member(path, kind, count, profile, records, fulfilled)


def load_release(raw: Path, metadata: dict) -> list[Member]:
    file = source_path(raw, metadata)
    with ZipFile(file) as archive:
        members = [profile_member(archive, path, kind) for path in sorted(archive.namelist())
                   if (kind := kind_of(path))]
    counts = Counter(member.kind for member in members)
    if counts["month"] != 1 or counts["tract"] != 1 or not counts["trip"]:
        raise ValueError(f"Expected one month and tract member and trip shards in {file}")
    shards = sorted(int(re.search(r"_part(\d+)", m.path.lower())[1]) for m in members if m.kind == "trip")
    if shards != list(range(len(shards))):
        raise ValueError(f"Noncontiguous trip shards in {file}: {shards}")
    return members


def month_info(record: dict, quarter: str) -> tuple[str, int]:
    year, month = int(record["Year"]), int(record["Month"])
    if not 1 <= month <= 12 or f"{year}Q{(month - 1) // 3 + 1}" != quarter:
        raise ValueError(f"Date outside filing period: {record}")
    if record["TCPID"] != "PSG0038152":
        raise ValueError(f"Unexpected carrier: {record['TCPID']!r}")
    return f"{year:04d}-{month:02d}", calendar.monthrange(year, month)[1]


def add_release(db: sqlite3.Connection, metadata: dict, members: list[Member]) -> None:
    filename, quarter = metadata["filename"], metadata["quarter"]
    for member in sorted(members, key=lambda item: (item.kind != "month", item.path)):
        provenance = (filename, member.path)
        db.execute("INSERT INTO source_member VALUES (?,?,?,?)", (*provenance, member.kind, member.count))
        db.executemany("INSERT INTO field_profile VALUES (?,?,?,?,?,?,?,?)", [
            (*provenance, field, *(counts[state] for state in STATES))
            for field, counts in sorted(member.profile.items())
        ])
        if member.kind == "month":
            for row in member.records:
                month, days = month_info(row, quarter)
                values = tuple(nonnegative(row[field], scale) for field, scale in MONTH_FIELDS.items())
                db.execute("INSERT INTO monthly_operations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                           (month, *provenance, row["TCPID"], days, *values))
        elif member.kind == "tract":
            for row in member.records:
                month, _ = month_info(row, quarter)
                if not re.fullmatch(r"0?6[0-9]{9}", row["Tract"]):
                    raise ValueError(f"Invalid California tract GEOID: {row['Tract']!r}")
                endpoints = []
                for field in ("TripsStart", "TripsEnd"):
                    state = disclosure(row[field])
                    endpoints.extend((nonnegative(row[field]) if state == "present" else None, state))
                db.execute("INSERT INTO tract_month VALUES (?,?,?,?,?,?,?,?)",
                           (month, row["Tract"].zfill(11), *provenance, *endpoints))
        else:
            db.execute("INSERT INTO trip_member_summary VALUES (?,?,?,?)",
                       (*provenance, member.fulfilled["Y"], member.fulfilled["N"]))


def validate_database(db: sqlite3.Connection, quarters: list[str]) -> None:
    """Check cross-table invariants before publishing the database."""
    checks = (
        ("foreign keys", "PRAGMA foreign_key_check"),
        ("profile denominators", """
          SELECT 1 FROM field_profile JOIN source_member USING(filename,member)
          WHERE present + redacted + blank + not_applicable + other_missing <> rows"""),
        ("three unique months per release", """
          SELECT 1 FROM monthly_metrics GROUP BY quarter HAVING count(*) <> 3"""),
        ("filing-month coverage", """
          SELECT month FROM monthly_operations EXCEPT SELECT month FROM tract_month"""),
        ("trip shard conservation", """
          SELECT 1 FROM trip_member_summary JOIN source_member USING(filename,member)
          WHERE fulfilled + unfulfilled <> rows"""),
        ("quarter reconciliation", "SELECT 1 FROM quarterly_reconciliation WHERE difference <> 0"),
        ("ZEV centimile tie-out", """
          SELECT 1 FROM monthly_metrics WHERE abs(zev_centimiles-total_centimiles) > 1"""),
    )
    for name, query in checks:
        if db.execute(query).fetchone():
            raise ValueError(f"Database validation failed: {name}")
    actual = [row[0] for row in db.execute("SELECT quarter FROM quarterly_reconciliation ORDER BY quarter")]
    if actual != quarters or db.execute("PRAGMA integrity_check").fetchone() != ("ok",):
        raise ValueError("Incomplete release inventory or SQLite integrity check failed")


def build_database(target: Path, manifest: Path, raw: Path, workers: int = 4) -> None:
    """Construct and validate a replacement before atomically publishing it."""
    manifest_data = json.loads(manifest.read_text(encoding="utf-8"))
    entries = manifest_data["files"]
    releases = sorted((entry for entry in entries if entry["kind"] == "deployment"),
                      key=lambda entry: entry["quarter"])
    quarters = [entry["quarter"] for entry in releases]
    ordinals = [int(q[:4]) * 4 + int(q[-1]) for q in quarters if re.fullmatch(r"\d{4}Q[1-4]", q)]
    if not quarters or len(ordinals) != len(quarters) or any(b-a != 1 for a,b in zip(ordinals, ordinals[1:])):
        raise ValueError("Expected a nonempty, contiguous set of deployment quarters")
    for entry in entries:
        filename = entry["filename"]
        if Path(filename).name != filename or entry["kind"] not in ("deployment", "reference_template"):
            raise ValueError("Invalid source manifest entry")
        if entry["kind"] == "reference_template":
            source_path(raw, entry)
    target.parent.mkdir(parents=True, exist_ok=True)
    descriptor, name = tempfile.mkstemp(prefix=target.name + ".", suffix=".tmp", dir=target.parent)
    os.close(descriptor)
    staging = Path(name)
    db = sqlite3.connect(staging)
    try:
        db.executescript((ROOT / "sql/schema.sql").read_text(encoding="utf-8"))
        with db, ProcessPoolExecutor(max_workers=workers) as pool:
            jobs = [pool.submit(load_release, raw, entry) for entry in releases]
            db.executemany("INSERT INTO source VALUES (?,?,?,?,?,?,?)", [
                (entry["filename"], entry["url"], entry["sha256"], entry["bytes"],
                 manifest_data["retrieved_on"], entry["kind"], entry["quarter"])
                for entry in sorted(entries, key=lambda row: row["filename"])
            ])
            for entry, job in zip(releases, jobs):
                add_release(db, entry, job.result())
                print(f"Validated {entry['quarter']}", flush=True)
            validate_database(db, quarters)
        db.close()
        staging.replace(target)
    finally:
        db.close()
        staging.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=ROOT / "data/derived/ghostmiles.sqlite")
    parser.add_argument("--manifest", type=Path, default=ROOT / "data/real/sources.json")
    parser.add_argument("--raw", type=Path, default=ROOT / "data/real/raw/cpuc")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("--workers must be positive")
    build_database(args.db, args.manifest, args.raw, args.workers)


if __name__ == "__main__":
    main()
