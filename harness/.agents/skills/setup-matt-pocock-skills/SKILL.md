---
name: setup-matt-pocock-skills
description: Only on explicit request. Configure project tracking, triage labels and glossary conventions.
disable-model-invocation: true
---

Proceed only if the user asked to run `setup-matt-pocock-skills`. Otherwise return to the original task.

# Configure this project

Configure the project's issue tracker, triage labels, and domain documentation. A rerun should preserve existing choices and fill gaps or apply requested changes.

## 1. Explore and resolve choices

Read the root `AGENTS.md` and `CLAUDE.md`, their `## Agent skills` blocks, and the project docs they reference. Check `docs/agents/` for prior setup, local Git remotes and available tracker tools, and whether `triage` is installed. Find the project's glossary, any context map, and the shared and context-specific ADR paths.

Resolve each choice in this order:

1. The user's explicit selection for this run.
2. Existing project configuration and applicable standing user preferences.
3. Evidence from actual tools and paths, such as an identifiable tracker remote or an existing glossary map.
4. Skill defaults for gaps where they fit the project.
5. Ask only about choices that remain unresolved. If project settings and standing preferences disagree and their scope does not resolve the conflict, ask which to use.

Treat tool availability as evidence of feasibility. If a selected tracker is unavailable, report the missing prerequisite and keep the selection. An existing `.scratch/` directory does not select a tracker.

### Issue tracker

Use the configured tracker and its docs path. For an unconfigured project, an identifiable GitHub or GitLab remote can inform the recommendation. Offer GitHub (`gh`), GitLab (`glab`), local Markdown, or another workflow the user describes when the destination is unresolved. The hosted template default is GitHub where supported by the project. Use the `.scratch/<feature>/` layout only for a selected local Markdown tracker without an established layout.

Preserve custom tracker commands, conventions and aliases, and keep existing PR/MR request-surface flags unless the user changes them. The seed defaults those flags to `no` for new configuration only. Verify the target project before any hosted write. Do not initialize Git or change remotes during setup.

### Triage labels

Preserve existing role-to-label mappings and aliases, including when `triage` is unavailable. By default, add new label docs only if `triage` is installed. Use the tracker vocabulary established for each role. For roles without a mapping, the defaults are `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, and `wontfix`. Ask about any mappings that remain ambiguous.

### Domain docs

Keep the established `CONTEXT.md` or `GLOSSARY.md` that defines domain terms, any existing context map such as `CONTEXT-MAP.md` or `GLOSSARY-MAP.md`, terminology aliases, and the actual ADR layout. Follow configured paths, including context-specific paths from a map. Distinguish a domain glossary from unrelated agent instructions. When a project uses `CONTEXT.md` as its glossary, direct skills that refer to `GLOSSARY.md` to that file.

For a new layout, default to one root `GLOSSARY.md` and `docs/adr/`. Use a multi-context layout if selected, or ask about one if several bounded contexts are evident and the layout is unclear. Record paths and reading rules without creating empty glossaries, maps, or ADR directories.

### Instruction files

Use the user's selection or the project's instructions to identify the files that carry this guidance. Update each relevant existing `## Agent skills` block in place. If both `AGENTS.md` and `CLAUDE.md` carry the guidance for their clients, keep both in sync. If neither has the block, use the existing file or files applicable to the client setup. Ask if the target is unclear or neither file exists. Reuse an existing file or shared reference and avoid creating a second instruction file or duplicating a block. For a symlink, verify authorization for the target and edit a shared target only once.

## 2. Confirm the proposed changes

Summarize what you found and ask only the unresolved questions. If changes are needed, show the proposed edits to the instruction blocks and docs, including any new files and their paths. Include any proposed hosted label changes with the target project and label names. Wait for approval before writing local files. Approval of project documentation is separate from authorization to change a hosted tracker.

## 3. Apply only the approved changes

Preserve custom instructions and docs. Edit affected entries in place and use the seed templates only to fill gaps or create missing docs. Use the existing configured docs paths, defaulting new docs to `docs/agents/issue-tracker.md`, `docs/agents/triage-labels.md`, and `docs/agents/domain.md`. For a custom tracker without a template, document the selected workflow.

- [GitHub tracker](./issue-tracker-github.md)
- [GitLab tracker](./issue-tracker-gitlab.md)
- [Local Markdown tracker](./issue-tracker-local.md)
- [Triage label mapping](./triage-labels.md)
- [Domain doc layout and reading rules](./domain.md)

Keep each relevant `## Agent skills` block concise. Under `### Issue tracker`, `### Triage labels`, and `### Domain docs`, summarize the applicable configuration and point to its docs. Include triage guidance when it is configured or newly added. For GitLab, include “Write merge request (MR) descriptions with the `pr` skill.” when that guidance is missing.

Follow the [hosted tracker authorization rules](../issue-tracker.md) before provisioning any labels. Only provision missing labels when the user has authorized that action for the verified project. Tracker selection and local setup approval grant no hosted write permission.

Report the changes and any pending setup. If the rerun needed no changes, say so and leave the files untouched.
