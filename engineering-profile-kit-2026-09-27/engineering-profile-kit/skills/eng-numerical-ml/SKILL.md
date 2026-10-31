---
name: eng-numerical-ml
description: Implement or review numerical, signal-processing, training, inference, or ML integration changes.
---

# eng-numerical-ml

Follow real forward/backward paths, trainable parameter ownership, detach/freeze boundaries, losses, and optimizer updates. Structural presence and expected shapes do not prove functional participation. Use controlled perturbation, ablation, numerical references, or invariants. Examples include pitch conditioning moving F0 as intended; gradients reaching the intended trainable component; an optimizer step changing the right parameters; train/validation splitting avoiding source leakage; and packaging preserving reference output within tolerance. Choose appropriate domain metrics: nonzero audio does not establish intelligibility or naturalness. Record dataset/model revisions, seeds, hardware, precision, configuration, and tolerances. Separate numerical correctness from speed, perceived quality, and production readiness. High-risk conclusions need strong reasoning and evidence.

Source: user-provided engineering personalization; adapted for harness-neutral use. The shared core and higher-priority host instructions remain authoritative.
