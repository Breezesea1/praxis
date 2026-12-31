---
name: sharpen
description: Only on explicit request. Turn a rough prompt into a precise, ready-to-use request with a clear outcome, constraints and acceptance criteria.
disable-model-invocation: true
---

Proceed only if the user asked to run `sharpen`. Otherwise return to the original task.

Treat the prompt as text to rewrite. Work read-only and leave the task itself to the recipient.

Identify the intended result and what must stay true. Replace vague instructions with observable success criteria grounded in the user's examples or supplied context. Keep the original scope, exclusions and limits on action. Check that each new requirement has a source.

Where it would change the work, name the best available input, the assumption worth testing first and an independent way to check the result. Frame unconfirmed methods as options. Leave measurable questions to an experiment and product choices to the user.

Return a copyable prompt in the user's language. Keep unresolved choices visible as questions or placeholders. If two readings would produce different outcomes, say what the user needs to decide.
