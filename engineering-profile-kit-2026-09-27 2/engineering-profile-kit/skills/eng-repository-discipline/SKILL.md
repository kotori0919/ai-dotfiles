---
name: eng-repository-discipline
description: Manage persistent project state, coherent local checkpoints, dirty changes, branches, and worktrees safely.
---

# eng-repository-discipline

Inspect git status, branch/HEAD, parent repositories, worktrees, remotes, and repository policy before changes. Continue the canonical active branch unless real isolation is needed. Never branch/worktree per session or agent by default. If isolation is justified, define owner, integration path, and cleanup condition. Preserve pre-existing dirty edits; no automatic stash/reset/revert. Commit coherent validated units only within permission; inspect diff, generated output, secrets, and unrelated edits. Local commit permission never implies push/PR/release permission. Integrate useful experiments; keep raw evidence references but remove obsolete scratch dependencies when safe. Do not delete others' state or rewrite shared history. Initialize Git only in the real persistent project, not nested or arbitrary directories.

Source: user-provided engineering personalization; adapted for harness-neutral use. The shared core and higher-priority host instructions remain authoritative.
