---
name: eng-bounded-collaboration
description: Delegate independent engineering tasks while the main agent implements, integrates, and verifies the real system.
---

# eng-bounded-collaboration

The main agent directly handles meaningful engineering and owns integration. Do trivial work directly. Partition independent tasks by stable files/modules/questions, with explicit no-touch boundaries and bounded concurrency. Pass repository path, HEAD/branch, objective, contracts, facts, allowed edits, forbidden operations, and evidence requirements. Cheap workers do mechanical work; strong reasoning is required for high-risk judgments. Reviewers inspect primary evidence independently. Worker output distinguishes facts, changes, commands, results, assumptions, and risks. Workers cannot change Git topology or publish. While workers run, do useful independent work, not busywork. If reviews disagree, inspect execution, constraints, and source evidence; do not vote on truth.

Source: user-provided engineering personalization; adapted for harness-neutral use. The shared core and higher-priority host instructions remain authoritative.
