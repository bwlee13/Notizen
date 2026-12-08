# Verifier Panel

Use a verifier panel when a false positive, false negative, or unsupported
conclusion is expensive.

```text
independent lenses -> evidence check -> judge -> synthesis
```

## Establish Independence

Assign distinct lenses, evidence paths, prompts, model capabilities, or
verification methods. Do not count repeated identical prompts as independent
evidence.

Require every lens to return verdict, confidence, evidence, counterevidence,
uncertainty, and abstention when evidence is insufficient.

## Evidence Check

Run deterministic tests, schemas, static analysis, reproduction, or source
checks before judgment when possible. Reject unsupported claims before voting.
Do not treat schema validity as proof that a claim is true.

## Judge Contract

Define a rubric and one explicit decision rule:

- unanimity;
- majority;
- quorum;
- weighted threshold; or
- risk-specific rule.

Preserve disagreement, abstentions, minority concerns, and evidence gaps.
Escalate when the panel lacks independent evidence. Prevent synthesis from
erasing unresolved risk.

## Placement And Composition

Place the panel at a boundary where a bad output creates substantial downstream
cost. Verify high-impact findings after fan-out, a migration artifact before
execution, or a dynamic plan before dispatch. Do not panel every low-risk node.

## Termination And Trace

Stop when the decision threshold is met with evidence, the panel abstains and
escalates, or it returns a bounded follow-up plan. Trace lens identity,
evidence, verdicts, judge scoring, disagreements, and final disposition.
