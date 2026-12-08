# Recovery And Escalation

Attach recovery to executable nodes or subgraphs that can fail or create side
effects.

```text
execute -> validate -> retry -> local patch -> new plan version -> human
```

## Classify Failure

Use deterministic validation first. Classify failure as:

- transient;
- contract violation;
- missing dependency;
- unsafe side effect; or
- unknown.

Do not retry until the failure class and side-effect safety are known.

## Classify Side Effects

Use `read_only`, `local_write`, `external_write`, `destructive`,
`production_mutation`, or a more specific high-impact class such as payment,
notification, or credential operation.

Require an idempotency key, safe compensation, or human approval before
retrying non-idempotent side effects. Never use speculative execution for
unsafe competing mutations.

## Recovery Ladder

1. Retry an eligible transient failure inside the current node.
2. Patch local prompt, configuration, input format, or tool parameters.
3. Create and validate a new graph version for structural repair.
4. Escalate to a human when the system cannot decide safely.

Set budgets for every level. Keep recovery local to the smallest causally
affected node or subgraph. Preserve successful sibling work.

## Plan Integrity

Do not silently mutate the active graph. Record a plan diff, reason, prior
version, and retained state before dispatching a new version.

## Escalation Contract

Record the blocked node, current state, evidence, side effects already
committed, attempted recovery, remaining risk, and exact human decision needed.

## Termination And Trace

Stop when validation passes, recovery budgets require a new version, or human
escalation blocks execution. Trace failure class, attempts, validation results,
idempotency or compensation evidence, patches, replans, and final disposition.
