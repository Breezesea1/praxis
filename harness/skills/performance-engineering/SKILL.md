---
name: performance-engineering
description: Investigate measured or reported slowness, latency, throughput, memory or CPU regressions and benchmark optimizations. Use for performance goals, not generic requests to simplify code.
---

# Measure and improve performance

1. Define the unit of work, user-visible metric, acceptable output and representative workload. Use the caller's target if supplied. Keep diagnosis read-only when the user asks why something is slow. Use existing local benchmarks or bounded fixtures within authorized resource limits.
2. Capture a baseline before optimization. Record the build, input size, concurrency, cache state and measurement boundary. Separate startup from steady state. Repeat comparable runs to understand variation. If execution is unavailable, identify the missing measurement and label proposed causes as hypotheses.
3. Localize the bottleneck with a discriminating observation. For latency, separate queueing, computation and I/O. For throughput, inspect saturation and contention. For memory, distinguish allocation rate, peak usage and retained objects. Inspect scaling with input size when growth is the suspected cause.
4. Test the leading explanation against an alternative. For example, count database calls and time one representative query to distinguish repeated round trips from a slow query. For a newly broken workload, use the project's regression diagnosis practice to isolate the change.
5. When edits are requested, change one relevant factor at a time. Repeat the same workload and correctness checks on both versions. Compare end-to-end results as well as the affected phase. Include error rates or resource trade-offs when they could explain an apparent speedup.
6. Report comparable values with units, sample count and variation. For lower-is-better metrics, reduction is (baseline − candidate) / baseline when the baseline is positive. Avoid a speedup claim if conditions differ, output changed, work was dropped or the difference is within noise. Stop once the goal is demonstrated or identify the next decisive measurement.
