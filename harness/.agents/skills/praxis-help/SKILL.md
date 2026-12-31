---
name: praxis-help
description: Only on explicit request. Recommend one next step or bundled skill without starting it.
disable-model-invocation: true
---

Proceed only if the user asked to run `praxis-help`. Otherwise return to the original task.

Read the bundled [catalog](../../CATALOG.md) and check the most relevant skill's instructions. Recommend one next step, its expected result and a prompt the user can send. If a direct answer or a small edit suffices, recommend that. Leave execution to the user.

For context transfer, consult [phase boundaries](references/phase-boundaries.md).
