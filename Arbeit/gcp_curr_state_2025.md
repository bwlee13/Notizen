# HLDI - GCP ADS Architecture

## Role Context

Subdomain is the platform team for HLDI. Owns the GCP ADS and DPC ADS buildout that all HLDI domains (Originations, Servicing, Capital Markets, Customer Experience) leverage. Also delivers cross-product data assets that join/conform data across those domains.

---

## Architecture Flow

```
[Orchestration]
SOR -> [CDMNext Ingestion] -> Raw (BQ) -> Sanitized (BQ - append delta, apply SCD2) ->
[C² Framework]
Conformed (BQ) -> Curated (BQ view) -> (optional) File -> Consumers
```

---

## 1. Ingestion

- **Ownership:** Enterprise framework — CDMNext (Controlled Data Movement)
- **Composer DAG:** 1 DAG per ingestion table
- **DAG contents:** Source connection details, extraction SQL, reference to target Raw BQ table
- **Delta logic:** If data exists in Raw, pull max timestamp and extract only new deltas from SOR. If no timestamp exists, default to full historical pull.
- **Processing:** Dataproc (Spark) under the hood
- **Scope boundary:** Subdomain's responsibility is limited to DAG configuration. CDMNext handles the full ingestion lifecycle (extraction, scanning, landing).
- **Constraint:** Teradata SORs enforce a max connection limit. Multiple parallel spark workers can exhaust the pool.

## 2. Orchestration

- **Purpose:** Orchestrate daily table loads for a list of tables by running CDM ingestion jobs for the defined set of tables, then move a finished table from Raw -> Sanitized and mark table as ready for downstream processing. Queue to go through every table.
- **Composer DAG:** Manages a set of tables belonging to a single SOR.
- **Execution model:**
  - Kicks off ingestion jobs for each table in the set.
  - Runs tables in parallel where possible.
  - On failure: table goes back in queue with exponential backoff and retry.
  - Enforces concurrency limits to respect Teradata connection caps.
- **Raw -> Sanitized promotion:**
  - Once a table's daily deltas land in Raw, orchestration appends them into the corresponding Sanitized table.
  - Applies SCD2: marks updated/deleted records as inactive, sets effective end timestamps.
- **Completion:** When a table reaches Sanitized, orchestration emits a notification that the table is ready for downstream consumption.

## 3. C² Framework (Curation & Conformance)

HL Cloud's custom framework. Executes all transformation logic from Sanitized -> Conformed -> Curated -> (optional) Data File.

### Components

- **Job Config (JSON in GCS):** One config per pipeline/deliverable (e.g., FR Y-14M). Defines:
  - Table dependencies (cross-dataset, cross-domain)
  - Ordered steps array (references to SQL files in GCS)
  - Output targets
- **Job DAG (Python):** Thin entrypoint per deliverable (e.g., `fry14m_job.py`). Reads the config from GCS and executes steps sequentially.
- **SQL Steps (GCS):** Business logic lives in SQL files. Each step is a discrete transformation.

### Execution Flow

1. **Dependency gate:** Wait for all required Sanitized tables to be loaded for the current day.
2. **SQL step execution:** Run steps in order. Typical pattern:
   - Join multiple Sanitized tables → write to Conformed zone table.
   - Optionally create a Curated zone view over the Conformed table.
   - Optionally produce a data file output to GCS.
3. **Notification:** On completion, publish a PubSub message (e.g., `file_ready` or `table_ready`). Downstream consumers subscribe with filters to receive only relevant notifications, pull data, and acknowledge.

### Output Types

- BigQuery Conformed tables
- BigQuery Curated views
- Data files in GCS (e.g., regulatory report extracts)

### Downstream Delivery

- PubSub topic/subscription model
- Subscription filters route notifications to specific consumers (e.g., on-prem Linux applications)
- Consumer pulls data and acknowledges the notification
