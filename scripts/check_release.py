"""Verify pinned local release inputs and reproduce a fresh paired playback.

Run from the repository root with python -m scripts.check_release.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
from time import monotonic

from ghostmiles.agent.tools import Budget, ResearchTools, digest
from ghostmiles.ingest import ROOT, source_path
from ghostmiles.web.playback import PlaybackRequest, play

ROAD_CACHE_SHA256 = "5ab9ddf21f1d653f0a29aa13c845eae862079d6ec69c4d2520b1dfc14299f3a9"
OD_SHA256 = "18e59c5d0b79dbc07ef5e4172600e0b2495fd0531a6219da80d3b3a42f466a26"


def checksum(file: Path) -> str:
    with file.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def database_digest(file: Path) -> str:
    """Digest the database's SQL content independently of page layout."""
    with sqlite3.connect(file.resolve().as_uri() + "?mode=ro", uri=True) as db:
        if db.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
            raise ValueError("SQLite quick_check failed")
        if db.execute("PRAGMA foreign_key_check").fetchone() is not None:
            raise ValueError("SQLite foreign_key_check failed")
        result = hashlib.sha256()
        for line in db.iterdump():
            result.update((line + "\n").encode("utf-8"))
        return result.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rebuilt-db", type=Path)
    args = parser.parse_args()
    tools = ResearchTools()
    manifest = json.loads((ROOT / "data/real/sources.json").read_text())
    for entry in manifest["files"]:
        source_path(ROOT / "data/real/raw/cpuc", entry)
    print("Verified", len(manifest["files"]), "pinned CPUC source files")
    cams = ROOT / "data/derived/phase3/cams-west-la.json.gz"
    if checksum(cams) != ROAD_CACHE_SHA256 or checksum(tools.roads) != OD_SHA256:
        raise ValueError("The original CAMS snapshot and OD digests are required for exact reproduction")
    print("Verified original CAMS and OD digests")
    content = database_digest(tools.db)
    if args.rebuilt_db and content != database_digest(args.rebuilt_db):
        raise ValueError("Rebuilt analytical database differs from the existing database")
    print("Analytical database SQL digest:", content)
    cohorts = set()
    for policy in ("ive1", "ive2"):
        request = PlaybackRequest(policy=policy, hours=12)
        first, second = [play(tools, request, Budget(96, 1, monotonic()+75)) for _ in range(2)]
        gold = digest(first)
        if gold != digest(second):
            raise ValueError(f"{policy} output changed between fresh runs")
        cohorts.add(first["cohort_sha256"])
        print(policy, "deterministic output SHA-256:", gold)
    if len(cohorts) != 1:
        raise ValueError("IVE versions did not receive the same exogenous cohort")
    print("Paired exogenous cohort SHA-256:", cohorts.pop())


if __name__ == "__main__":
    main()
