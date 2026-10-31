---
name: eng-evidence-validation
description: Select and execute tests that decide a real engineering question rather than increasing pass counts.
---

# eng-evidence-validation

State the protected requirement, invariant, defect, boundary, or output-quality property before adding a test. Prefer the canonical real execution path and justified integration fixtures. Mocks must disclose what they do not prove. Test-first is useful when it captures a failure; do not delete valid existing implementation because it predates a test. Preserve meaningful legacy contracts until evaluated. Define expected outputs/tolerances and compare baselines. File existence, tensor shape, nonzero audio, success exit codes, and large test counts are not sufficient for semantic quality claims. Record command, cwd, material environment, actual result, and evidence path. Report NOT_RUN/BLOCKED instead of invented success. Completion includes integrated behavior, meaningful validation, reviewed work, and stated uncertainty.

Source: user-provided engineering personalization; adapted for harness-neutral use. The shared core and higher-priority host instructions remain authoritative.
