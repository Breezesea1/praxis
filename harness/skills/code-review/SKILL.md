---
name: code-review
description: Inspect a branch, PR, commit range or working tree against project standards and the original request. Report supported defects and coverage gaps without editing.
---

# Review the requested snapshot

Keep the review read-only. Inspect the actual change including relevant new files. Confirm the requested baseline before characterizing a regression.

- For uncommitted work inspect `git status --short`, `git diff --cached`, `git diff` and relevant untracked contents. Compare the combined result with HEAD where it exists. An empty branch diff says nothing about local edits. If tools are restricted, inspect supplied evidence and request missing diffs from the parent.
- For branch or PR review compare the requested tip with its merge base. For a specific commit inspect its own diff. Separate unrelated local edits. If the target is ambiguous, resolve it from context or ask.
- Prefer the user's acceptance criteria, supplied spec, referenced tickets and relevant public contracts. If the spec is unavailable, report the limit and continue checking supported behavior.

## Identify the standards sources

Check standards applicable to the changed paths, including `CODING_STANDARDS.md` and `CONTRIBUTING.md` where present.

On top of whatever the repo documents, the Standards axis always carries the **smell baseline** below: a fixed set of Fowler code smells (_Refactoring_, ch.3) that applies even when a repo documents nothing. Two rules bind it:

- **The repo overrides.** A documented repo standard always wins; where it endorses something the baseline would flag, suppress the smell.
- **Always a judgement call.** Each smell is a labelled heuristic ("possible Feature Envy"), never a hard violation. Like any standard here, skip anything tooling already enforces.

Each smell reads *what it is* → *how to fix*; match it against the diff:

- **Mysterious Name**: a function, variable, or type whose name doesn't reveal what it does or holds. → rename it; if no honest name comes, the design's murky.
- **Duplicated Code**: the same logic shape appears in more than one hunk or file in the change. → extract the shared shape, call it from both.
- **Feature Envy**: a method that reaches into another object's data more than its own. → move the method onto the data it envies.
- **Data Clumps**: the same few fields or params keep travelling together (a type wanting to be born). → bundle them into one type, pass that.
- **Primitive Obsession**: a primitive or string standing in for a domain concept that deserves its own type. → give the concept its own small type.
- **Repeated Switches**: the same `switch`/`if`-cascade on the same type recurs across the change. → replace with polymorphism, or one map both sites share.
- **Shotgun Surgery**: one logical change forces scattered edits across many files in the diff. → gather what changes together into one module.
- **Divergent Change**: one file or module is edited for several unrelated reasons. → split so each module changes for one reason.
- **Speculative Generality**: abstraction, parameters, or hooks added for needs the spec doesn't have. → delete it; inline back until a real need shows.
- **Message Chains**: long `a.b().c().d()` navigation the caller shouldn't depend on. → hide the walk behind one method on the first object.
- **Middle Man**: a class or function that mostly just delegates onward. → cut it, call the real target direct.
- **Refused Bequest**: a subclass or implementer that ignores or overrides most of what it inherits. → drop the inheritance, use composition.

## Check two independent axes

Cover both axes unless assigned a specific one. Keep evidence for each separate.

- **Spec**. Derive acceptance examples before reading implementation explanations. Follow each through a real caller. Check for placeholders, silently discarded results, compatibility gaps and scope expansion. Separate unverified claims from defects.
- **Standards and correctness**. Trace a reachable input or ordering through changed assumptions, guards and consumers. Check failure handling, ownership of state and concurrency. Try to disprove the defect. Report a smell only when it causes a concrete problem or the user requested design feedback.

Verify findings against the current snapshot. Lead with supported findings ordered by impact and identify the axis, location, trigger, consequence and smallest fix. Combine duplicate causes. State scope and material gaps even when no defects survive. Leave remediation to a separately authorized task.
