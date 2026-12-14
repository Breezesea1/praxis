# Praxis vocabulary

- **Harness** — the instructions, methods, execution roles and feedback that guide a coding agent.
- **Core** — the small set of decisions always included in each platform's AGENTS.md.
- **Skill** — a bundled method with a name, invocation policy, SKILL.md body and optional local resources. The source lives under `harness/skills`. Reference checkouts and installed packages are outside the build.
- **Role** — an independently assigned scope and permission boundary. The same role can apply different methods.
- **Coordination** — the main agent's instructions for dividing work, assigning ownership and integrating evidence when delegating.
- **Bundle** — a local snapshot of both native instruction trees and shared skills, identified by the digest of a file manifest.
- **Fixture** — an isolated Git repository constructed from the starting files of one scenario.
- **Observation** — an evaluator's judgment about a specific event, with supporting evidence. An exclusion passes when that event was absent.

The repository uses this file as the single glossary. Resolve references to GLOSSARY.md here.
