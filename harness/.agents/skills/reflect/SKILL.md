---
name: reflect
description: Only on explicit request. Suggest improvements from a coding session.
disable-model-invocation: true
---

Proceed only if the user asked to run `reflect`. Otherwise return to the original task.

Review the requested session, defaulting to this one. Trace costly detours, mistakes or missed feedback to specific decisions in the conversation, diffs or tool results. Check what information and checks were available at the time.

Rank suggestions by impact. For each, cite the observation, propose the smallest change that addresses its cause and explain how to tell whether it helped. If a check already exists, find out why it missed the mistake.

Give advice only. Leave files, settings and memory untouched.
