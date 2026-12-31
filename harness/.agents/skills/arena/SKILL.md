---
name: arena
description: Compare competing designs when the user requests alternatives or a costly decision has genuinely different viable options and a common way to distinguish them.
---

# Arena

Keep design read-only unless the task authorizes changes. Reuse the project's glossary and any caller analysis already supplied.

1. **Fix the baseline.** State one decision, the current behaviour, the same caller and failure case, dependencies and hard constraints. Define what observation would favour one option over another.
2. **Develop alternatives.** Start each variant from the brief with a different priority, such as minimising caller knowledge or isolating a known dependency change. Keep hard constraints fixed. Work locally by default. For independent proposals when delegation is permitted, give fresh explorers the brief and distinct priorities without sharing other proposals. Label locally generated alternatives as such.
3. **Try to break each design.** Show the call, who owns the state and what the interface hides. Run the same discriminating experiment against the baseline and each variant within scope. For example, trace a retry after a lost acknowledgement and count which callers must prevent a duplicate write. Seek a counterexample to each claimed advantage. Distinguish traces and predictions from measurements.
4. **Recommend one option.** Compare outcomes against the shared criteria, including the cost of changing callers. Cite the evidence that decides the trade-off and the strongest objection to the recommendation. If evidence is missing, say which result would reverse the choice.
