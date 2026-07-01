# Claude Code BigQuery Metadata Skill + Hook

This package contains a Claude Code Skill and PreToolUse Hook for safe BigQuery metadata inspection through the local Google Cloud SDK.

> Note: Claude Code expects files under `.claude/`. Some unzip/file-browser tools hide dot-directories, so this package also includes a visible `claude/` mirror with the same files. Use either the included `install.sh` script or copy `claude/` into your repo as `.claude/`.

## What it does

- Gets a BigQuery table schema with `bq show --schema=true`.
- Gets the full BigQuery table resource definition with `bq show`.
- Gets DDL from `INFORMATION_SCHEMA.TABLES`.
- Gets column and nested-field definitions from `INFORMATION_SCHEMA.COLUMNS` and `INFORMATION_SCHEMA.COLUMN_FIELD_PATHS`.
- Gets Dataplex / Knowledge Catalog entries and agent context with `gcloud dataplex`.
- Runs bounded read-only SELECTs and distinct-value discovery with a dry run, maximum bytes billed, and row limits.
- Blocks unsafe raw `bq` commands in Claude Code through a PreToolUse hook.

## Included files

```text
.claude/                                  # Direct Claude Code target layout; may be hidden by file browsers
  skills/gcp-bigquery-metadata/SKILL.md
  skills/gcp-bigquery-metadata/scripts/bq_table_context.py
  skills/gcp-bigquery-metadata/references/bigquery-metadata-patterns.md
  hooks/bq_guard.py
  settings.example.json

claude/                                   # Visible mirror of .claude/ for easier inspection/copying
  skills/gcp-bigquery-metadata/SKILL.md
  skills/gcp-bigquery-metadata/scripts/bq_table_context.py
  skills/gcp-bigquery-metadata/references/bigquery-metadata-patterns.md
  hooks/bq_guard.py
  settings.example.json

install.sh
MANIFEST.txt
README.md
```

## Install in a repo

From inside the unzipped package:

```bash
./install.sh /path/to/your/repo
```

Or copy manually:

```bash
cp -R claude /path/to/your/repo/.claude
cd /path/to/your/repo
chmod +x .claude/skills/gcp-bigquery-metadata/scripts/bq_table_context.py
chmod +x .claude/hooks/bq_guard.py
cp .claude/settings.example.json .claude/settings.json
```

If your repo already has `.claude/settings.json`, merge the `hooks.PreToolUse` block from `.claude/settings.example.json` rather than overwriting it.

## GCP setup

Use normal Google Cloud SDK authentication. Prefer service-account impersonation in enterprise environments.

```bash
gcloud auth login
gcloud config set project YOUR_PROJECT
# Optional, recommended when your platform uses service accounts:
gcloud config set auth/impersonate_service_account YOUR_SA@YOUR_PROJECT.iam.gserviceaccount.com
```

Set default locations when useful:

```bash
export BQ_LOCATION=US
export DATAPLEX_LOCATION=us-central1
export BQ_METADATA_MAX_BYTES=100000000
export BQ_METADATA_MAX_ROWS=100
```

## Typical Claude Code usage

Invoke the skill directly:

```text
/gcp-bigquery-metadata YOUR_PROJECT YOUR_DATASET YOUR_TABLE US us-central1
```

Then ask Claude Code to retrieve:

- The schema.
- The table definition.
- The DDL.
- Column definitions from BigQuery metadata.
- Dataplex / Knowledge Catalog context.
- Potential values for a named column.

## Manual helper examples

```bash
python3 .claude/skills/gcp-bigquery-metadata/scripts/bq_table_context.py schema \
  --project YOUR_PROJECT --dataset YOUR_DATASET --table YOUR_TABLE --location US
```

```bash
python3 .claude/skills/gcp-bigquery-metadata/scripts/bq_table_context.py table-def \
  --project YOUR_PROJECT --dataset YOUR_DATASET --table YOUR_TABLE --location US
```

```bash
python3 .claude/skills/gcp-bigquery-metadata/scripts/bq_table_context.py ddl \
  --project YOUR_PROJECT --dataset YOUR_DATASET --table YOUR_TABLE --location US
```

```bash
python3 .claude/skills/gcp-bigquery-metadata/scripts/bq_table_context.py column-defs-db \
  --project YOUR_PROJECT --dataset YOUR_DATASET --table YOUR_TABLE --location US \
  --max-rows 1000 --max-bytes 100000000
```

```bash
python3 .claude/skills/gcp-bigquery-metadata/scripts/bq_table_context.py distinct \
  --project YOUR_PROJECT --dataset YOUR_DATASET --table YOUR_TABLE --location US \
  --column status --limit 50 --max-bytes 100000000
```

```bash
python3 .claude/skills/gcp-bigquery-metadata/scripts/bq_table_context.py dataplex-context \
  --project YOUR_PROJECT --dataset YOUR_DATASET --table YOUR_TABLE \
  --location US --dataplex-location us-central1
```

## Required permissions

For metadata-only operations, the account needs BigQuery table metadata permissions such as `bigquery.tables.get` and `bigquery.tables.list`. For query execution, it also needs `bigquery.jobs.create`; for actual data values from `distinct` or `select`, it needs data read access on the target table. Dataplex entry lookup for BigQuery also relies on source-system permission such as `bigquery.tables.get`.

## Security notes

The hook and helper are guardrails for Claude Code behavior, not a substitute for IAM, VPC Service Controls, data classification controls, or enterprise approval workflows. Keep production data access least-privileged, keep byte caps low by default, and review any broad SELECT request.
