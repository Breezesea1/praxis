# 0012. Build offline harnesses from shared engineering practices

Historical decision. [ADR-0015](0015-native-workflow-files.md) supersedes the build and platform adapter design.

## Decision

A user describes the outcome in natural language. The core selects procedures by uncertainty, impact and authorization. An explicit workflow changes how the task is conducted. Existing Matt Pocock skills remain optional external inputs. Their user-only entry points, version management and credentials stay outside this repository.

Keep one role definition per responsibility. Use an explorer for independent investigation, a worker for isolated changes or executable probes and a reviewer for independent read-only judgment. Permission differences belong in the compiler. A method can be used by several roles within their permissions. Add a role only when tool access or isolation requires it.

Two platform adapters emit native role files and append their own dispatch rules. Both share two skill definitions under .agents/skills. The clients own model selection. See the [Codex skills reference](https://developers.openai.com/codex/skills/), [Codex subagents](https://developers.openai.com/codex/subagents/), [ZCode skills](https://zcode.z.ai/cn/docs/skill) and [ZCode subagents](https://zcode.z.ai/cn/docs/subagents).

## Consequences

The builder writes a new content-addressed snapshot for changed instructions. It has no home-directory or installation target. Local experiments run in separate Git fixtures. Source validation proves structure, and reviewing actual execution traces establishes behavior. Before adopting a new rule, reproduce its failure or identify a contract that requires it. Compare the same prompt and starting state, and record both desired behavior and prohibited side effects.
