---
name: verify
description: Verify observable behavior when asked for acceptance evidence, when components interact or when passing tests could miss a consequential regression. Ordinary local edits need only a focused check.
---

# Verify observable behavior

Use the project's designated acceptance guide or `docs/agents/verification.md` if present. Follow relevant paths through the project's own tools. Fill gaps directly and report evidence inline. Leave guide creation and updates to an explicit request.

1. Derive the expected outcome from the request, public contract or known-good behavior before reading the implementer's explanation. Identify the relevant version and target (working tree, build, service or installed copy). Resolve conflicting expectations from authoritative evidence or surface the ambiguity.
2. For each material claim, pick the smallest observation that could contradict it. Reuse credible evidence for the same version and environment. Inspect what existing tests actually assert. Follow a real caller through the changed boundary if mocks hide it.
3. Recheck the target for intervening changes. Exercise the most informative missing case within the assignment's permissions. For a fix, compare the original failure with the corrected result. For a refactor, compare representative outputs and side effects with the baseline. For a new path, check success and the failure most likely to leave incorrect state. Use isolated fixtures for mutations and clean up resources you created. In read-only mode, inspect available evidence and send any probe requiring writes and its expected signal to the requester.
4. Check that the probe can fail for the right reason. Watch for an empty test selection, skipped assertions, stale binaries, cached output or a request hitting the wrong instance. When results disagree, narrow the first observable divergence before changing anything.
5. Report what passed, failed or remains unverified, with the decisive observation and reproducible command or action. Distinguish a blocked check from a failed requirement. Fix issues only when implementation is in scope, then rerun affected checks and required gates.

Example: a successful save response establishes that the request returned. If the requirement is durability, reopen the record through a fresh client and compare the saved value. If the only evidence comes from the original client's cache, durability is still unverified.
