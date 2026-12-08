# Conditional Router

Use a router when exactly one specialized path should handle each input.

```text
classify -> selected branch -> response
```

## Router Contract

Require:

- one label from a closed allowed set;
- confidence;
- evidence from the input;
- an explicit `escalate` or conservative fallback outcome.

Use LLM judgment only when classification requires interpretation. Validate the
result, then map the label to a branch in deterministic code. Do not let a
branch override routing after dispatch.

## Branch Design

Give each branch only the context, tools, permissions, and policy needed for
its category. Require all branches to satisfy a compatible graph-output
contract, even when their internal topology differs.

Use a branch-local chain, fan-out, loop, verifier, or recovery subgraph when
justified. Keep unselected branches skipped and record the reason.

## Ambiguity And Safety

- Escalate when confidence is below threshold.
- Escalate or use a conservative default when no label fits.
- Define whether multiple labels are invalid or require a different multi-label
  topology.
- Never route high-impact mutations from an unvalidated free-form label.

## Verification

Test representative, boundary, ambiguous, and adversarial inputs for every
label. Audit misroutes and low-confidence cases. Track label, confidence,
branch, fallback reason, and branch distribution in the trace.

## Termination

Stop when the selected branch satisfies the shared output contract or routing
escalates. Do not wait on unselected branches.
