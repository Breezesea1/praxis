---
name: ask-matt
description: Only on explicit request. Recommend one next step or bundled skill without starting it.
disable-model-invocation: true
---

Proceed only if the user asked to run `ask-matt`. Otherwise return to the original task.

Start with what is still unclear. Recommend a single next step and the result it should produce. If a direct answer or simple edit suffices, say so. Confirm the method against the relevant local SKILL.md before promising behavior. This is guidance only. Never launch a user-only workflow on the user's behalf.

- Clarify a decision with `grill-me` or record terminology and decisions with `grill-with-docs`. Use `to-questionnaire` when someone else holds key information. For larger sets of dependent decisions use `wayfinder`.
- Convert agreement into a brief with `to-spec`. Split a large brief with `to-tickets`. Choose `implement` for one outcome or `implement-spec` to coordinate the whole change.
- For a fault start with `diagnosing-bugs`. For measured speed or resource concerns use `performance-engineering`. For a behavior check use `verification`. For change review use `code-review`.
- Use `improve-codebase-architecture` for a survey, `triage` for incoming requests, `retro` to improve the working environment, `setup-matt-pocock-skills` to configure repository conventions and `handoff` to transfer ongoing work.
- Use `teach` for a learning session or `wait-what` to clarify a confusing explanation. The legacy `writing-great-skills` entry points to `writing-for-agents`.

For context transfer, consult [phase boundaries](PHASE-BOUNDARIES.md). For the complete list and activation modes, read the bundled `.agents/CATALOG.md`.
