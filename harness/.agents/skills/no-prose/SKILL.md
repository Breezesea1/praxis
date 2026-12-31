---
name: no-prose
description: Only on explicit request. Audit whether instructions improve behavior before proposing removal.
disable-model-invocation: true
---

Proceed only if the user asked to run `no-prose`. Otherwise return to the original task.

Identify the decision an instruction should change and what else might already guide it, such as a type, tool default or automated check. Preserve rules protecting permissions, safety, privacy and data integrity. Keep their protections active in every trial.

Before testing, fix the target task, a nearby task that should be unaffected, observable success criteria and a removal threshold. Use the project's evaluation protocol where available.

Run each task in fresh isolated copies with and without one candidate instruction. Hold inputs, model, settings and tools constant. Randomize the order and hide the variant labels from the evaluator until scoring is complete. Compare behavior and side effects against the agreed criteria. If a replacement is needed, verify it first and keep it active in both variants.

Check actual file reads and actions for missed triggers or contamination. Count failed and timed-out runs. Repeat close calls on fresh copies. Retain the instruction if results are inconclusive or a required behavior regresses. Apply a deletion only within an authorized edit after the criteria pass. Recheck affected behavior and report the evidence and uncertainty.
