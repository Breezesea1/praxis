---
name: implement
description: Deliver a defined change from a conversation, local spec or ticket and verify the result.
disable-model-invocation: true
---

Resolve the requested scope and acceptance examples from the supplied source. Fetch a referenced ticket and its parent only when needed. Use the working tree as found, record the baseline and preserve unrelated work. If there is no tracker, use the conversation or local brief.

Trace the caller and identify the smallest slice that tests the main uncertainty. Use [tdd](../tdd/SKILL.md) for behavior with a useful test seam. Integrate each slice before depending on it. Run relevant checks, project gates and [verification](../verification/SKILL.md) for material acceptance gaps.

Use [code-review](../code-review/SKILL.md) on the actual change including uncommitted work. Correct supported in-scope defects, rerun affected checks and report outcomes. Leave commits, branch changes and publication to explicit authorization.
