# Coordination

Give each child one bounded question or outcome, workspace and baseline, relevant paths, allowed writes, constraints and expected evidence. Include the exact skill path or necessary method if the child cannot discover it. Assume a shared filesystem.

- `explorer` investigates a call path, tests a competing explanation or develops an independent design. Give it facts without the preferred answer.
- `worker` owns one testable outcome or an isolated execution check. A verification-only assignment can permit temporary fixtures while excluding production edits.
- `reviewer` inspects a stable snapshot read-only. Give it the contract, comparison point, changed scope and available diff including new files. Split requirements and correctness only if the risk justifies separate passes.

Keep one writer per file and shared resource, including lockfiles, generated output, databases and ports. Agree interfaces before parallel edits. Isolate competing implementations only when their comparison is worth the cost and the environment permits it. Serialize conflicts.

Advance other work while children run. Check progress before retrying and confirm a writer stopped before takeover. Validate child evidence against the integrated state. Resolve disagreements with a check that distinguishes the competing predictions. Disclose any required independent review that could not run.
