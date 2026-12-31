---
name: setup-verification
description: Only on explicit request. Create or update the project's acceptance guide so another person can exercise real features and check the results.
disable-model-invocation: true
---

Proceed only if the user asked to run `setup-verification`. Otherwise return to the original task.

Follow the requested location and project conventions. Update the existing acceptance entry in place, preserving unrelated instructions. If none is designated, use `docs/agents/verification.md` relative to the project root. Make a custom location discoverable from project instructions when authorized.

Trace real callers, scripts and tests. Write the shortest guide someone can follow from a fresh checkout. Reuse working commands and link to maintained instructions. If a repeated manual step prevents reliable checks, add the smallest project-local driver within scope and run it from the guide.

- Give the working directory, prerequisites, safe test data and exact startup command. Show how to confirm the intended build or instance is ready. For a CLI, use a known input and its expected output and exit status.
- Map each relevant feature to its user action or command and the observable result that proves it works. Include where to read the evidence and how to distinguish a relevant failure from a setup error.
- Isolate ports, profiles and test data. Stop only processes started for this run. Remove created test data, restore changed settings and confirm the reported evidence survives cleanup.

Follow the guide once through a real entry point in an isolated environment. Check a successful operation and a safe negative case that would expose a false pass. Compare both results with the documented expectations, clean up and correct any inaccurate steps. Report the observations and any steps blocked by permissions or missing dependencies. Mark untested paths explicitly.
