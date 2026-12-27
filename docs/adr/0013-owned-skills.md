# 0013. Own one skill library for both clients

Accepted. Supersedes the optional external skill dependency and the two-skill scope in ADR-0012.

The same name could previously resolve to a locally installed workflow whose Git, tracker or delegation assumptions disagreed with our defaults. Maintain one reviewed definition per name in [the shared skill tree](../../harness/.agents/skills/) and one [catalog](../../harness/.agents/CATALOG.md) for both clients. External services remain optional task dependencies.

Use the promoted engineering and productivity snapshot identified in [NOTICE](../../harness/.agents/NOTICE.md). Retain its supporting resources and license. Two historical names remain reachable. The writing alias is explicit only. The merge method scopes staging and history operations to user authorization. Test a new trigger in a fresh context and compare its behavior with a nearby task that should not activate it.

When merging files, compare directory names and declared names against existing skills, enabled plugins and project overrides. Preserve user changes and other providers.
