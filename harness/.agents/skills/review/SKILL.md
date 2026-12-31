---
name: review
description: Inspect a branch, PR, commit range or working tree against project standards and the original request. Report supported defects and coverage gaps without editing.
---

# Review the requested snapshot

Keep the review read-only. Inspect the actual change including relevant new files. Confirm the requested baseline before characterizing a regression.

- For uncommitted work inspect `git status --short`, `git diff --cached`, `git diff` and relevant untracked contents. Compare the combined result with HEAD where it exists. An empty branch diff says nothing about local edits. If tools are restricted, inspect supplied evidence and request missing diffs from the parent.
- For branch or PR review compare the requested tip with its merge base. For a specific commit inspect its own diff. Separate unrelated local edits. If the target is ambiguous, resolve it from context or ask.
- Prefer the user's acceptance criteria, supplied spec, referenced tickets and relevant public contracts. If the spec is unavailable, report the limit and continue checking supported behavior.

## Identify the standards sources

Check standards applicable to the changed paths, including `CODING_STANDARDS.md` and `CONTRIBUTING.md` where present.

For design feedback or a concrete maintenance problem, consult [design heuristics](references/smells.md) as needed. Project standards take precedence. Skip checks already enforced by tooling.

## Check two independent axes

Cover both axes unless assigned a specific one. Keep evidence for each separate.

- **Spec**. Derive acceptance examples before reading implementation explanations. Follow each through a real caller. Check for placeholders, silently discarded results, compatibility gaps and scope expansion. Separate unverified claims from defects.
- **Standards and correctness**. Trace a reachable input or ordering through changed assumptions, guards and consumers. Check failure handling, ownership of state and concurrency. Try to disprove the defect. Report a smell only when it causes a concrete problem or the user requested design feedback.

Verify findings against the current snapshot. Lead with supported findings ordered by impact and identify the axis, location, trigger, consequence and smallest fix. Combine duplicate causes. State scope and material gaps even when no defects survive. Leave remediation to a separately authorized task.
