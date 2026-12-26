### Codex

Check the live `spawn_agent` schema. Use the matching `agent_type` and its fresh-context option (`fork_context = false` or `fork_turns = "none"`). Preserve role permissions. If the role or isolation is unavailable, continue directly where authorized and disclose any unmet independent check.

Classify all siblings first as `simple`, `moderate` or `complex` using the table below.

On Magpie, start with one tool call. Batch the [planner](praxis/magpie_v2.py) with the first reads of `"$HOME/.agents/coordination.md"`, relevant skills and task inputs. Use home-anchored paths in shell commands, e.g. `Get-Content -Raw "$HOME/.agents/skills/code-review/SKILL.md"`. Give the planner one `role:difficulty` per sibling, e.g. `python -ISB "$HOME/.codex/praxis/magpie_v2.py" reviewer:moderate worker:moderate --fast` (Linux: `python3`). Append `--used` for a known fresh parent with zero launches. Otherwise let the planner read session history.

`--fast` reads current roles, model catalog and routing evidence, then balances the batch. It requires a successful sealed delivery for every candidate route and effort on the current backend since the last config or catalog change. Skip separate model listing, configuration reads, script inspection, log queries and manual allocation on this path.

Check live permissions and support at dispatch. `effective` describes locked or inherited settings. When checks pass, immediately copy each `plan[].spawn` in order into `spawn_agent`, adding only `task_name` and `message`. Report `blocked` entries and handle them directly where authorized. A failed planner or `needs_live` supplies no dispatch authorization.

If `needs_live` is returned, host-only choices or restrictions apply, or the runtime requires a fresh lookup, call `list_agent_models` once when available. Replace `--fast` with `--live ID[=effort,...] ...` for the merged eligible OpenAI set. Pass bare IDs where the local efforts match. Outside Magpie, use the live lookup directly.

For explicit user choices use `role:difficulty:model:effort` (leave unlocked fields empty). Use `--inherit` when model overrides are barred, `--default ID` for a runtime default differing from configuration, and `--exclude ID` for each unavailable or rejected route. Replan pending siblings on a backend or eligibility change. If session history is unavailable, pass `--used` followed by one full ID per successful prior launch.

Treat role settings `model` and `model_reasoning_effort` as independent locks. Check compatibility before and after applying role settings. When only the model is locked, choose an effort supported by both the locked model and the default subagent model (the parent if unset).

For a live lookup combine the result with every additional model the host advertises for the active `spawn_agent` version. Keep candidates listed by either source. A main-chat listing alone does not establish subagent support. Deduplicate by full model ID. Check permissions and supported efforts per route, applying explicit restrictions even if another catalog omits them.

Use only OpenAI models for Codex subagents. Verify the model family from client metadata. Exclude ambiguous aliases and routes that can switch to another family.

For V2, require host confirmation or a successful sealed delivery from the current parent backend to the exact child route and model. Match the requested route to the actual serving channel and model. A newer compatibility rejection supersedes success. A catalog entry, model name or V2 flag alone is insufficient. Keep V2 active when a route fails.

For `reviewer` and `worker`, classify each assignment before choosing a model or route. Use the highest applicable tier, even for a short diff. This table takes precedence over the general lightest-model guidance.

| Difficulty | Task characteristics | `reviewer` | `worker` |
| --- | --- | --- | --- |
| Simple | One isolated rule, mechanical edit or single boundary check | `gpt-6.3-astra` + `medium` | `gpt-6.2-sol` + `medium` |
| Moderate | Interacting conditions, algorithm implementation or review, multi-step state changes or behavior across functions | `gpt-6.3-astra` + `high` | `gpt-6.2-sol` + `high` |
| Complex | Concurrent consistency, architectural decisions, transaction recovery or high-risk changes across modules | `gpt-6.3-astra` + `xhigh` | `gpt-6.3-astra` + `medium` |

For these two roles, allow only pairs in the role's column. Honor eligible explicit choices and locks first. A fixed full model ID also fixes its route. Check the effective pair after resolving locks and inheritance. When inheriting the model, set an allowed effort explicitly if permitted and unlocked.

For automatic choices, apply these steps in order.

1. **Model and effort.** Use the exact pair for the role and difficulty. If unavailable, move up to the next eligible tier in the same column. Follow table order even when the effort label decreases. For other roles, choose the lightest suitable combination.
2. **Route.** Keep all permitted, compatible routes for that exact model, version and effort. Exclude active rate limits, exhausted quotas and unresolved outages. Group by actual routing channel across models. Use the gateway's channel ID when known, otherwise the first routing prefix or `native` for a bare model. Merge confirmed aliases. A shared API provider such as `openai` can serve several distinct channels.

Balance assignments within the parent session. Reserve fixed routes first, then plan tasks with the fewest eligible channels first. Choose the channel with the fewest assignments for that model and version, then the fewest across all models. Count each choice immediately, including parallel siblings. Two tasks on different models with the same two idle channels must split across them. Count each child once, retain completed assignments and release failed launches.

For remaining ties on Magpie, the planner rotates channels across parent sessions on the same backend for that model and version. It prefers the least recently assigned channel and staggers overlapping new sessions by first response completion order. Use the last hex byte of `CODEX_THREAD_ID` modulo the number of sorted tied channels when history is absent. If unavailable, draw a random starting offset once per session. Within the chosen channel, prefer available quota and comparable latency and cost, then the least-used full ID. Dispatch the full ID.

Pass only authorized, unlocked `model` and `reasoning_effort` overrides. Respect any requirement for an explicit user request to change models. If Codex rejects an automatic choice before launch, retry at most once by repeating the selection steps with the rejected choice excluded.

Apply these checks before every launch, including explicit choices, role locks, inheritance, defaults and retries. If the effective pair is unknown, a fixed choice conflicts or no eligible combination remains, report the constraint and continue directly where authorized. Disclose any unmet independent check.

Track confirmed task IDs, steer active work and wait for outstanding results. Confirm actual settings only from runtime evidence.
