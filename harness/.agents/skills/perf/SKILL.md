---
name: perf
description: Measure speed, latency, throughput or resource use for a performance goal and verify optimizations on the same workload.
---

# Measure and improve performance

Use one owner and the existing entry point. Keep diagnosis read-only, preserve prior evidence and honor resource limits.

1. Define the decision, user-visible metric and required behavior. Compare repeated runs with the same inputs, environment, concurrency, cache state and timing boundary. Record builds and separate startup when relevant.
2. Verify equivalent results. Use the smallest probe that isolates the bottleneck. If authorized and warranted, change one factor, preserve supported inputs, ordering and failure behavior, then repeat the same benchmark and required checks.
3. Stop once correctness holds and the measured difference exceeds run-to-run variation. Add a measurement only if it could change the decision. Otherwise report an inconclusive result or the missing evidence.

Report sample counts, units, variation, end-to-end impact and trade-offs. For a positive lower-is-better baseline use (before − after) / before.
