---
name: implement
description: Only on explicit request. Deliver and verify a defined change from a conversation, spec or ticket.
disable-model-invocation: true
---

Proceed only if the user asked to run `implement`. Otherwise return to the original task.

Follow the [tracker lookup rules](../issue-tracker.md) for referenced work. Read the requested ticket, its direct blockers and any parent needed to establish scope and acceptance. Keep the slice blocked while a required lookup is incomplete or a dependency is unresolved. For a self-contained request without ticket references, work from the conversation or brief.

Use the working tree as found, record the baseline and preserve unrelated work.

Trace the caller and identify the smallest slice that tests the main uncertainty. Use [tdd](../tdd/SKILL.md) for behavior with a useful test seam. Integrate each slice before depending on it. Run relevant checks, project gates and [verification](../verification/SKILL.md) for material acceptance gaps.

Use [code-review](../code-review/SKILL.md) on the actual change including uncommitted work. Correct supported in-scope defects, rerun affected checks and report outcomes. Leave commits, branch changes and publication to explicit authorization.
