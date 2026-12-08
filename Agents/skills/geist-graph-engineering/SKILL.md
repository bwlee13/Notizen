---
name: geist-graph-engineering
description: Design, simplify, review, and document inspectable agent execution, control-flow, and dataflow graphs, including dependency chains, conditional routers, fan-out/fan-in, verifier panels, orchestrator-workers, bounded optimization or discovery loops, recovery, and hybrid workflows. Use when a user needs explicit nodes, edges, state, contracts, ready-set scheduling, joins, gates, verification, budgets, recovery, termination, or execution traces. Do not use for knowledge graphs, GraphRAG, internal reasoning graphs, generic diagrams, or ordinary project plans unless agent execution architecture is part of the request.
---

# Geist Graph Engineering

Design the smallest inspectable execution graph that can satisfy the task. Treat
the graph as a runtime contract, not merely a diagram. Keep scheduling, context,
validation, recovery, and evidence explicit.

## Workflow

1. Capture the problem, desired outcome, constraints/context, and evidence of
   success.
2. Decide whether a graph is warranted.
3. Classify the task and select one dominant scheduling topology.
4. Attach only the modifiers required for verification, iteration, discovery,
   or recovery.
5. Define node, edge, state, scheduling, verification, and termination
   contracts.
6. Validate and minimize the plan.
7. Return the graph plan without executing it unless execution is explicitly
   requested and authorized.

## Capture The Inputs

Restate:

- **Problem:** the condition or work to address.
- **Desired outcome:** the artifact, decision, or system state to produce.
- **Constraints/context:** available inputs, permissions, risk, runtime,
  frameworks, and resource limits.
- **Evidence of success:** tests, schemas, source evidence, review decisions,
  metrics, or other acceptance proof.

Infer low-risk details and record the assumptions. Ask only when a missing
answer materially changes safe architecture, especially production side
effects, retry idempotency, high-impact acceptance evidence, hard budgets, or
human approval requirements.

## Decide Whether A Graph Is Warranted

Start from one bounded node. Add structure only to satisfy at least one of:

- a real serial transformation;
- mutually exclusive specialized handling;
- independent work that benefits from concurrency or isolation;
- an expensive error that requires independent verification;
- decomposition that can happen only after inspection;
- measurable feedback that can improve an artifact;
- unknown discovery cardinality; or
- failure containment or side-effect safety.

Return a single-node plan or a simple chain when that is adequate. Do not add
agents, branches, barriers, gates, or loops for visual symmetry.

## Classify And Select

Classify the task along these axes:

- fixed or exploratory decomposition;
- known-size or unknown-size work;
- serial, independent, or mutually exclusive dependencies;
- read-only or side-effecting execution;
- low-consequence or high-consequence errors;
- static acceptance or measurable iterative feedback; and
- known dependencies or dependencies discoverable only at runtime.

Choose the dominant scheduling topology:

1. Use orchestrator-workers when decomposition requires inspection.
2. Use a conditional router when exactly one specialized handler should run.
3. Use fan-out/fan-in or streaming when work units are independent.
4. Use a dependency chain when every stage consumes its predecessor.
5. Otherwise keep the single-node baseline.

Read only the references selected by this decision:

| Pattern                                                    | Read when                                         |
| ---------------------------------------------------------- | ------------------------------------------------- |
| [Dependency chain](references/dependency-chain.md)         | Each stage consumes the previous output.          |
| [Conditional router](references/conditional-router.md)     | Exactly one specialized path handles an input.    |
| [Fan-out/fan-in](references/fan-out-fan-in.md)             | Independent work units can run concurrently.      |
| [Verifier panel](references/verifier-panel.md)             | An incorrect conclusion or artifact is expensive. |
| [Orchestrator-workers](references/orchestrator-workers.md) | Inspection must precede decomposition.            |
| [Evaluator-optimizer](references/evaluator-optimizer.md)   | Measurable feedback can improve an artifact.      |
| [Discovery-until-dry](references/discovery-until-dry.md)   | The number of findings is unknown.                |
| [Recovery/escalation](references/recovery-escalation.md)   | Failures or side effects need explicit handling.  |

## Compose Hybrid Graphs

Name one dominant topology and treat other patterns as bounded subgraphs or
modifiers. Prefer recognizable compositions:

- `Router -> selected branch-specific chain`
- `Orchestrator -> realized fan-out -> deterministic reduce -> synthesis`
- `Discovery round -> parallel finders -> dedupe -> verify -> accumulate`
- `Generate -> bounded evaluate/revise loop -> exit gate`
- `Fan-out -> evidence check -> verifier panel -> synthesis`
- `Plan -> implementation/test-fix loop -> independent review -> release gate`

Attach recovery to the smallest causally affected node or subgraph. Keep loops
local. Make each subgraph declare its entry, exit, state, verifier, and stop
condition.

## Draw Real Dependencies

For every edge, declare:

- source and destination;
- data, control, recovery, or escalation type;
- exact payload or control condition;
- why the destination requires it;
- traversal condition;
- deterministic transformation; and
- failure and cancellation behavior.

Remove an edge when the destination neither consumes the source output nor
requires a genuine control condition. The word "then" does not establish a
dependency.

Select explicit join semantics:

- `all_of`
- `any_of`
- `quorum`
- `threshold`
- `conditional`
- `streaming`
- `first_safe_success`

For `any_of`, speculative, or first-success execution, define cancellation,
idempotency, and compensation. Never race unsafe side effects.

## Separate Deterministic Work From Judgment

Use deterministic code for:

- routing from validated labels;
- schema validation and parsing;
- filtering, flattening, sorting, grouping, and deduplication;
- reduce and merge logic;
- retry counters, rate limiting, and cancellation;
- policy enforcement, locks, and idempotency;
- checkpoints and trace persistence.

Reserve LLM work for interpretation, decomposition, prioritization,
adjudication, synthesis, and other decisions that require judgment. Do not ask
an LLM to perform mechanical edge operations.

## Minimize And Validate

For every node, edge, barrier, gate, verifier, and loop, ask:

> Would removing this element violate a real dependency, acceptance criterion,
> evidence requirement, safety policy, or failure-containment property?

Remove the element when the answer is no. Compare the result with the simplest
plausible baseline and state the value and cost of every retained addition.

Validate the plan before dispatch:

- no missing or fake dependencies;
- no cycles without convergence;
- no unsafe parallel writes or speculative side effects;
- no unnecessary barriers;
- no missing node input/output contracts;
- no mechanical merge or routing delegated to an LLM;
- no unbounded worker counts, retries, or loops;
- no high-impact output without independent evidence;
- no unsupported claim promoted through a gate;
- no silent mutation of the active plan version; and
- no whole-history broadcast where node-local context is sufficient.

## Return The Graph Plan

Use the following contract. Adapt presentation to the user's preferred format
without dropping required semantics.

### 1. Decision

- `graph_id` and `plan_version`
- problem, desired outcome, and success evidence
- dominant topology and attached modifiers
- why a graph is warranted
- assumptions, constraints, and scope exclusions
- simple baseline and incremental complexity

### 2. Nodes

For every node, provide:

- `node_id` and one bounded job;
- inputs and input contract;
- outputs and output schema;
- allowed tools and permissions;
- model or capability tier when relevant;
- side-effect class;
- dependencies and join mode;
- timeout, retry, and local-loop budgets; and
- verifier.

### 3. Edges And Contracts

List every edge using the fields in **Draw Real Dependencies**. Define the
graph-level input and output contracts. Preserve bulky artifacts by reference
instead of copying them through every node.

### 4. State

Define plan version, graph status, attempts, timestamps, checkpoints, output
references, evidence references, and relevant local state such as
`best_so_far`, `seen_all`, `confirmed`, `rejected`, or `dry_rounds`.

Use explicit node states such as `pending`, `ready`, `running`, `succeeded`,
`failed_retryable`, `failed_terminal`, `skipped`, `blocked`, and `cancelled`.

### 5. Ready Set And Scheduling

Define a node as ready only when it is pending, required inputs validate, its
join is satisfied, gates and policies permit dispatch, budgets remain, and
required locks or capacity are available.

State concurrency, priority, rate limits, isolation, fairness when relevant,
and cancellation behavior.

### 6. Joins And Gates

For every join, define mode, required predecessors, failed or missing
predecessor policy, partial-result tolerance, timeout, and downstream payload.

For every gate, define the checked artifact or claim, deterministic checks,
required evidence, and pass, revise, block, or escalate outcomes.

### 7. Loops And Convergence

For every loop, define entry, local state, maximum iterations/time/tokens/cost,
improvement measure, convergence, stagnation, best-so-far preservation, exit,
and escalation.

### 8. Side Effects And Recovery

Classify nodes as `read_only`, `local_write`, `external_write`, `destructive`,
`production_mutation`, or an equivalent high-impact action. Define isolation,
idempotency, compensation, approval, and concurrency policy.

Apply this recovery ladder:

1. deterministic validation;
2. local retry for eligible transient failure;
3. local prompt/config/input/tool patch;
4. new immutable plan version for structural repair; and
5. human escalation.

### 9. Verification And Termination

Specify schemas, tests, static analysis, command results, source evidence,
independent review, judge rubric, abstention, and final graph-output validation
as applicable.

Define successful, best-so-far, blocked, escalated, cancelled, and
budget-exhausted terminal conditions.

### 10. Trace

Record graph and plan version, ready-set snapshots, dispatches, attempts, state
transitions, edge operations, joins, gates, verifier evidence, retries,
patches, replans, successful/failed/skipped/blocked nodes, resource use, and
final disposition. Produce a structured operational artifact, not a transcript
dump.

### 11. Budgets And Unresolved Risks

State time, token, cost, tool-call, iteration, concurrency, and retry budgets
with exhaustion behavior. Preserve unsupported assumptions, missing evidence,
worker gaps, disagreement, verifier blind spots, human decisions, and residual
side-effect risks.

## Finish

Return a decision-complete plan that another engineer or agent can implement
without rediscovering topology choices. If the user requested review, identify
specific invalid or unnecessary graph elements and recommend the smallest safe
revision.
