---
name: arena
description: Compare requested design alternatives or costly choices between viable designs using the same caller and failure case.
---

# Arena

Keep design read-only unless the task authorizes changes. Reuse the project's glossary and any caller analysis already supplied.

1. **Fix the baseline.** State one decision, the current behaviour, the same caller and failure case, dependencies and hard constraints. Define what observation would favour one option over another.
2. **Develop alternatives locally.** Vary one priority per design under the same constraints. Delegate proposals only when the user or project requires independent authors. Give fresh explorers the same brief and distinct priorities without sharing proposals. Identify who produced each option.
3. **Try to break each design.** Show the call, who owns the state and what the interface hides. Run the same discriminating experiment against the baseline and each variant within scope. For example, trace a retry after a lost acknowledgement and count which callers must prevent a duplicate write. Seek a counterexample to each claimed advantage. Distinguish traces and predictions from measurements.
4. **Recommend one option.** Compare outcomes and migration costs for callers and stored data. Cite the deciding evidence, the strongest objection and what would reverse the choice.
