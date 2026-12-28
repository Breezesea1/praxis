---
name: implement-spec
description: Only on explicit request. Implement a whole spec in independently testable dependency order.
disable-model-invocation: true
---

Proceed only if the user asked to run `implement-spec`. Otherwise return to the original task.

Follow the [tracker lookup rules](../issue-tracker.md) before planning. Read the spec and query the configured tracker for its child tickets, including linked issues and direct blockers. Check all pages and relevant states, even for a local spec. Preserve existing ticket IDs, ownership and dependencies.

1. Map required behaviors to tickets and acceptance checks. Only derive slices for uncovered work after a successful lookup or when the project has no tracker and the brief is self-contained. Keep derived slices in the plan. Report failed lookups, cycles and unresolved decisions that block implementation.
2. Fix shared interfaces first. A task becomes ready when its blockers have been verified. Start ready tasks as soon as their dependencies clear. Keep tightly coupled work with one writer.
3. Only the main agent coordinates. When useful and allowed, use fresh `explorer` contexts for evidence and `worker` contexts for independent slices. Supply paths to the spec, relevant decisions, expected behavior, baseline and exclusive write scope. Use [tdd](../tdd/SKILL.md) at each meaningful seam. Without delegation, execute the same graph directly.
4. Use separate branches or worktrees only if authorized and isolation is needed. Protect user changes. The main agent integrates each result against current files, reruns affected checks and updates readiness. Keep a dependent slice blocked if integration fails. Do not reset another writer's work.
5. Exercise the integrated path using [verification](../verification/SKILL.md) and compare the whole change with the spec using [code-review](../code-review/SKILL.md). Report delivered and blocked outcomes with evidence. Commit, merge, publish or close tickets only within explicit authorization.
