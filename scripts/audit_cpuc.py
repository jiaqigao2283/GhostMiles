#!/usr/bin/env python3
"""Audit pinned CPUC Waymo driverless deployment releases (Python 3.9+)."""

import argparse
import calendar
import csv
import hashlib
import io
import json
import re
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal
from itertools import islice
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/real/raw/cpuc"
MANIFEST = ROOT / "data/real/sources.json"
OUTPUT = ROOT / "reports"
PRODUCT = "observed_regulatory_filing"
MARKERS = {
    "blank": {"", " ", "\t"},
    "redacted": {"Redacted", "REDACTED", "redacted", "[Redacted]"},
    "not_applicable": {"Not applicable", "Not Applicable", "N/A", "n/a"},
    "other_missing": {"NA", "NaN", "NULL", "null", "Unknown", "UNKNOWN"},
}
MISSING_VALUES = set.union(*MARKERS.values())
MILE_FIELDS = tuple(f"TotalVMTPeriod{i}" for i in (1, 2, 3))
TRIP_CATEGORIES = {"TCPID", "TripFulfilled", "NumberPassengers", "VehicleFuelType", "FaredRide"}


def fingerprint(path):
    with path.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256") if hasattr(hashlib, "file_digest") else None
        if digest is None:
            digest = hashlib.sha256()
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                digest.update(chunk)
    return {"bytes": path.stat().st_size, "sha256": digest.hexdigest()}


def verify_source(entry, download):
    path = RAW / entry["filename"]
    expected = {key: entry[key] for key in ("bytes", "sha256")}
    if path.exists() and fingerprint(path) == expected:
        return path
    if not download:
        raise ValueError(f"Missing or changed source: {path}. Use --download to restore the pinned file.")
    RAW.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=RAW, delete=False) as temp:
        temporary = Path(temp.name)
        try:
            with urlopen(entry["url"], timeout=120) as response:
                for chunk in iter(lambda: response.read(1024 * 1024), b""):
                    temp.write(chunk)
            temp.close()
            if fingerprint(temporary) != expected:
                raise ValueError(f"Downloaded file differs from pinned release: {entry['url']}")
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    return path


def table_kind(member):
    path = Path(member)
    parts = path.parts
    if "__MACOSX" in parts or path.name.startswith("._") or path.suffix.lower() != ".csv":
        return None
    if not any("driverless" in part.lower() for part in parts[:-1]):
        return None
    name = re.sub(r"[\s-]+", "_", path.stem.lower())
    for kind, pattern in {
        "tract": r"_av_+monthly_tract(?:_|$)",
        "month": r"_av_+month(?:_level)?(?:_part\d+)?(?:_deployment)?$",
        "trip": r"_av_+trips_part\d+(?:_|$)",
    }.items():
        if re.search(pattern, name):
            return kind
    return None


def month_key(record):
    year, month = int(record["Year"]), int(record["Month"])
    return f"{year:04d}-{month:02d}"


def number(value):
    result = Decimal(value.replace(",", ""))
    if not result.is_finite() or result < 0:
        raise ValueError(f"Expected a finite nonnegative number, found {value!r}")
    return result


def metrics(totals):
    p1, p2, p3 = (totals[field] for field in MILE_FIELDS)
    total = p1 + p2 + p3
    empty = p1 + p2
    trips = totals["TotalTrips"]
    return {
        "total_vmt": total, "empty_vmt": empty,
        "empty_share": empty / total if total else None,
        "empty_miles_per_completed_trip": empty / trips if trips else None,
        "p2_miles_per_completed_trip": p2 / trips if trips else None,
        "p1_share": p1 / total if total else None,
        "p2_share": p2 / total if total else None,
    }


def profile_csv(archive, name, kind):
    categories = defaultdict(Counter)
    records = []
    row_count = 0
    with archive.open(name) as raw, io.TextIOWrapper(raw, encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader)
        source_width = len(header)
        trailing_empty = header[-1:] == [""]
        if trailing_empty:
            header = header[:-1]
        if not header or not all(header) or len(header) != len(set(header)):
            raise ValueError(f"Invalid headers in {name}")
        counts = {field: Counter() for field in header}
        while batch := list(islice(reader, 8192)):
            if any(len(row) != source_width for row in batch):
                raise ValueError(f"Inconsistent row width in {name} near line {reader.line_num}")
            if trailing_empty and any(row[-1] for row in batch):
                raise ValueError(f"Unnamed column contains data in {name}")
            row_count += len(batch)
            for field, values in zip(header, zip(*batch)):
                frequencies = Counter(values)
                for status, tokens in MARKERS.items():
                    counts[field][status] += sum(frequencies[token] for token in tokens)
                if kind == "trip" and field in TRIP_CATEGORIES:
                    categories[field].update(frequencies)
            if kind != "trip":
                records.extend(dict(zip(header, row)) for row in batch)
    for statuses in counts.values():
        statuses["present"] = row_count - sum(statuses.values())
    return row_count, counts, records, categories, trailing_empty


def profile_release(path, quarter):
    result = {
        "quarter": quarter, "archive": path.name, "tables": [], "inventory": [],
        "trip_categories": defaultdict(Counter), "month_rows": [], "tract_rows": [],
    }
    with ZipFile(path) as archive:
        for info in archive.infolist():
            if info.is_dir():
                continue
            kind = table_kind(info.filename)
            result["inventory"].append({
                "member": info.filename, "uncompressed_bytes": info.file_size,
                "audited_table": kind,
            })
            if not kind:
                continue
            rows, fields, records, categories, trailing_empty = profile_csv(archive, info.filename, kind)
            result["tables"].append({"kind": kind, "member": info.filename, "rows": rows, "fields": fields,
                                     "empty_unnamed_trailing_column": trailing_empty})
            for field, values in categories.items():
                result["trip_categories"][field].update(values)
            if kind != "trip":
                result[f"{kind}_rows"].extend(records)
    kinds = Counter(table["kind"] for table in result["tables"])
    if not kinds["trip"] or kinds["month"] != 1 or kinds["tract"] != 1:
        raise ValueError(f"Unexpected audited members in {path}: {kinds}")
    return result


def summarize(releases):
    monthly, coverage, tracts, key_set, summaries, county_first = [], [], set(), set(), [], {}
    totals = Counter()
    all_fields = defaultdict(Counter)
    for release in releases:
        quarter = release["quarter"]
        year, q = quarter.split("Q")
        months = [f"{year}-{month:02d}" for month in range(3 * int(q) - 2, 3 * int(q) + 1)]
        rows = release.pop("month_rows")
        if sorted(map(month_key, rows)) != months:
            raise ValueError(f"Missing, duplicate or out-of-quarter month totals for {quarter}")
        completed = 0
        for row in sorted(rows, key=month_key):
            month = month_key(row)
            values = {field: number(value) for field, value in row.items() if field not in {"TCPID", "Year", "Month"}}
            completed += values["TotalTrips"]
            totals.update({field: value for field, value in values.items() if field != "TotalWAVsAvail"})
            monthly.append({"data_class": PRODUCT, "quarter": quarter, "month": month,
                            **values, **metrics(values)})
        by_month = defaultdict(Counter)
        for row in release.pop("tract_rows"):
            month = month_key(row)
            if month not in months:
                raise ValueError(f"Out-of-quarter tract-month in {quarter}: {month}")
            raw_tract = row["Tract"].strip()
            if not re.fullmatch(r"[0-9]{10,11}", raw_tract):
                raise ValueError(f"Invalid tract GEOID in {quarter}: {raw_tract!r}")
            geoid = raw_tract.zfill(11)
            key = (month, geoid)
            if key in key_set:
                raise ValueError(f"Duplicate tract-month: {key}")
            key_set.add(key)
            tracts.add(geoid)
            county = geoid[:5]
            county_first[county] = min(month, county_first.get(county, month))
            by_month[month][county] += 1
        if sorted(by_month) != months:
            raise ValueError(f"Incomplete tract month coverage for {quarter}")
        for month, counties in sorted(by_month.items()):
            coverage.extend({"data_class": PRODUCT, "month": month, "county_fips": county,
                             "reported_tracts": count} for county, count in sorted(counties.items()))
        field_counts = defaultdict(Counter)
        for table in release["tables"]:
            for field, statuses in table["fields"].items():
                all_fields[table["kind"], field].update(statuses)
                if table["kind"] == "trip":
                    field_counts[field].update(statuses)
        trip_rows = sum(table["rows"] for table in release["tables"] if table["kind"] == "trip")
        fulfilled = release["trip_categories"]["TripFulfilled"]
        summaries.append({
            "quarter": quarter, "trip_rows": trip_rows, "completed_trips": completed,
            "trip_fulfilled_Y": fulfilled["Y"], "trip_fulfilled_N": fulfilled["N"],
            "trip_fulfilled_other": trip_rows - fulfilled["Y"] - fulfilled["N"],
            "completed_minus_trip_fulfilled_Y": int(completed) - fulfilled["Y"],
            "trip_fields": field_counts,
        })
    month_names = [row["month"] for row in monthly]
    first, last = month_names[0], month_names[-1]
    year, month = map(int, last.split("-"))
    summary = {
        "data_class": PRODUCT, "filing_period_start": first + "-01",
        "filing_period_end": f"{last}-{calendar.monthrange(year, month)[1]:02d}",
        "months": month_names, "monthly_totals": totals, "metrics": metrics(totals),
        "trip_rows": sum(row["trip_rows"] for row in summaries),
        "fields_by_table": {kind: {field: counts for (table, field), counts in all_fields.items()
                                   if table == kind} for kind in ("month", "tract", "trip")},
        "unique_tract_geoids": len(tracts), "tract_month_rows": len(key_set),
        "county_first_reported_month": county_first, "quarter_checks": summaries,
        "releases": releases,
    }
    return summary, monthly, coverage


def write_csv(path, rows):
    fieldnames = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="Restore missing or changed pinned sources")
    parser.add_argument("--workers", type=int, default=4, help="Quarter-level worker processes")
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("--workers must be positive")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    paths = [(entry, verify_source(entry, args.download)) for entry in manifest["files"]]
    inputs = [(path, entry["quarter"]) for entry, path in paths if entry["kind"] == "deployment"]
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        futures = [executor.submit(profile_release, path, quarter) for path, quarter in inputs]
        releases = []
        for (_, quarter), future in zip(inputs, futures):
            releases.append(future.result())
            print(f"Audited {quarter}", flush=True)
    summary, monthly, coverage = summarize(releases)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "audit.json").write_text(
        json.dumps(summary, default=str, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    write_csv(OUTPUT / "monthly_vmt.csv", monthly)
    write_csv(OUTPUT / "county_month_coverage.csv", coverage)
    print(f"Audited {len(monthly)} months and {summary['tract_month_rows']:,} tract-month rows.")


if __name__ == "__main__":
    main()
