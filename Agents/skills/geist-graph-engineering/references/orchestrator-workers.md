# Orchestrator-Workers

Use dynamic decomposition when the necessary subtasks are unknowable before
inspection.

```text
inspect/plan -> realized worker graph -> synthesis
```

## Produce Three Artifacts

1. Define a reusable orchestration template.
2. Record the realized run graph for this input.
3. Define the execution trace schema.

Do not let the reusable template substitute for the actual nodes and edges
chosen at runtime.

## Orchestrator Contract

Require the orchestrator to:

- inspect before decomposing;
- classify subtasks by dependency, side effect, and risk;
- propose the smallest adequate realized graph;
- cap workers and concurrency;
- record why every worker exists;
- define every worker's input and output contract; and
- route minimum sufficient context.

## Validate Before Dispatch

Reject missing dependencies, fake dependencies, unsafe parallel writes,
unbounded worker creation, unnecessary barriers, cycles without convergence,
and missing output contracts.

Dispatch ready independent workers concurrently. Isolate write-heavy workers
with worktrees, sandboxes, locks, partitions, or serial gates. Use
deterministic routing and merge logic.

## Replanning

Recover locally before changing structure. Create a new immutable plan version
when discovery reveals a missing dependency, different scope, or invalid
topology. Record the reason and preserve the previous plan and trace. Never
silently rewrite the running graph.

## Termination And Verification

Verify high-impact outputs independently. Stop when synthesis passes the graph
output contract, a gate blocks, or a new plan version or human decision is
required.
