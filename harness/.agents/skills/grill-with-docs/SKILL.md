---
name: grill-with-docs
description: Only on explicit request. Interview the user and record agreed terminology and architecture decisions.
disable-model-invocation: true
---

Proceed only if the user asked to run `grill-with-docs`. Otherwise return to the original task.

Use [grilling](../grilling/SKILL.md) and [domain modeling](../domain-modeling/SKILL.md). Check the existing glossary and ADRs. Capture only confirmed decisions within the user's documentation scope. Keep proposals inline if edits are excluded.
