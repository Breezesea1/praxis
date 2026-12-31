---
name: correct
description: Only on explicit request. Find a durable way to prevent a recurring mistake.
disable-model-invocation: true
---

Proceed only if the user asked to run `correct`. Otherwise return to the original task.

Trace real occurrences to the decision that allowed the same mistake to recur. Find a nearby valid case that a broad fix could break. If the examples do not establish a shared cause, report the gap.

Prefer a small change to the structure or types that makes the mistake impossible. For a recognizable pattern, consider a static check. For behavior that depends on runtime context, consider a regression test. Check whether an existing safeguard can cover the gap.

With authorization to edit, make the smallest effective change. Replay a real violation against the new safeguard in isolation. Check that the ordinary project command catches it, then passes on the correction and the nearby valid case. Remove obsolete examples within scope that would teach the mistake again. For advice only, describe the same checks. Distinguish observed results from predictions.
