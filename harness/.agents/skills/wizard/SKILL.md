---
name: wizard
description: Write an interactive Bash wizard for steps only a human can perform, such as dashboard setup, provisioning, credential entry or a manual cutover.
---

# Wizard

A wizard is a Bash script that guides a human through a manual procedure. It opens the relevant pages, gives precise instructions, and captures and stores values according to the project's setup. It might configure third-party services, run a one-off migration, or move the project from one state to another.

[template.sh](template.sh) provides stage-by-stage progress, confirmation gates, cross-platform URL opening (including WSL), hidden secret entry, dotenv upserts, GitHub Actions and GitLab CI/CD writes, and a closing summary. Copy the library above the `STAGES` marker as-is and put project-specific logic in the stages.

A wizard is ephemeral by default: built for one run, saved to a scratch or `scripts/` path, deleted when the job's done. Commit it only when the user wants a repeatable setup path that should live in the repo.

## Process

### 1. Scope the procedure

Work out every manual step the human must take and every value the procedure captures.

- For setup, inspect project instructions, setup docs, scripts, dotenv examples, framework config and CI workflows. Check `.gitlab-ci.yml` and its configured includes, `.github/workflows/`, or the project's equivalent. Trace the consumers involved in this setup and use the configured variable names, scope and storage. Use examples and configuration references to identify local keys and paths without reading stored secret values.
- For a migration or transition, establish the current state, the target state and the irreversible actions between them.

Resolve each value's destination independently. Use this order:

1. Honor the user's explicit destination and scope.
2. Follow the project's configuration for the consumers involved in this setup.
3. Use the project's actual tools and established conventions where the configuration leaves a choice. An installed CLI alone does not establish a CI destination.
4. Use ordinary defaults for details left open by the preceding steps, such as `.env` when local dotenv storage is already established.
5. Ask if the destination or scope is still ambiguous.

For each value, record its source, whether it is secret, and whether it is local-only, CI-only, stored in both, or used without persistence. Record the exact key and destination of each write, including the local file or store and the CI provider, project or repository, and environment or other scope where applicable. Show the ordered stages and their value destinations to the user for confirmation.

### 2. Map each stage's journey

For each stage, write the precise path a human follows: which URL to open, what to do there, where a value is shown, which variable it fills: e.g. "Dashboard → Developers → API keys → Reveal test key → copy". Where you don't actually know the current UI or the exact command, say so and ask the user or check the docs: never invent steps that may not exist.

**Done when:** every stage traces to concrete instructions a stranger could follow.

### 3. Author the wizard

Copy `template.sh` to the target path. Replace the example stage with one `stage` per step, in dependency order. Set `TOTAL_STAGES` to the number of stages you wrote. Open the relevant URL before asking for a value, use `ask_secret` for hidden entry and use `confirm` before irreversible actions.

Use only the writes listed for each value:

| Storage | Capture and writes |
| --- | --- |
| Local only | Use the project's local store. For compatible dotenv files, set `ENV_FILE` to the configured path and use `write_env KEY "$VALUE"`. Add `--local-default` to `ask` or `ask_secret` when reusing the existing key from that file is appropriate. |
| CI only | Use `ask` or `ask_secret` without `--local-default`, then use the selected CI workflow. Keep the value out of local files and defaults. |
| Both | Use the chosen local and CI writes explicitly. Local defaults are available for the local key when appropriate. |
| No persistence | Capture the value only if the step uses it. Omit `--local-default` and all storage calls. |

Match the CI writer to the destination and pass the configured scope explicitly when needed:

- **GitHub Actions.** Use `set_secret NAME "$VALUE"` or `set_var NAME "$VALUE"` with `gh` options such as `--repo` or `--env` for the selected scope.
- **GitLab CI/CD.** Use `set_gitlab_secret NAME "$VALUE"` for a masked, literal variable or `set_gitlab_var NAME "$VALUE"` for a public variable. Pass `glab` options such as `--repo` and `--scope` when configured. These helpers create variables with `glab variable set`. For updates or other GitLab settings, use the project's verified workflow or manual steps.
- **Other destinations or custom workflows.** Use the project's verified tool or script when available. Otherwise guide the operator through the exact manual steps. Use `pending_ci` with the destination and variable name if the write remains outstanding.

Include manual instructions for the intended CI destination if an automated write is unavailable or fails. The template records failed writes for follow-up and exits unsuccessfully if any are pending. Never redirect a failed hosted write to a local file or a different CI target. Keep stage output and the summary free of captured secrets.

### 4. Verify and hand off

- `bash -n <script>`; run `shellcheck` if available.
- `chmod +x <script>`.
- Trace every captured value to the destinations and keys scoped in step 1. Check that CI-only values avoid local reads and writes, and that a failed CI write leaves the intended destination pending. To exercise scripted routing, use dummy values and mocks with browser opening disabled.
- Tell the user how to run it. If it's a repeatable setup path, keep it in the project and link it from the README when requested so the next person runs the script instead of asking an AI.
