### Codex

Check the live `spawn_agent` schema. Use the matching `agent_type` and its fresh-context option (`fork_context = false` or `fork_turns = "none"`). Preserve role permissions. If the role or isolation is unavailable, continue directly where authorized and disclose any unmet independent check.

Treat role settings `model` and `model_reasoning_effort` as independent locks. Check compatibility before and after applying role settings. When only the model is locked, choose an effort supported by both the locked model and the default subagent model (the parent if unset).

Combine `list_agent_models` results, when available, with every additional model the host advertises for the active `spawn_agent` version. Keep candidates listed by either source. A main-chat listing alone does not establish subagent support. Deduplicate by full model ID. Check permissions and supported efforts per route, applying explicit restrictions even if another catalog omits them.

Honor explicit choices and locks first. A fixed full model ID also fixes its route. For automatic choices, separate the two decisions.

1. **Model and effort.** Group routes by exact model and version using client metadata. Treat the description and model name without routing prefixes as hints. Leave ambiguous aliases unclassified. Choose the lightest suitable model and effort with at least one eligible route. Prefer OpenAI across all routes. Consider other families only when no suitable OpenAI option is available.
2. **Route.** Compare only permitted routes for that model and effort. Use known rate limits, recent failures and remaining quota first, then comparable latency and cost. Skip missing evidence. Give no preference to catalog order or the presence or absence of a prefix. Break ties by fewest assignments to that full ID in this session. Count each planned assignment before choosing the next in a parallel batch. Release a reservation if launch fails. Dispatch the full model ID.

Pass only authorized, unlocked `model` and `reasoning_effort` overrides. Respect any requirement for an explicit user request to change models. Leave unknown choices to Codex. If Codex rejects an automatic choice before launch, retry once with a compatible choice or defaults. Preserve locks and report unresolved conflicts.

Track confirmed task IDs, steer active work and wait for outstanding results. Confirm actual settings only from runtime evidence.
