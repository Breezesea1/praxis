---
name: architect
description: Use for consequential design decisions about state ownership, module interfaces, seams and trade-offs. Also use for deep-module vocabulary.
---

# Architect

Keep design read-only unless the task authorizes changes. Use the project's glossary and respect recorded decisions.

1. **Trace a caller.** Follow a real operation through its dependencies to the observable result. Include a failure path. Identify the rule that must hold and where callers currently have to enforce it.
2. **Model the state.** Sketch the data structure, legal transitions and who owns each write. Identify what survives failure and what can be derived instead of stored twice. Eliminate unnecessary sharing before serializing access. Prefer types or storage constraints that exclude illegal states. Put runtime checks where the owner has the facts and controls the write.
3. **Sketch the smallest change.** Show the caller before and after. Compare with keeping the current design. Account for existing callers, stored data and migration cost where relevant. Introduce a seam only for variation you can identify.
4. **Check the trade-off.** Walk a counterexample through the proposed interface. Name an observable check that would disprove the benefit. Recommend the simplest design that meets the contract, cite the deciding evidence and state what would change the choice.

Use [arena](../arena/SKILL.md) only when the user requests competing designs or a costly decision has genuinely competing options that can be compared on common evidence.

## Deep modules

A **module** hides an **implementation** behind an **interface**. Count everything callers must know, including ordering, errors and invariants. **Depth** measures how much behaviour that knowledge buys. A deep module gives callers **leverage** by hiding work and maintainers **locality** by keeping a rule and its verification together.

- **Deletion test.** Remove the module mentally. Which decisions return to callers? If none do, consider removing the indirection.
- **Seam.** Locate where behaviour can vary without changing callers. An **adapter** satisfies the interface there. One adapter suggests a hypothetical seam. Two justified adapters demonstrate real variation.
- **The interface is the test surface.** Check outcomes through the same operations callers use. When combining shallow modules, use [deepening.md](references/deepening.md) to place dependencies and tests.
