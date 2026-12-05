PRAGMA foreign_keys = ON;
PRAGMA user_version = 1;

CREATE TABLE source (
    filename TEXT PRIMARY KEY,
    url TEXT NOT NULL,
    sha256 TEXT NOT NULL CHECK(length(sha256) = 64),
    bytes INTEGER NOT NULL CHECK(bytes > 0),
    retrieved_on TEXT NOT NULL,
    kind TEXT NOT NULL CHECK(kind IN ('deployment','reference_template')),
    quarter TEXT UNIQUE,
    CHECK((kind = 'deployment') = (quarter IS NOT NULL))
);
CREATE TABLE source_member (
    filename TEXT REFERENCES source(filename) NOT NULL,
    member TEXT NOT NULL,
    kind TEXT NOT NULL CHECK(kind IN ('month','tract','trip')),
    rows INTEGER NOT NULL CHECK(rows > 0),
    PRIMARY KEY(filename, member)
);
CREATE TABLE monthly_operations (
    month TEXT PRIMARY KEY CHECK(length(month) = 7),
    filename TEXT NOT NULL,
    member TEXT NOT NULL,
    carrier_id TEXT NOT NULL,
    days INTEGER NOT NULL CHECK(days BETWEEN 28 AND 31),
    completed_trips INTEGER NOT NULL CHECK(completed_trips >= 0),
    waiting_centihours INTEGER NOT NULL CHECK(waiting_centihours >= 0),
    p1_centimiles INTEGER NOT NULL CHECK(p1_centimiles >= 0),
    p2_centimiles INTEGER NOT NULL CHECK(p2_centimiles >= 0),
    p3_centimiles INTEGER NOT NULL CHECK(p3_centimiles >= 0),
    zev_centimiles INTEGER NOT NULL CHECK(zev_centimiles >= 0),
    passengers INTEGER NOT NULL CHECK(passengers >= 0),
    passenger_centimiles INTEGER NOT NULL CHECK(passenger_centimiles >= 0),
    wav_available INTEGER NOT NULL CHECK(wav_available >= 0),
    wav_requested INTEGER NOT NULL CHECK(wav_requested >= 0),
    wav_unavailable INTEGER NOT NULL CHECK(wav_unavailable >= 0),
    wav_fulfilled INTEGER NOT NULL CHECK(wav_fulfilled >= 0),
    FOREIGN KEY(filename, member) REFERENCES source_member(filename, member)
);
CREATE TABLE tract_month (
    month TEXT REFERENCES monthly_operations(month) NOT NULL,
    geoid TEXT NOT NULL CHECK(length(geoid) = 11 AND geoid NOT GLOB '*[^0-9]*'),
    filename TEXT NOT NULL,
    member TEXT NOT NULL,
    trips_start INTEGER CHECK(trips_start >= 0),
    trips_start_status TEXT NOT NULL CHECK(trips_start_status IN ('present','redacted','blank','not_applicable','other_missing')),
    trips_end INTEGER CHECK(trips_end >= 0),
    trips_end_status TEXT NOT NULL CHECK(trips_end_status IN ('present','redacted','blank','not_applicable','other_missing')),
    CHECK((trips_start IS NOT NULL) = (trips_start_status = 'present')),
    CHECK((trips_end IS NOT NULL) = (trips_end_status = 'present')),
    PRIMARY KEY(month, geoid),
    FOREIGN KEY(filename, member) REFERENCES source_member(filename, member)
);
CREATE TABLE trip_member_summary (
    filename TEXT NOT NULL,
    member TEXT NOT NULL,
    fulfilled INTEGER NOT NULL CHECK(fulfilled >= 0),
    unfulfilled INTEGER NOT NULL CHECK(unfulfilled >= 0),
    PRIMARY KEY(filename, member),
    FOREIGN KEY(filename, member) REFERENCES source_member(filename, member)
);
CREATE TABLE field_profile (
    filename TEXT NOT NULL,
    member TEXT NOT NULL,
    field TEXT NOT NULL,
    present INTEGER NOT NULL CHECK(present >= 0),
    redacted INTEGER NOT NULL CHECK(redacted >= 0),
    blank INTEGER NOT NULL CHECK(blank >= 0),
    not_applicable INTEGER NOT NULL CHECK(not_applicable >= 0),
    other_missing INTEGER NOT NULL CHECK(other_missing >= 0),
    PRIMARY KEY(filename, member, field),
    FOREIGN KEY(filename, member) REFERENCES source_member(filename, member)
);
CREATE VIEW monthly_metrics AS
SELECT m.*, s.quarter, 'observed_regulatory_filing' AS data_class,
       p1_centimiles + p2_centimiles AS empty_centimiles,
       p1_centimiles + p2_centimiles + p3_centimiles AS total_centimiles,
       1.0 * (p1_centimiles + p2_centimiles) /
         NULLIF(p1_centimiles + p2_centimiles + p3_centimiles, 0) AS empty_share,
       (p1_centimiles + p2_centimiles) / 100.0 /
         NULLIF(completed_trips, 0) AS empty_miles_per_trip,
       1.0 * completed_trips / days AS trips_per_day
FROM monthly_operations m JOIN source s USING(filename);

CREATE VIEW quarterly_metrics AS
SELECT quarter, sum(days) AS days, sum(completed_trips) AS completed_trips,
       sum(p1_centimiles) / 100.0 AS p1_miles,
       sum(p2_centimiles) / 100.0 AS p2_miles,
       sum(p3_centimiles) / 100.0 AS occupied_miles,
       sum(empty_centimiles) / 100.0 AS empty_miles,
       1.0 * sum(empty_centimiles) / NULLIF(sum(total_centimiles), 0) AS empty_share,
       sum(empty_centimiles) / 100.0 / NULLIF(sum(completed_trips), 0) AS empty_miles_per_trip
FROM monthly_metrics GROUP BY quarter;

CREATE VIEW county_month_coverage AS
SELECT month, substr(geoid, 1, 5) AS county_fips, count(*) AS reported_tracts
FROM tract_month GROUP BY month, county_fips;

CREATE VIEW quarterly_reconciliation AS
WITH trip_counts AS (
    SELECT filename, sum(fulfilled) AS fulfilled_rows, sum(unfulfilled) AS unfulfilled_rows
    FROM trip_member_summary GROUP BY filename
), month_counts AS (
    SELECT filename, sum(completed_trips) AS completed_trips FROM monthly_operations GROUP BY filename
)
SELECT s.quarter, m.completed_trips, t.fulfilled_rows, t.unfulfilled_rows,
       m.completed_trips - t.fulfilled_rows AS difference
FROM source s JOIN trip_counts t USING(filename) JOIN month_counts m USING(filename);
