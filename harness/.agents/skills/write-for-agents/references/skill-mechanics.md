# Skill mechanics

Use a lowercase hyphenated directory and matching `name` in the YAML header of `SKILL.md`. State the outcome and trigger in `description`. Follow the host's metadata and catalog conventions. Use relative links to supporting files.

- **On demand.** Choose this when a task or another method needs to reach the skill without a direct user request. Give each distinct trigger one phrase. Mention a nearby exclusion only if it prevents a likely misfire.
- **Explicit only.** Reserve workflows the user chooses. In Praxis set `disable-model-invocation: true`, begin the description with `Only on explicit request.` and open the body with “Proceed only if the user asked to run `name`. Otherwise return to the original task.” Substitute the actual name. Set `policy.allow_implicit_invocation: false` in `agents/openai.yaml`. Help can recommend these skills. Only the user starts one.

Keep common material in one reference. Split a method into another skill only when callers need an independent entry. Check the catalog, invocation policy, UI label and links together after a rename.
