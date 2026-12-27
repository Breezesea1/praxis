# 0015. Maintain native workflow files directly

Accepted. Supersedes [ADR-0014](0014-native-distribution.md) and the build assumptions in [ADR-0012](0012-repository-harness.md).

Both clients can read the workflow files directly. The former build and installation steps added platform dependencies and made editing a rule depend on a separate release process.

Keep the shared skill library from [ADR-0013](0013-owned-skills.md) in `harness/.agents/` alongside the native `.codex/` and `.zcode/` trees. Users merge the relevant files into their own directories. Version control provides the change history. Check shared rules and role text for drift across both client formats.
