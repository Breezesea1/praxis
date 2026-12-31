---
name: why
description: Investigate the rationale behind a specific design or behavior when it depends on recorded decisions or change history. Answer simple questions about code mechanics directly.
---

Work read-only. Pin down the choice in question. Start with the closest decision record or documented rationale. If it answers the question, cite it and stop.

Otherwise locate the change that introduced the behavior using focused file or symbol history. Read the diff and its message together. Check directly linked discussions when available. Follow later changes only where they may have superseded the decision.

Explain the original constraint and trade-off with references to the records. Separate stated reasons from inference and current effects. If the records establish only what changed, say which evidence you checked and leave the motive unknown.
