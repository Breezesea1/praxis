---
name: debug
description: Diagnose intermittent failures, competing causes or stalled repairs with a reproducible check. For latency, throughput or resource use start with perf.
---

# Diagnose a functional failure

Keep diagnosis-only requests read-only. Apply instrumentation, fixes and cleanup only within authorized writes. Redact secrets from commands, output and traces. Keep credentials in the environment and capture only the relevant fields.

## Reproduce the reported symptom

Record the failing input, version, environment, expected result and actual result. Find a nearby known-good case. Pick the cheapest check that reaches the real caller and distinguishes these outcomes.

- Reuse a failing test, CLI fixture, local HTTP request or browser action. Assert on the exact wrong result. A different exception is a different failure.
- For input-sensitive bugs, minimize a sanitized trace or reduce a failing generated case while retaining its seed. Compare the same input across known-good and failing versions when useful.
- For intermittent failures, isolate ordering, shared state, cancellation and retries. Control the order with a barrier, fake clock or recorded sequence. If stress is necessary, record the workload, failure count and number of attempts. A single passing retry cannot establish a fix.
- When a step genuinely requires a person, use the [guided reproduction template](scripts/hitl-loop.template.sh) if suitable. Ask only for the missing action or redacted observation.

Shrink the input while preserving the symptom and its control. Keep the original case for final verification. If execution is blocked, trace the first violated contract from available evidence, identify the smallest missing observation and label any remaining inference. Avoid speculative patches.

## Distinguish causes

For each plausible cause predict an observation that could rule it out. Choose a check that separates the leading explanations. For duplicate records, count inbound requests and persistence attempts for the same operation. Two requests and one request with two writes implicate different boundaries.

Inspect existing traces, a debugger or a focused test before adding instrumentation. Change one variable at a time. Tag temporary diagnostics for removal. Stop when evidence identifies the first violated guarantee and explains the control case. For diagnosis only, report the evidence, confidence limits and next check if needed.

## Repair and verify

1. Turn the minimized reproduction into a regression test at the real boundary where practical. Confirm it fails for the expected reason. If the test cannot reach the failure, retain the original probe and explain the coverage gap.
2. Fix the owner of the failed guarantee. If fixes sharing a premise fail the same check, test that premise directly. Remove your own changes supported only by a refuted hypothesis.
3. Recheck the regression, original input and known-good control. For races repeat the same ordering or compare equivalent runs and report residual uncertainty.
4. Remove only your temporary diagnostics and fixtures. Report the cause, decisive check, observed results and remaining gaps.
