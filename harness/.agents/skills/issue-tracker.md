# Spec and ticket delivery

Read the owning project's `docs/agents/issue-tracker.md` when present. In a multi-repo workspace, use that project's instructions and remote. Follow its conventions for issue types, links and labels.

- **Drafts.** When the user requests a draft only, skip destination selection and publication even with standing authorization. Return the draft in chat. Save a draft file only at the user's request.
- **Destination.** Use the user's explicit destination or the configured tracker. If the destination is missing or ambiguous, ask where to deliver. An existing `.scratch/` directory or a local input spec does not select a tracker.
- **Local Markdown.** Write files only for a local destination. Follow the project's paths, using the skill's default paths if unspecified. Return the saved paths.
- **Hosted tracker.** Verify the target project before writing. Publish to GitHub, GitLab or another hosted tracker only with current or standing user authorization for that project and action. Tracker configuration alone grants no permission. If permission is missing, show the proposed content and ask for it alongside any required approval. Once authorized, publish directly and return the issue links.

If a hosted operation fails, report the target, the error, confirmed links and unfinished work. Never fall back to local files. Before retrying an uncertain or partial write, check the tracker and resume from the first missing operation.
