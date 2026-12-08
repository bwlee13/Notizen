# Fan-Out/Fan-In

Use fan-out when work items can be processed without consuming sibling output.

```text
scope -> workers[*] -> reduce -> synthesis
```

## Scope And Workers

Make the scope node produce a bounded worklist with stable IDs. Give each worker
one item plus minimum shared context. Require structured item-level results,
evidence references, status, confidence, and error information.

Set worker-count, concurrency, rate-limit, timeout, and side-effect policies.
Isolate parallel writes with worktrees, sandboxes, locks, partitions, or a
serial write gate.

## Barrier Or Streaming

Use a full barrier only when downstream work requires the complete set for
global deduplication, ranking, contradiction analysis, or synthesis. Stream
items forward when each result can proceed independently.

Treat a barrier followed only by flattening, mapping, or filtering as suspect.
Move those mechanical operations into the edge or incremental reducer.

## Reduce

Implement flatten, filter, dedupe, sort, group, count, and stable-key merge in
deterministic code. Preserve source evidence and uncertainty. Do not pass raw
worker transcripts to synthesis.

Define the join as `all_of`, partial threshold, quorum, streaming, or another
explicit mode. State missing-worker tolerance, timeout, and cancellation.

## Verification And Recovery

Validate every worker schema. Sample or verify outputs against cited sources.
Retry transient worker failures locally without discarding successful siblings.
Require synthesis to disclose missing or failed work items.

## Termination

Stop when the declared join policy is satisfied, reduce completes, and the
final evidence gate passes; otherwise block, degrade with declared omissions,
or escalate according to policy.
