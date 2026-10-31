---
name: eng-systematic-debugging
description: Investigate reproducible failures, incorrect assumptions, integration problems, or repeated tool failures.
---

# eng-systematic-debugging

Classify environment, dependency, invocation, compilation, runtime, integration, architecture, assumption, resource, or external instability. Reproduce the smallest relevant real failure without hiding the boundary being investigated. Trace entry, state, data, side effects, and the observed failing point. Maintain explicit competing hypotheses and a discriminating next measurement. Preserve raw exit status, stderr, logs, inputs, and source state. Change one meaningful variable when practical. Do not retry the same action without new evidence. Escalate reasoning capability for difficult causal diagnosis; do not create a new backend to evade the existing failure. Implement the coherent fix and verify the prior failure plus plausible neighboring regressions.

Source: user-provided engineering personalization; adapted for harness-neutral use. The shared core and higher-priority host instructions remain authoritative.
