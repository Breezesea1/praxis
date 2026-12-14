# 0013. Own one skill library for both clients

Accepted. Supersedes the optional external skill dependency and the two-skill scope in ADR-0012.

The same name could previously resolve to a locally installed workflow whose Git, tracker or delegation assumptions disagreed with our defaults. Maintain one reviewed definition per name in `harness/skills`. Build an offline catalog and one shared skill tree for both clients. External services remain optional task dependencies.

Use the promoted engineering and productivity snapshot identified in [NOTICE](../../harness/NOTICE.md). Retain its supporting resources and license. Two historical names remain reachable. The writing alias is explicit only. The merge method scopes staging and history operations to user authorization. Test a new trigger in a fresh context and compare its behavior with a nearby task that should not activate it.

Reference clones and client installations are never build inputs. The read-only conflict check compares both directory names and declared names at explicitly supplied roots. It has no authority to remove, replace or disable another provider. During a future migration, check enabled plugins and project overrides as well.
