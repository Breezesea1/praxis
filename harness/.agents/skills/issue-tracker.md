# Project issue tracker

Read the owning project's tracker and label guides at the paths its instructions identify (defaults: `docs/agents/issue-tracker.md` and `docs/agents/triage-labels.md` when present). In a multi-repo workspace, use that project's instructions and remote. Follow its conventions for issue types, links, references and label mappings.

## Lookup

Use the source the user identified. Resolve bare numbers and relationships through the project's tracker. A local spec can have hosted child issues. If a required reference is ambiguous, ask which project or item to use.

Distinguish a successful empty result from a failed or incomplete query. On failure, report the missing evidence and keep dependent work blocked. Never infer that tickets or blockers are absent from a timeout, denied access or a partial listing.

## Delivery

- **Drafts.** When the user requests a draft only, skip destination selection and publication even with standing authorization. Return the draft in chat. Save a draft file only at the user's request.
- **Destination.** Use the user's explicit destination, then the configured tracker and applicable standing preferences. If the destination is missing or ambiguous, ask where to deliver. An existing `.scratch/` directory or a local input spec does not select a tracker.
- **Local Markdown.** Write files only for a local destination. Follow the project's paths, using the skill's default paths if unspecified. Return the saved paths.
- **Hosted tracker.** Verify the target project before writing. Create or change issues, comments, links, labels and assignments on GitHub, GitLab or another hosted tracker only with current or standing user authorization for that project and action. Tracker configuration alone grants no permission. If permission is missing, show the proposed changes and ask for it alongside any required approval. Once authorized, apply the changes and return the issue links.

If a hosted operation fails, report the target, the error, confirmed links and unfinished work. Never fall back to local files. Before retrying an uncertain or partial write, check the tracker and resume from the first missing operation.
