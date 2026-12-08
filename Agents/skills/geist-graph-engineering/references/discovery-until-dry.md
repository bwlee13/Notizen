# Discovery-Until-Dry

Use bounded exploration when the number of findings is unknown.

```text
parallel finders -> dedupe all seen -> verify fresh -> accumulate -> repeat
```

## Finder Design

Assign distinct strategies, scopes, sources, or hypotheses. Require each finder
to return a candidate, evidence, confidence, and stable dedupe key. Preserve
low-confidence candidates instead of dropping them silently.

## State

Maintain:

- `seen_all`: every candidate, including rejected and duplicate items;
- `confirmed`: verified findings;
- `rejected`: findings with rejection reasons;
- `needs_human`: unresolved candidates; and
- `dry_rounds`: consecutive rounds with no fresh unique candidates.

Add every candidate to `seen_all` before the next round. Do not dedupe only
against accepted findings.

## Edge Operations And Verification

Implement stable-key dedupe and set operations in deterministic code. Send only
fresh candidates to verification. Check source evidence, reproduce when
possible, and record accepted, rejected, or needs-human outcomes.

Use parallel finders within each round when their scopes are independent.
Bound concurrency and prevent finders from repeatedly searching identical
scope.

## Bounds And Escalation

Set required consecutive dry rounds, maximum rounds, time, tokens, cost, and
candidate count. Escalate when a risk threshold, ambiguous evidence, or unsafe
action requires human judgment.

## Termination

Stop after the required dry rounds, a hard budget, or escalation. Return
confirmed findings, rejected findings, full seen-state or its durable
reference, coverage limits, unresolved candidates, and the round trace.
