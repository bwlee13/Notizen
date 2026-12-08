# HLADS — Metadata-Driven Composer Framework Redesign

**Status:** Proposed solution design  
**Scope:** Source ingestion, sanitized SCD2 processing, downstream readiness, resource management and operational recovery.

## 1. Objectives and requirements

- Replace table-specific DAG definitions with reusable JSON-driven DAG factories, organized by SOR where applicable.
- Require source pools for every SOR, including sources without established hard limits.
- Manage weighted source connection consumption across concurrent CDM Spark jobs.
- Distinguish CDM submission acceptance from actual ingestion success.
- Release Airflow workers during external execution while retaining source capacity.
- Start SCD2 independently for each successfully ingested table; do not wait for the entire SOR.
- Preserve table-level execution history, retries, readiness and operational visibility.
- Use only Composer, Pub/Sub, Cloud Functions, GCS and BigQuery. No Firestore.
- Handle duplicate/missing events, ambiguous submissions, hung jobs and overlapping runs safely.

## 2. Current state

CDM is an asynchronous black box. An ingestion DAG submits metadata and immediately succeeds, while CDM continues extracting data. A second DAG waits for Pub/Sub or BigQuery audit evidence before processing `sanitized.s_<table>` into `sanitized.t_<table>` using SCD2. This creates redundant DAGs, waiting tasks, polling overhead and misleading success states.

```mermaid
flowchart LR
 A[SOR orchestrator] --> B[Table ingestion DAG]
 A --> C[Waiting SCD2 DAG]
 B --> D[CDM Spark job]
 B --> E[Premature DAG success]
 D --> F[Pub/Sub and BQ audit]
 F --> C
 C --> G[SCD2]
```

## 3. Target architecture

```mermaid
flowchart TD
 G[GCS configuration] --> A[SOR DAG factory and runtime configuration]
 A --> P[Weighted source pool]
 P --> O[Reusable CDM deferrable operator]
 O --> R[GCS durable resource reservation]
 O --> C[CDM Spark ingestion]
 C --> E[Pub/Sub completion]
 C --> B[CDM BigQuery audit]
 E --> F[Cloud Function]
 F --> M[GCS completion marker]
 M --> T[Airflow Triggerer]
 T --> O
 O --> S[SCD2 task in separate BQ pool]
 S --> Q[Table readiness event]
 Q --> D[Conformed and curated workflows]
 B --> X[Reconciliation DAG]
 X --> M
 X --> R
 O --> H[Framework BQ audit]
 S --> H
```

| Component | Responsibility |
|---|---|
| Composer | Scheduling, mapped tasks, pools, dependencies and retries |
| Triggerer | Asynchronous completion checks without worker occupation |
| CDM | External Spark extraction and landing ingestion |
| Pub/Sub | Completion and readiness event transport |
| Cloud Functions | Normalize, correlate and persist completion events |
| GCS | Versioned metadata, completion markers, durable reservations |
| BigQuery | SCD2, historical audit, reconciliation and reporting |

Composer owns normal workflow progression. Cloud Functions do not directly modify Airflow task state or independently trigger normal SCD2 execution.

## 4. DAG organization and initiation

| DAG | Start mechanism | Purpose |
|---|---|---|
| `hlads_<sor>_sanitized` | Schedule or controlled manual run | Ingestion through SCD2 and readiness |
| `hlads_<product>_conformed` | Dependency readiness | Conformed subject-area processing |
| `hlads_<product>_curated` | Readiness or schedule | Reporting and exports |
| `hlads_reconciliation` | Scheduled, initially every five minutes | Missing events and unresolved reservations |
| `hlads_recovery` | Controlled manual run | Recovery and replay |

Use a shared DAG factory with a locally deployed SOR registry. Do not query GCS or BigQuery at DAG parse time. Load and validate pipeline JSON at runtime and pin its object generation/version for the cycle. Adding a table should require metadata only, provided its resource/weight combination is already deployed.

```mermaid
flowchart TD
 A[Load and validate configuration] --> B[Register cycle and executions]
 B --> C[Group by source pool and weight]
 C --> D[Mapped table A: prepare and CDM]
 C --> E[Mapped table B: prepare and CDM]
 D --> F[SCD2 A]
 E --> G[SCD2 B]
 F --> H[Publish readiness A]
 G --> I[Publish readiness B]
 H --> J[Finalize SOR cycle]
 I --> J
```

Use dynamically mapped task groups with depth-first dependencies so each table advances independently. Finalization runs after all required paths reach terminal states and explicitly fails the DAG if required executions failed or remain unresolved. Validate installed Airflow mapping limits and chunk oversized groups if necessary.

## 5. Metadata contracts

### SOR configuration

```json
{
  "sor": "msp",
  "enabled": true,
  "schedule": "0 2 * * *",
  "timezone": "America/New_York",
  "max_active_runs": 1,
  "failure_policy": "continue_independent",
  "pipelines": ["msp/loan_master.json", "msp/account_master.json"]
}
```

Schedule, timezone, active-run limits and supported pool/weight combinations are deployment-time properties. Pipeline membership is runtime metadata.

### Resource configuration

```json
{
  "resource_id": "msp_prod_ingestion",
  "resource_type": "source_database",
  "database": "msp_prod",
  "principal": "msp_ingestion_sa",
  "hard_connection_limit": 10,
  "pool_capacity": 8,
  "include_deferred": true
}
```

### Pipeline configuration

```json
{
  "pipeline_id": "msp.loan_master",
  "enabled": true,
  "source": {"table": "LOAN_MASTER", "resource_id": "msp_prod_ingestion"},
  "ingestion": {
    "type": "incremental",
    "partition_column": "LOAN_ID",
    "num_partitions": 4,
    "watermark_column": "LAST_UPDATE_TS"
  },
  "resources": {"pool_slots": 4},
  "target": {
    "landing_table": "sanitized.s_loan_master",
    "sanitized_table": "sanitized.t_loan_master"
  },
  "transformation": {"type": "SCD2", "primary_keys": ["LOAN_ID"]},
  "execution": {"priority": 10, "max_attempts": 3, "sla_minutes": 120}
}
```

Validate JSON against schemas, reject invalid or oversized weights, and retain immutable configuration references. Values above are illustrative.

## 6. Weighted pools and queue management

Pool scope is the physical source database and authentication principal, not necessarily the SOR. SORs sharing a connection resource must share a pool. Set safe capacities for all sources, including those without hard limits. Reserve headroom until actual JDBC connection usage is measured.

| Pool | Illustrative capacity | Include deferred |
|---|---:|---|
| `msp_prod_ingestion` | 8 | Yes |
| `shaw_prod_ingestion` | 10 | Yes |
| `mode_prod_ingestion` | 15 | Yes |
| `lsbo_prod_ingestion` | 5 | Yes |
| `bq_sanitized` | 30 | Yes when limiting external BQ jobs |
| `bq_conformed` | 15 | Same principle |
| `bq_curated` | 10 | Same principle |
| `framework_control` | 5 | As appropriate |

`pool_slots` represents a conservative connection reservation, not necessarily Spark worker count or `num_partitions`. Account for metadata connections, retries and speculative execution.

Example: 50 tables share a 10-slot pool. Jobs weighted 4, 3 and 2 occupy nine slots. A one-slot job may start; a six-slot job waits until enough capacity is available. When a job terminates, the scheduler admits eligible queued work rather than waiting for a fixed batch. Priority and scheduler behavior affect ordering; monitor starvation of larger jobs.

Airflow pool and pool_slots are static operator arguments. Group runtime pipeline configurations by `(resource_id, pool_slots)` and generate mapped task groups for supported combinations at DAG parse time. Priority may also require static grouping or deployment configuration depending on the installed version.

## 7. Asynchronous ingestion and completion

A custom `CDMIngestionOperator` owns the complete external ingestion lifecycle in one task:

1. Airflow admits the task through its weighted source pool.
2. Register the attempt and acquire durable GCS resource ownership before submission.
3. Submit CDM metadata and capture correlation identifiers.
4. Defer using a custom asynchronous trigger; release the worker but retain pool slots.
5. Triggerer checks the attempt-specific GCS completion marker using nonblocking I/O, initially every 15–30 seconds with jitter/backoff.
6. On terminal evidence, emit `TriggerEvent`; Airflow resumes the operator.
7. Validate the result and release the durable reservation only when resource termination is confirmed.
8. Return success or raise failure. On success, the mapped SCD2 task becomes eligible immediately.

```mermaid
sequenceDiagram
 participant A as Airflow operator
 participant G as GCS
 participant C as CDM
 participant F as Cloud Function
 participant T as Triggerer
 A->>G: Reserve capacity and register attempt
 A->>C: Submit ingestion
 C-->>A: Accepted / correlation ID
 A->>T: Defer; worker released, pool retained
 C-->>F: Pub/Sub terminal event
 F->>G: Conditional completion marker write
 loop Asynchronous polling
 T->>G: Read attempt marker
 end
 T-->>A: TriggerEvent; resume
 A->>G: Release confirmed reservation
 A->>A: Complete ingestion; enable SCD2
```

| Stage | Worker | Source pool | Triggerer |
|---|---|---|---|
| Awaiting scheduler capacity | No | No | No |
| Submission | Yes | Yes | No |
| Deferred CDM execution | No | Yes | Yes |
| Resume/validation | Yes | Yes | No |
| Confirmed terminal | No | Released | No |
| SCD2 | As needed | No | As needed |

The DAG can remain active for hours without continuously occupying workers. Triggerer capacity, scheduler and metadata database usage still require sizing.

## 8. Pub/Sub and GCS completion signaling

A centralized Cloud Function subscribes to CDM completion messages, validates and correlates the exact attempt, normalizes status and conditionally creates an immutable marker at `completions/cdm/<cdm_execution_id>.json` (or a verified unique attempt key).

```json
{
  "execution_id": "msp.loan_master__20261202",
  "attempt_id": "msp.loan_master__20261202__01",
  "cdm_execution_id": "CDM-849203",
  "status": "SUCCESS",
  "completed_at": "2026-12-02T07:15:00Z",
  "rows_ingested": 125410
}
```

Use GCS create-if-absent generation preconditions. Identical duplicates are no-ops; conflicting results are quarantined and reconciled. Acknowledge events only after required persistence succeeds. Configure retries and dead-letter handling. Handle events arriving before submission responses by retaining the original event for later correlation.

GCS markers avoid individual BigQuery queries. This is hybrid event-driven orchestration: Pub/Sub drives persistence, while the Triggerer observes durable markers. Do not have independent triggers compete for messages on one subscription or directly mutate Airflow task states.

## 9. Durable resource protection without Firestore

Airflow pools track task state, not physical source connections. A cleared, timed-out or failed Airflow task can release pool slots while CDM is still running. Use a small GCS reservation object per source resource as a durable admission guard.

```json
{
  "resource_id": "msp_prod_ingestion",
  "capacity": 8,
  "reservations": {
    "attempt_001": {"pool_slots": 4, "status": "SUBMITTED"},
    "attempt_002": {"pool_slots": 3, "status": "SUBMITTED"}
  }
}
```

```mermaid
flowchart TD
 A[Airflow admits task] --> B[Read reservation object and generation]
 B --> C{Capacity available?}
 C -->|No| D[Defer and reconcile]
 C -->|Yes| E[Conditional generation-match update]
 E -->|Conflict| B
 E -->|Success| F[Submit CDM]
 F --> G[Retain reservation until confirmed termination]
```

Use compare-and-swap updates with generation preconditions, including initialization with generation-match zero. Reserve and release idempotently by attempt ID. Never perform the external submission inside a retried state-update operation. All submitters must participate in the guard. Fail closed if GCS is unavailable. Do not release reservations based solely on elapsed time.

Reconciliation must release confirmed orphan reservations independently of Airflow task resumption, otherwise tasks waiting for durable capacity can stall. Prevent blind resubmission after ambiguous responses; if CDM cannot correlate or deduplicate submissions, quarantine and require operator resolution. GCS is a low-frequency coordination mechanism, not a general transactional database. Benchmark contention and retain a single authoritative capacity configuration.

## 10. SCD2 and downstream processing

SCD2 uses a separate BigQuery pool and starts after the corresponding CDM task succeeds. The source connection reservation is released independently of SCD2.

- Read landing data associated with the exact successful attempt.
- Validate schema, keys and applicable data quality rules.
- Perform idempotent SCD2 into `sanitized.t_<table>`.
- Maintain `HLADS_REC_STAT_CD`, `HLADS_REC_EFF_TMSTP`, `HLADS_REC_END_TMSTP`, `HLADS_LD_TMSTP`, and `HLADS_BUS_DT` as applicable.
- Commit transformation and watermark safely; retry SCD2 without reingesting.
- Publish readiness only after committed data is available.

If CDM overwrites landing tables, use execution-isolated landing data where possible. Otherwise enforce durable table-level ownership through SCD2 completion across scheduled runs, manual runs and backfills. Source capacity and landing ownership are separate resources.

```mermaid
flowchart LR
 A[Sanitized readiness A] --> D[Dependency evaluator]
 B[Sanitized readiness B] --> D
 C[Sanitized readiness C] --> D
 D -->|All required inputs ready| E[Conformed DAG]
 E --> F[Curated DAG]
```

Evaluate dependencies by business date and execution/version, not upstream DAG success. Use deterministic downstream run IDs and durable dispatch/reconciliation to recover missed triggers. Do not wait for unrelated SOR tables.

## 11. Execution identity and audit

| Identifier | Purpose |
|---|---|
| `cycle_id` | SOR execution cycle |
| `pipeline_id` | Stable table identity |
| `execution_id` | Logical execution, stable across retries |
| `attempt_id` | Unique stage attempt |
| `cdm_execution_id` | External job correlation |
| `dag_run_id` | Airflow run correlation |
| `config_version` | Immutable configuration reference |

Normal lifecycle: REGISTERED → QUEUED → SUBMITTED → INGESTION_SUCCEEDED → SCD2_RUNNING → SCD2_SUCCEEDED → READY. Exceptional states include INGESTION_FAILED, SCD2_FAILED, UNKNOWN and CANCELLED_CONFIRMED. Timeout is not evidence of termination.

| BigQuery control table/view | Purpose |
|---|---|
| `orchestration_cycle` | Cycle-level history |
| `pipeline_execution_event` | Append-only lifecycle events |
| `pipeline_execution` | Derived current execution status |
| `pipeline_watermark` | Committed extraction state |
| `table_readiness` | Availability by business date/version |
| `pipeline_dependency` | Required upstream dependencies |

Partition and cluster audit data by appropriate execution dates, SOR and pipeline. Deduplicate logical events and derive status with attempt-aware ordering. Preserve the existing CDM audit as ingestion evidence. BigQuery is not the distributed locking mechanism.

## 12. Reconciliation and failure handling

Run one centralized reconciliation DAG initially every five minutes, using bounded bulk queries against CDM audit for outstanding attempts. Restore missing markers, reconcile orphan reservations, repair missing readiness/dispatch events and alert on stale executions. Use partition filters and maximum bytes billed where applicable.

| Scenario | Response |
|---|---|
| Definitive submission rejection | Release reservation; retry under policy |
| Submission response lost | Retain reservation; reconcile before resubmitting |
| Confirmed terminal CDM failure | Release resource; retry ingestion if eligible |
| Missing Pub/Sub event | Recover marker from audit |
| Duplicate or late event | Deduplicate and validate attempt |
| Hung or unknown CDM job | Alert; retain reservation until termination evidence |
| Airflow task cleared/failed | Recover existing attempt before new submission |
| Cloud Function failure | Retry delivery; reconciliation fallback |
| GCS unavailable | Fail closed |
| SCD2 failure | Retry SCD2 using same landing data |
| Readiness publication failure | Replay publication without rerunning transformation |

Separate ingestion and transformation retry policies. An SLA breach should alert, not automatically imply termination. Manual recovery must be audited and require authoritative evidence before releasing uncertain capacity.

## 13. Repository and GCS organization

```text
hlads-composer/
  dags/
    sanitized_factory.py
    conformed_factory.py
    curated_factory.py
    reconciliation.py
    recovery.py
  framework/
    operators/  # cdm_ingestion, scd2, readiness
    triggers/   # cdm_completion
    services/   # cdm_client, config_loader, resource_manager,
                # execution_manager, audit_client, watermark_manager
    models/
    validation/
  cloud_functions/cdm_completion_handler/
  deployment/
    sor_registry.json
    pool_registry.json
  tests/
    unit/
    integration/
    performance/
```

```text
gs://hlads-framework-config/
  orchestration/<sor>.json
  resources/source_pools.json
  pipelines/<sor>/<table>.json
  sql/{sanitized,conformed,curated}/
  schemas/

gs://hlads-framework-runtime/
  cycles/
  executions/
  completions/
  reservations/
  quarantine/
```

Distribute shared code as a versioned Python package accessible to workers and Triggerers. Validate Composer package deployment behavior. Separate configuration and runtime IAM and retention policies; do not expire unresolved reservations or required recovery artifacts.

## 14. Observability, efficiency and security

Airflow UI provides SOR run status, mapped table tasks, pool usage, retries and logs. Use mapped task display names where supported. BigQuery views provide cross-SOR table-level history and readiness independent of DAG names.

Monitor queued/deferred tasks, allocated slots, durable reservations, CDM and SCD2 durations, rows processed, failure rates, unknown attempts, missing/duplicate events, readiness SLAs, worker/Triggerer utilization and BigQuery bytes processed.

Illustrative scale: 5,000 daily executions averaging 30 minutes with one-minute individual polling would produce approximately 150,000 completion queries and 2,500 blocking worker-hours if conventional blocking sensors were used. A five-minute centralized reconciliation schedule produces 288 cycles/day (assuming one bulk query per cycle, about 99.8% fewer completion queries). GCS requests, audit writes, retries and transformations are excluded. These are modeled estimates, not measured savings.

DAG definitions scale with SOR count rather than table count; task instances still scale with actual executions. Pools limit concurrency, not BigQuery bytes scanned. Apply query scan limits, partition filtering and workload execution-project isolation where approved.

Use least-privilege service identities: Composer submits CDM and manages reservations; Triggerer reads markers; Cloud Function consumes events and writes markers/audit; reconciliation reads CDM audit and repairs state. Restrict direct runtime edits and audit recovery actions.

## 15. Implementation roadmap

1. Establish JSON schemas, execution identities, package and DAG factory.
2. Deploy weighted source pools and durable admission guard.
3. Implement custom CDM operator/trigger, completion function and marker contract.
4. Integrate mapped SCD2 paths, landing protection and readiness publication.
5. Implement centralized reconciliation, recovery and operational views.
6. Pilot a representative SOR, test peak workloads and failure scenarios, then migrate incrementally and retire legacy DAGs.

### Acceptance criteria

- [ ] New tables onboard through metadata without table-specific DAG code.
- [ ] All source ingestion uses approved weighted pools.
- [ ] Source capacity is respected across overlapping executions and failure scenarios.
- [ ] Deferred tasks release workers while retaining pool allocations.
- [ ] CDM terminal evidence determines ingestion success.
- [ ] SCD2 starts independently after each successful ingestion.
- [ ] Duplicate and missing events are handled safely.
- [ ] Unknown external jobs retain durable reservations.
- [ ] SCD2 retries do not repeat ingestion unnecessarily.
- [ ] Table-level historical execution remains accessible.
- [ ] Scheduler, Triggerer, GCS contention and worker performance pass load testing.
- [ ] No Firestore or unapproved GCP services required.

## 16. Outstanding production validation gates

| Validation | Importance |
|---|---|
| CDM accepts or returns a unique correlation identifier | Critical |
| Pub/Sub and audit identify exact attempts | Critical |
| Terminal CDM status proves source connections released | Critical |
| CDM submission idempotency or authoritative reconciliation | Critical |
| Actual maximum Spark/JDBC connections per ingestion | Critical |
| Landing append/overwrite behavior and execution isolation | Critical |
| Success event guarantees committed readable landing data | Critical |
| Source principal and resource scope confirmed | Critical |
| Composer supports deferred pool accounting and mapped task groups | High |
| Custom triggers can be deployed to Triggerers | High |
| GCS generation preconditions and IAM supported | High |

Without reliable CDM correlation and termination evidence, safe automated recovery cannot be guaranteed. Retain uncertain reservations and fail closed rather than exceed source limits. The database hard limit is not a substitute for proactive resource protection.

## 17. Architecture decisions

| Decision | Selected approach |
|---|---|
| DAG organization | SOR-level reusable DAG factory |
| Table execution | Dynamically mapped task groups |
| Resource scheduling | Weighted Airflow pools, including deferred tasks |
| External lifecycle | Custom deferrable CDM operator |
| Completion | Pub/Sub → Cloud Function → GCS marker → Triggerer |
| Durable resource ownership | GCS generation-conditional reservations |
| SCD2 | Independent downstream task within same SOR DAG |
| Historical audit | BigQuery |
| Missing events | Centralized reconciliation |
| Downstream dependencies | Table readiness by business date/version |

GCS completion markers and durable reservations are proposed design choices, not existing confirmed capabilities of the HLADS implementation. All numerical capacities and polling intervals are initial examples requiring validation. Mermaid diagrams represent logical architecture, not deployed infrastructure.
