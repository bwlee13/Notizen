# Dependency Chain

Use a chain for fixed transformations with real serial dependencies.

```text
A -> B -> C
```

## Admission Test

- Require every downstream node to consume a predecessor output or depend on a
  genuine control condition.
- Prefer one bounded transformation per node.
- Remove sequencing that exists only because the workflow was narrated with
  "then."
- Collapse nodes when their separation creates no independently useful
  contract, gate, recovery boundary, or model/tool choice.

## Contracts

For each node, define the transformation, structured input, structured output,
tools, side-effect class, verifier, and budget. For each edge, name the exact
payload and validate it before traversal.

Place an intermediate gate only when a bad output would invalidate or
materially increase the cost of downstream work. Verify that each downstream
artifact reflects the predecessor payload rather than merely coexisting with
it.

## Scheduling And Failure

Use `all_of` for a node with multiple required serial inputs. Mark downstream
nodes blocked or skipped when a required predecessor fails terminally. Recover
at the failed node before replanning the chain.

## Composition

Use a chain:

- inside a router branch;
- before a fan-out to establish scope;
- after a reduce to verify and synthesize; or
- around one bounded evaluator-optimizer node.

Do not serialize independent work. Replace a chain segment with fan-out or
streaming when multiple nodes can become ready from the same validated input.

## Termination And Evidence

Stop when the final output contract passes, a gate blocks, or a budget expires.
Trace each transformed payload, validator result, retry, and final disposition.
