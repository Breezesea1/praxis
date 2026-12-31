# Codex subagent overrides

Before an override, combine `list_agent_models` results when available with other candidates explicitly advertised for this version of `spawn_agent`. Deduplicate by full ID. Check restrictions and supported efforts per ID. A main-chat listing alone does not establish subagent support. When only the role model is fixed, choose an effort compatible with both that model and the default subagent model (the parent if unset).

1. For automatic choices, select the lightest eligible model and effort likely to complete the assignment in one pass. Group routes only when client metadata identifies the same model and version. Treat similar names and prefixes as hints.
2. Among eligible routes for that choice, compare known limits, recent failures and remaining quota, then comparable latency and cost. Use only evidence attributable to each route. Skip missing comparisons. Break ties by fewest assignments to the full ID in this session. Count each planned assignment before choosing the next in a batch.

Pass only authorized, supported and unlocked overrides (`model` as a full ID, `reasoning_effort` as a supported level). Leave unknowns to Codex. Release a reservation on confirmed launch failure. Retry a pre-launch rejection of an automatic choice once with a compatible choice or defaults, preserving bindings. Check task status when launch is uncertain. Confirm execution only from runtime evidence.
