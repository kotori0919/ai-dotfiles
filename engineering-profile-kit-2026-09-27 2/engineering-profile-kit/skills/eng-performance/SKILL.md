---
name: eng-performance
description: Investigate a measured bottleneck or claim a latency, throughput, memory, or resource improvement.
---

# eng-performance

Define the product metric and controlled baseline. Distinguish latency, throughput, tail latency, CPU/GPU time, memory/VRAM, I/O, synchronization, serialization, and kernel overhead. Check warmup, cache state, asynchronous device synchronization, input sizes, batching, seeds, and environment. Identify the limiting resource, change the relevant canonical path, measure again, and check quality/correctness regressions. Preserve raw data and analysis method. Do not infer an improvement from code appearance or unrelated benchmark numbers. Parallel investigations may test independent hypotheses, but the main agent owns interpretation.

Source: user-provided engineering personalization; adapted for harness-neutral use. The shared core and higher-priority host instructions remain authoritative.
