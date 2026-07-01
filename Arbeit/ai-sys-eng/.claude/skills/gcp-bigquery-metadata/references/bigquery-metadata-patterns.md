# BigQuery metadata patterns

Use these patterns through `scripts/bq_table_context.py`; do not paste them directly into raw `bq query` unless doing a manual review.

## BigQuery table resource forms

- `bq` resource argument: `PROJECT:DATASET.TABLE`
- GoogleSQL table reference: `` `PROJECT.DATASET.TABLE` ``
- Dataplex / Knowledge Catalog FQN for a BigQuery table: `bigquery:PROJECT.DATASET.TABLE`

## Technical schema

```bash
bq --project_id=PROJECT --location=LOCATION --format=json show --schema=true PROJECT:DATASET.TABLE
```

Returns BigQuery schema fields, modes, data types, and nested field structures.

## Full table definition

```bash
bq --project_id=PROJECT --location=LOCATION --format=json show PROJECT:DATASET.TABLE
```

Use for descriptions, labels, partitioning, clustering, expiration, encryption, external table config, view SQL, and schema.

## DDL / recreate statement

```sql
SELECT table_catalog, table_schema, table_name, table_type, ddl
FROM `PROJECT.DATASET.INFORMATION_SCHEMA.TABLES`
WHERE table_name = 'TABLE'
LIMIT 1;
```

## Column definitions from BigQuery metadata

```sql
SELECT
  c.ordinal_position,
  fp.column_name,
  fp.field_path,
  fp.data_type,
  c.is_nullable,
  c.is_partitioning_column,
  c.clustering_ordinal_position,
  fp.description,
  fp.policy_tags
FROM `PROJECT.DATASET.INFORMATION_SCHEMA.COLUMN_FIELD_PATHS` AS fp
LEFT JOIN `PROJECT.DATASET.INFORMATION_SCHEMA.COLUMNS` AS c
  ON c.table_catalog = fp.table_catalog
 AND c.table_schema = fp.table_schema
 AND c.table_name = fp.table_name
 AND c.column_name = fp.column_name
WHERE fp.table_name = 'TABLE'
ORDER BY c.ordinal_position, fp.field_path;
```

Use this over plain schema when you need nested field paths, descriptions, policy tags, and partition/clustering flags in one result.

## Distinct / potential values

```sql
SELECT
  TO_JSON_STRING(`COLUMN`) AS value_json,
  COUNT(1) AS row_count
FROM `PROJECT.DATASET.TABLE`
WHERE `COLUMN` IS NOT NULL
GROUP BY value_json
ORDER BY row_count DESC, value_json
LIMIT 50;
```

Always dry-run and byte-cap first. Treat results as discovered values for the scanned population, not a complete domain dictionary unless the query scans the complete relevant table/filter.

## Dataplex / Knowledge Catalog lookup

```bash
gcloud --project=PROJECT --format=json dataplex entries lookup \
  bigquery:PROJECT.DATASET.TABLE \
  --location=DATAPLEX_LOCATION \
  --view=all
```

```bash
gcloud --project=PROJECT dataplex context lookup \
  --location=DATAPLEX_LOCATION \
  --resources=DATAPLEX_ENTRY_RESOURCE_NAME \
  --all-schema-fields \
  --context-format=json
```

Use Dataplex / Knowledge Catalog for business definitions, ownership, glossary context, data quality/profile context, relationships, governed aspects, and metadata not present in BigQuery schema descriptions.
