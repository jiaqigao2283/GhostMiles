"""Read-only queries for the two analytical pages."""
from dataclasses import dataclass, asdict
from functools import lru_cache
import json
import sqlite3
from ghostmiles.ingest import ROOT

DATABASE = ROOT / "data/derived/ghostmiles.sqlite"

@dataclass(frozen=True)
class HistoricalInput:
    grain: str = "month"
    start: str = "2025-01"
    end: str = "2026-09"

    def __post_init__(self):
        import re
        if self.grain not in {"month","quarter"} or any(
            not re.fullmatch(r"20\d{2}-(0[1-9]|1[0-2])", x) for x in (self.start,self.end)
        ) or self.start > self.end:
            raise ValueError("Specify month or quarter and an ordered YYYY-MM range")
        if self.grain=="quarter" and (self.start[-2:] not in {"01","04","07","10"}
                                     or self.end[-2:] not in {"03","06","09","12"}):
            raise ValueError("Quarter summaries require whole-quarter date boundaries")


@lru_cache(maxsize=1)
def county_reference() -> dict:
    return json.loads((ROOT/"configs/v11/california-counties.json").read_text(encoding="utf-8"))


def history(req: HistoricalInput) -> dict:
    q=req.grain
    field="month" if q=="month" else "quarter"
    if not DATABASE.is_file():
        raise FileNotFoundError("Analytical database is unavailable")
    with sqlite3.connect(DATABASE.resolve().as_uri()+"?mode=ro",uri=True) as conn:
        conn.execute("PRAGMA query_only=ON")
        conn.row_factory=sqlite3.Row
        query=f"""
        SELECT {field} AS period, sum(completed_trips) AS completed_trips,
               sum(total_centimiles)/100.0 AS total_miles,
               sum(p3_centimiles)/100.0 AS occupied_miles,
               sum(p1_centimiles)/100.0 AS pre_request_miles,
               sum(p2_centimiles)/100.0 AS pickup_miles,
               sum(empty_centimiles)/100.0 AS empty_miles,
               1.0*sum(empty_centimiles)/NULLIF(sum(total_centimiles),0) AS empty_share,
               sum(empty_centimiles)/100.0/NULLIF(sum(completed_trips),0) AS empty_per_trip
        FROM monthly_metrics WHERE month BETWEEN ? AND ? GROUP BY {field} ORDER BY {field}"""
        series=[dict(r) for r in conn.execute(query,(req.start,req.end))]
        coverage=[dict(r) for r in conn.execute(
            """SELECT month,county_fips,reported_tracts FROM county_month_coverage
               WHERE month BETWEEN ? AND ? ORDER BY month,county_fips""",(req.start,req.end))]
    reference = county_reference()
    for row in coverage:
        row["county_name"] = reference["counties"].get(row["county_fips"], {}).get("name")
    if not series:
        raise ValueError("The requested range has no filed monthly observations")
    summary = {key: sum(row[key] for row in series) for key in ("completed_trips", "empty_miles", "total_miles")}
    summary["empty_share"] = summary["empty_miles"] / summary["total_miles"] if summary["total_miles"] else None
    with sqlite3.connect(DATABASE.resolve().as_uri()+"?mode=ro", uri=True) as conn:
        months = conn.execute("SELECT count(*) FROM monthly_metrics WHERE month BETWEEN ? AND ?", (req.start, req.end)).fetchone()[0]
    base = {"summary": summary, "month_count": months, "data_class": "observed_regulatory_filing"}
    return base|{"series":series,"coverage_rows":coverage,"query":asdict(req),"county_reference":reference,
                 "source":"CPUC Waymo Driverless Deployment · pinned public releases"}



def filed_trip_records():
    with sqlite3.connect(DATABASE.resolve().as_uri()+"?mode=ro", uri=True) as conn:
        return conn.execute("SELECT COALESCE(SUM(fulfilled + unfulfilled), 0) FROM trip_member_summary").fetchone()[0]
