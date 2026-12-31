---
name: deepen
description: Only on explicit request. Present opportunities to deepen modules in an HTML report and discuss the selected one.
disable-model-invocation: true
---

Proceed only if the user asked to run `deepen`. Otherwise return to the original task.

# Deepen modules

Use [architect](../architect/SKILL.md) to identify rules that callers currently enforce and the module that could own them. Prefer changes that simplify real callers and make failures easier to test.

## Process

### 1. Explore

**Scope before you scan: YAGNI.** Deepening a module pays off by making future changes to it easier, so put extra weight on the parts of the codebase that have recently changed. Decide *where* to look before you look:

- If the user named a direction (a module, a subsystem, a pain point), take it, and skip the inference below.
- Otherwise, walk back a good stretch of the commit history (`git log --oneline`) to find the codebase's hot spots, the files and areas that keep coming up, and let those paths pull your attention first. If the changes are scattered with no clear hot spot, widen the net.

Read the project's domain guidance (usually `docs/agents/domain.md`) first. Use the established glossary, whether it lives in `CONTEXT.md` or `GLOSSARY.md`. Follow the project's context map, such as `CONTEXT-MAP.md` or `GLOSSARY-MAP.md`, to the relevant glossaries. Read the applicable shared and context-specific ADRs at their established paths.

Walk the codebase directly or delegate an independent survey to a fresh explorer when permitted. Don't follow rigid heuristics; explore organically and note where you experience friction:

- Where does understanding one concept require bouncing between many small modules?
- Where are modules **shallow**, with an interface nearly as complex as the implementation?
- Where have pure functions been extracted just for testability, but the real bugs hide in how they're called (no **locality**)?
- Where do tightly-coupled modules leak across their seams?
- Which parts of the codebase are untested, or hard to test through their current interface?

Apply the **deletion test**. If removing a layer returns no decisions to its callers, consider removing it. If callers would have to duplicate a rule, keep that rule together.

### 2. Present candidates as an HTML report

Write a self-contained HTML report to the user's explicit output path or, if absent, the project's configured report path. If neither is set, use the OS temp directory. Resolve it from `$TMPDIR`, falling back to `/tmp` (or `%TEMP%` on Windows), and write to `<tmpdir>/architecture-review-<timestamp>.html` so each default run gets a fresh file. Open it for the user (`xdg-open <path>` on Linux, `open <path>` on macOS, `start <path>` on Windows) and tell them the absolute path.

The report uses **Tailwind via CDN** for layout and styling, and **Mermaid via CDN** for diagrams where a graph/flow/sequence reliably communicates the structure. Mix Mermaid with hand-crafted CSS/SVG visuals: use Mermaid when relationships are graph-shaped (call graphs, dependencies, sequences), and hand-built divs/SVG when you want something more editorial (mass diagrams, cross-sections, collapse animations). Each candidate gets a **before/after visualisation**. Be visual.

For each candidate, render a card with:

- **Files**: which files/modules are involved
- **Problem**: why the current architecture is causing friction
- **Solution**: plain English description of what would change
- **Benefits**: explained in terms of locality and leverage, and how tests would improve
- **Before / After diagram**: side-by-side, custom-drawn, illustrating the shallowness and the deepening
- **Recommendation strength**: one of `Strong`, `Worth exploring`, `Speculative`, rendered as a badge

End the report with a **Top recommendation** section: which candidate you'd tackle first and why.

**ADR conflicts**: if a candidate contradicts an existing ADR, only surface it when the friction is real enough to warrant revisiting the ADR. Mark it clearly in the card (e.g. a warning callout: _"contradicts ADR-0007, but worth reopening because…"_). Don't list every theoretical refactor an ADR forbids.

See [html-report.md](references/html-report.md) for the full HTML scaffold, diagram patterns, and styling guidance.

Do NOT propose interfaces yet. After the file is written, ask the user: "Which of these would you like to explore?"

### 3. Grilling loop

Once the user picks a candidate, use [grilling](../grilling/SKILL.md) and [domain modeling](../model-domain/SKILL.md) within the scope below. Discuss constraints, dependencies, the shape of the deepened module, what sits behind the seam, and what tests survive.

Keep review and discussion read-only apart from the report. Propose new or revised glossary terms and ADR wording inline. Selecting a candidate does not authorize documentation edits.

- If the user authorizes glossary edits, update the existing glossary for the relevant context. Create a glossary only if that context has none and the authorized work needs one. Never create a second glossary for the same context.
- If a rejection records a durable decision a future reviewer needs, offer to record it as an ADR. Write it only with authorization and use the project's ADR layout.
- For competing interfaces, use [arena](../arena/SKILL.md) with the same caller and failure case.
