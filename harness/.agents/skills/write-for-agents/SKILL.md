---
name: write-for-agents
description: Write or edit agent instructions, skills and their supporting references. Use for AGENTS.md, CLAUDE.md and SKILL.md changes.
---

Start with a real task and the decision the agent needs to make. Read the current instructions and follow their links before adding a rule.

1. Keep shared defaults short. Put each task-specific decision in one method. Link to longer examples or branches with the exact condition for reading them. Resolve paths from the containing file.
2. Use an imperative with an observable stopping condition. Keep a reason only when it changes how the agent handles a trade-off. Limit prohibitions to real constraints and state the permitted path.
3. Prefer an executable check for a mechanical rule. Point to authoritative code, config or help instead of copying it. Retain permissions, operational constraints and non-obvious judgments.
4. For skills, check [invocation and packaging](references/skill-mechanics.md). Verify links from a clean copy and compare a realistic triggering task with a similar task that should bypass the method. Inspect actions and outcomes, including unexpected writes. Report what was actually exercised.
