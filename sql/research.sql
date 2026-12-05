-- Metrics by reporting month. Divide integer centimiles only after aggregation.
SELECT month, trips_per_day, completed_trips, p3_centimiles / 100.0 AS occupied_miles,
       empty_centimiles / 100.0 AS empty_miles, empty_share, empty_miles_per_trip
FROM monthly_metrics ORDER BY month;

-- Mile-weighted quarterly shares and empty VMT per completed trip.
SELECT * FROM quarterly_metrics ORDER BY quarter;

-- Filed operating-domain coverage by county. This is not a measure of demand.
SELECT * FROM county_month_coverage ORDER BY month, county_fips;

-- A release-level tie-out. Nonzero differences require investigation.
SELECT * FROM quarterly_reconciliation ORDER BY quarter;

-- Fraction of records withheld and the other disclosure states.
SELECT sm.kind, fp.field, sum(fp.present) AS present, sum(fp.redacted) AS redacted,
       sum(fp.blank) AS blank, sum(fp.not_applicable) AS not_applicable,
       sum(fp.other_missing) AS other_missing
FROM field_profile fp JOIN source_member sm USING(filename, member)
GROUP BY sm.kind, fp.field ORDER BY sm.kind, fp.field;
