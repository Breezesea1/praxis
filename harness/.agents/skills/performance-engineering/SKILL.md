---
name: performance-engineering
description: Measure speed, latency, throughput or resource use and verify optimizations. Use for performance goals, not routine simplification.
---

# Measure and improve performance

For a bounded comparison, use one owner and the existing entry point. Run a matched series, verify results, and if warranted fix the measured bottleneck and repeat the same series. Report the evidence directly unless a separate artifact is needed.

1. Define the user-visible metric, representative work and required behavior. Honor resource limits. Keep diagnosis-only requests read-only. Preserve prior evidence.
2. Record the build, environment, input, concurrency, cache state and timing boundary. Compare equal work under the same conditions. Repeat to show variation. Separate startup from steady state where relevant.
3. Check correctness and identify the costly operation. Use the smallest probe that distinguishes the leading cause from an alternative. Expand profiling only if uncertainty could change the decision.
4. For an authorized improvement, change one relevant factor. Preserve supported inputs, output, ordering and failure behavior. Recheck the same workload and applicable gates. Include the affected phase, end-to-end time, errors and material trade-offs.
5. Give sample count, units, variation and limits. For positive lower-is-better baselines use (before − after) / before. Claim speedup only for equivalent work beyond noise. If blocked, state the missing measurement. Stop when the decision is supported.
