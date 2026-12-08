# Evaluator-Optimizer

Use a bounded local loop when explicit feedback can measurably improve an
artifact.

```text
generate -> evaluate -> revise -> evaluate -> exit
```

## Admission Test

Require:

- an artifact that can change;
- actionable evaluation feedback;
- a rubric, tests, schema, or measurable acceptance rule; and
- a meaningful comparison between attempts.

Do not loop when the same prompt, evidence, and conditions will produce no new
signal.

## Node Contracts

- **Generate:** return the artifact and assumptions.
- **Evaluate:** score against explicit criteria and cite evidence.
- **Revise:** address identified failures without silently expanding scope.
- **Exit gate:** accept, return best-so-far with caveats, or escalate.

Use deterministic tests and schema checks before subjective judgment. Route only
the artifact, evaluation, and relevant context into revision.

## Bounds And State

Set maximum iterations, time, tokens, cost, and tool calls. Define an
improvement measure, acceptance threshold, stagnation delta, and number of
stagnant rounds.

Store every attempt and preserve `best_so_far`. Do not lose a stronger prior
artifact when a later revision regresses.

## Composition

Keep the loop inside one node or bounded subgraph. Exit into independent review,
synthesis, or a release gate. Attach recovery separately for tool failures and
unsafe side effects.

## Termination

Stop when tests pass, the rubric threshold is met, progress stagnates, or a
budget expires. Return the best-so-far artifact, evaluation evidence, iteration
trace, and remaining defects.
