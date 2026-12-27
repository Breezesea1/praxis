# Praxis skills

[Sources and attribution](NOTICE.md)

## Explicit only

- [ask-matt](skills/ask-matt/SKILL.md)  Recommend one next step or bundled skill for a user's goal without starting it.
- [grill-me](skills/grill-me/SKILL.md)  Interview me to sharpen a plan or design.
- [grill-with-docs](skills/grill-with-docs/SKILL.md)  Interview me about a project decision and capture agreed terminology and architectural trade-offs.
- [handoff](skills/handoff/SKILL.md)  Compact the current conversation into a handoff document for another agent to pick up.
- [implement](skills/implement/SKILL.md)  Deliver a defined change from a conversation, local spec or ticket and verify the result.
- [implement-spec](skills/implement-spec/SKILL.md)  Build a whole specification by scheduling independently testable slices in dependency order.
- [improve-codebase-architecture](skills/improve-codebase-architecture/SKILL.md)  Scan a codebase for deepening opportunities, present them as a visual HTML report, then grill through whichever one you pick.
- [retro](skills/retro/SKILL.md)  Conduct a retrospective on a coding session.
- [setup-matt-pocock-skills](skills/setup-matt-pocock-skills/SKILL.md)  Configure a project tracker, triage labels and glossary conventions for the bundled methods.
- [teach](skills/teach/SKILL.md)  Teach the user a new skill or concept, within this workspace.
- [to-questionnaire](skills/to-questionnaire/SKILL.md)  Turn a decision you can't fully answer into a questionnaire for someone else to fill in.
- [to-spec](skills/to-spec/SKILL.md)  Synthesize an agreed specification from the conversation and project evidence.
- [to-tickets](skills/to-tickets/SKILL.md)  Split an agreed outcome into independently verifiable tickets with real dependency edges.
- [triage](skills/triage/SKILL.md)  Move issues and external PRs through a state machine of triage roles, categorise, verify, grill if needed, and write agent-ready briefs.
- [wait-what](skills/wait-what/SKILL.md)  Stop. That last message did not land: re-pitch it.
- [wayfinder](skills/wayfinder/SKILL.md)  Plan a huge chunk of work (more than one agent session can hold) as a shared map of decision tickets on your issue tracker, and resolve them one at a time until the way to the destination is clear.
- [writing-great-skills](skills/writing-great-skills/SKILL.md)  Legacy explicit entry for skill authors. Use the shared writing-for-agents method and Skill mechanics.

## Available on demand

- [code-review](skills/code-review/SKILL.md)  Inspect a branch, PR, commit range or working tree against project standards and the original request. Report supported defects and coverage gaps without editing.
- [codebase-design](skills/codebase-design/SKILL.md)  Shared vocabulary for designing deep modules. Use when the user wants to design or improve a module's interface, find deepening opportunities, decide where a seam goes, make code more testable or AI-navigable, or when another skill needs the deep-module vocabulary.
- [diagnosing-bugs](skills/diagnosing-bugs/SKILL.md)  Diagnose intermittent failures, competing causes or stalled repairs with a reproducible check. For latency, throughput or resource use start with performance-engineering.
- [domain-modeling](skills/domain-modeling/SKILL.md)  Build and sharpen a project's domain model. Use when discussing codebase terminology, writing or editing a GLOSSARY.md, or recording or editing an ADR.
- [grilling](skills/grilling/SKILL.md)  Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases.
- [performance-engineering](skills/performance-engineering/SKILL.md)  Investigate measured or reported slowness, latency, throughput, memory or CPU regressions and benchmark optimizations. Use for performance goals, not generic requests to simplify code.
- [pr](skills/pr/SKILL.md)  Use when writing a PR body.
- [prototype](skills/prototype/SKILL.md)  Build a throwaway prototype to answer a design question. Use when the user wants to sanity-check whether a state model or logic feels right, or explore what a UI should look like.
- [research](skills/research/SKILL.md)  Investigate a question using primary sources and deliver traceable findings. Save research notes when requested.
- [resolving-merge-conflicts](skills/resolving-merge-conflicts/SKILL.md)  Resolve conflicts in an already active Git merge or rebase when requested. Leave unrelated changes and Git history intact.
- [tdd](skills/tdd/SKILL.md)  Test-driven development. Use when the user wants to build features or fix bugs test-first, mentions "red-green-refactor", or wants integration tests.
- [verification](skills/verification/SKILL.md)  Verify a fix, refactor or feature against its original requirements when asked for acceptance evidence, when multiple components interact, or when green tests may miss a consequential regression. Ordinary local edits need only a focused check.
- [wizard](skills/wizard/SKILL.md)  Generate an interactive bash wizard that walks a human through steps only they can perform. Use when provisioning infrastructure, setting up credentials or CI secrets, walking an unfamiliar third-party dashboard, or running a one-off migration or cutover. Don't invoke this for steps the agent can perform itself.
- [writing-for-agents](skills/writing-for-agents/SKILL.md)  Writing documents for agents. Use when creating or editing skills, or modifying AGENTS.md or CLAUDE.md.
