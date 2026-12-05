# CPUC analytical database

The database is rebuilt from the unmodified release ZIPs and the reference workbook in the [source manifest](../data/real/sources.json). The [independent ingester](../ghostmiles/ingest.py) streams CSV in bounded chunks and composes a new SQLite file in the destination directory. A failed validation prevents replacement of the previous database. Raw ZIP members outside month, tract, and trip remain available in the source archives. The Phase 0 audit inventories them.

## Schema and unit conventions

| Table | Grain and primary key | Contents |
| --- | --- | --- |
| source | source filename | URL, SHA-256, byte size, retrieval date, role, quarter |
| source_member | filename and ZIP path | Core CSV file role and row count |
| monthly_operations | reporting month | Carrier and provenance, complete filing metrics as exact integer counts, centimiles or centihours |
| tract_month | month and 11-character GEOID | Source link, endpoint counts when disclosed, field-specific disclosure states |
| trip_member_summary | filename and ZIP path | Fulfilled and unfulfilled counts by shard |
| field_profile | filename, ZIP path and field | Counts of all five disclosure states for every named column |

The reference workbook is fingerprinted metadata. Trip rows are streamed to produce disclosure and reconciliation results. Individual ride identifiers and requests are not materialized in the analytical database. No statistical imputation is applied. Blank, withheld, not applicable and unknown/null fields retain separate statuses. A published zero is present. Monthly numeric cells are required. Source headers, date ranges, coverage, disclosure denominators, shard counts, and ZEV VMT are checked before publication. Duplicate months and tract-months fail through SQL constraints.

Inspect [schema](../sql/schema.sql) and [example queries](../sql/research.sql). Quarterly ratios weight by relevant denominators. Report output CSVs and PNGs can be regenerated from the database. The Phase 1 tests compare each auditable Phase 0 core file profile and quarterly result against the independent build rather than using those snapshots as inputs.
