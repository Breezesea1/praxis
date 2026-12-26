# Coordination

Start each child in a fresh context with one question or testable outcome. Give it the workspace, baseline, allowed writes, constraints and evidence to return. Point to the relevant spec, code, tests and skill. Include excerpts for sources the child cannot access. Assume a shared filesystem.

- `explorer` investigates a call path, tests a competing explanation or develops an independent design. Give it facts without the preferred answer.
- `worker` owns one testable outcome or an isolated execution check. A verification-only assignment can permit temporary fixtures while excluding production edits.
- `reviewer` inspects a stable snapshot read-only. Give it the contract, comparison point and diff including new files. When independent judgments matter, give separate reviewers the spec and standards checks against the same snapshot.

## Choose a model and reasoning effort

Where the client allows a choice, keep only supported combinations that respect user settings. Pick the lightest combination likely to deliver the required evidence in one pass. Judge each assignment by the decision it requires.

- Locating callers or checking a mechanical edit usually needs a fast model and little reasoning.
- Following an established pattern usually needs a general-purpose model and moderate effort.
- Weighing competing explanations calls for more reasoning. Prefer a stronger model when the decision spans unfamiliar systems or a mistake would be costly, even for a small diff.

## Integrate the work

Keep one writer per file and shared resource, including lockfiles, generated output, databases and ports. Agree interfaces before parallel edits. Isolate competing implementations only when their comparison is worth the cost and the environment permits it. Serialize conflicts.

Advance other work while children run. Check progress before retrying and confirm a writer stopped before takeover. Validate child evidence against the integrated state. Resolve disagreements with a check that distinguishes the competing predictions. Disclose any required independent review that could not run.

If evidence is missing, identify the gap. Supply missing inputs or resolve access first. Escalate effort or model only for a specific unresolved inference. Pass along the evidence and ruled-out explanations. Stop retrying when another pass has no new check to make.
