# Domain Docs

How the engineering skills should consume this repo's domain documentation when exploring the codebase.

## Before exploring, read these

- Use the project's glossary, whether it lives in `CONTEXT.md` or `GLOSSARY.md`. Follow the established context map, if present, to the glossaries relevant to the topic.
- Read relevant shared and context-specific ADRs in the project's established locations.

If a glossary or ADR is absent, proceed with the available documentation. Use `/domain-modeling` to capture resolved terms and decisions when documentation edits are in scope.

## File structure

Adapt these examples to the project's existing glossary, map and ADR paths. For a new single-context layout:

```
/
├── GLOSSARY.md
├── docs/adr/
│   ├── 0001-event-sourced-orders.md
│   └── 0002-postgres-for-write-model.md
└── src/
```

For a new multi-context layout:

```
/
├── GLOSSARY-MAP.md
├── docs/adr/                          ← system-wide decisions
└── src/
    ├── ordering/
    │   ├── GLOSSARY.md
    │   └── docs/adr/                  ← context-specific decisions
    └── billing/
        ├── GLOSSARY.md
        └── docs/adr/
```

## Use the glossary's vocabulary

When your output names a domain concept (in an issue title, a refactor proposal, a hypothesis, a test name), use the term and aliases defined in the applicable project glossary.

If the concept you need isn't in the glossary yet, that's a signal: either you're inventing language the project doesn't use (reconsider) or there's a real gap (note it for `/domain-modeling`).

## Flag ADR conflicts

If your output contradicts an existing ADR, surface it explicitly rather than silently overriding:

> _Contradicts ADR-0007 (event-sourced orders), but worth reopening because…_
