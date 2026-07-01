---
name: gcp-bigquery-metadata
description: Retrieve BigQuery table schemas, table definitions, column definitions, Dataplex/Knowledge Catalog context, and small bounded distinct-value samples using the local Google Cloud SDK. Use when the user asks to inspect a GCP BigQuery table, understand ADS datasets, profile possible column values, or ground SQL work in governed metadata.
arguments: [project, dataset, table, bq_location, dataplex_location]
allowed-tools:
  - Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/bq_table_context.py *)
  - Bash(${CLAUDE_SKILL_DIR}/scripts/bq_table_context.py *)
  - Bash(gcloud config list *)
  - Bash(gcloud auth list *)
---

# GCP BigQuery metadata workflow

Arguments are optional but recommended:

```text
/gcp-bigquery-metadata <project> <dataset> <table> [bq_location] [dataplex_location]
```

Default `bq_location` to `US` only when the user or repository context does not specify a dataset location. Default `dataplex_location` from `DATAPLEX_LOCATION`, then from `bq_location`, only if that is known to be the Dataplex/Knowledge Catalog location.

## Guardrails

- Use the bundled `scripts/bq_table_context.py` helper for all BigQuery table inspection.
- Do not run raw `bq query` for actual data reads. The helper dry-runs first, uses GoogleSQL, applies `--maximum_bytes_billed`, and limits rows.
- Do not run DDL/DML/export/IAM commands.
- Never request broad `SELECT *` samples from production-size ADS tables unless the user explicitly requires it and the helper byte cap is still in place.
- For value discovery, prefer `distinct` on one requested column at a time with a low limit.
- Summarize returned values as examples/potential values, not as complete domain enumerations, unless the table is known to be exhaustive and small.

## Commands to run

Set this once in your working notes:

```bash
HELPER="${CLAUDE_SKILL_DIR}/scripts/bq_table_context.py"
```

### 1. Check local GCP context

```bash
gcloud auth list --filter=status:ACTIVE --format='value(account)'
gcloud config list --format='text(core.project,auth.impersonate_service_account,dataplex.location)'
```

### 2. Get the table schema from BigQuery

```bash
python3 "$HELPER" schema \
  --project "$project" \
  --dataset "$dataset" \
  --table "$table" \
  --location "$bq_location"
```

### 3. Get the full BigQuery table definition

```bash
python3 "$HELPER" table-def \
  --project "$project" \
  --dataset "$dataset" \
  --table "$table" \
  --location "$bq_location"
```

Use this for table description, labels, partitioning, clustering, expiration, view query, external table config, encryption, and the raw schema object.

### 4. Get DDL from BigQuery INFORMATION_SCHEMA

```bash
python3 "$HELPER" ddl \
  --project "$project" \
  --dataset "$dataset" \
  --table "$table" \
  --location "$bq_location" \
  --max-bytes 100000000
```

Use this when the user asks for the table definition, recreate statement, or object DDL.

### 5. Get column definitions/descriptions from BigQuery metadata

```bash
python3 "$HELPER" column-defs-db \
  --project "$project" \
  --dataset "$dataset" \
  --table "$table" \
  --location "$bq_location" \
  --max-rows 1000 \
  --max-bytes 100000000
```

Use this for column names, nested field paths, data types, column descriptions, partitioning/clustering flags, and policy tags exposed through BigQuery `INFORMATION_SCHEMA`.

### 6. Get Dataplex / Knowledge Catalog metadata

First try agent-ready context:

```bash
python3 "$HELPER" dataplex-context \
  --project "$project" \
  --dataset "$dataset" \
  --table "$table" \
  --location "$bq_location" \
  --dataplex-location "$dataplex_location"
```

If detailed aspects are needed, look up the Dataplex entry:

```bash
python3 "$HELPER" dataplex-entry \
  --project "$project" \
  --dataset "$dataset" \
  --table "$table" \
  --location "$bq_location" \
  --dataplex-location "$dataplex_location" \
  --view all
```

Use Dataplex/Knowledge Catalog when the user asks for business definitions, ownership, glossary terms, governance annotations, quality/profile context, or metadata not present in BigQuery schema descriptions.

### 7. Get unique/potential values for a column

```bash
python3 "$HELPER" distinct \
  --project "$project" \
  --dataset "$dataset" \
  --table "$table" \
  --location "$bq_location" \
  --column "status" \
  --limit 50 \
  --max-bytes 100000000
```

For a filtered value check:

```bash
python3 "$HELPER" distinct \
  --project "$project" \
  --dataset "$dataset" \
  --table "$table" \
  --location "$bq_location" \
  --column "status" \
  --where "as_of_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY)" \
  --limit 50 \
  --max-bytes 100000000
```

### 8. Run a small read-only SELECT query

Only use this for user-approved, read-only inspection. Prefer a query that already aggregates or limits results.

```bash
python3 "$HELPER" select \
  --project "$project" \
  --location "$bq_location" \
  --max-rows 100 \
  --max-bytes 100000000 \
  --sql "SELECT column_name, COUNT(*) AS n FROM \\`$project.$dataset.$table\\` GROUP BY column_name ORDER BY n DESC"
```

The helper wraps the query in an outer `LIMIT`, rejects multi-statement SQL and common DDL/DML keywords, dry-runs the query, then runs it with bounded rows and bytes.

## Response format

When reporting results back to the user:

1. Identify the table as `project.dataset.table` and include the BigQuery location if known.
2. Separate BigQuery technical metadata from Dataplex/Knowledge Catalog business metadata.
3. For column value discovery, include `value_json` and `row_count`; call them sampled/discovered values unless the query scans the entire relevant population under an explicit filter.
4. Note if Dataplex lookup failed or returned only partial aspect keys. In that case, fall back to BigQuery schema, `INFORMATION_SCHEMA`, and table DDL.
