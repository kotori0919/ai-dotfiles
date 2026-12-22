# Third-party skills bundled in this package

These skill folders are copied from their upstream repositories at the commits below; local additions are listed in the Changes column. Each folder keeps its upstream license file. The profile's own files are listed in `manifest.json` and are not covered by these licenses.

| Folder | Upstream | Commit | Upstream path | License | Changes |
| --- | --- | --- | --- | --- | --- |
| `skills/frontend-design/` | https://github.com/anthropics/skills | ca45fc496a3436251f191354091d557da31c15b5 | `skills/frontend-design` | Apache-2.0 (`LICENSE.txt`) | None |
| `skills/webapp-testing/` | https://github.com/anthropics/skills | ca45fc496a3436251f191354091d557da31c15b5 | `skills/webapp-testing` | Apache-2.0 (`LICENSE.txt`) | 1.5.0: appended a "Device matrix and touch state" section to `SKILL.md`; added `scripts/audit_viewport.js` |
| `skills/impeccable/` | https://github.com/pbakaus/impeccable | 2f97a85a4a87a80066a693bd3546b092bd300772 | `.agents/skills/impeccable` (skill 4.8.0; installed for Codex and OMP) | Apache-2.0 (`LICENSE`, `NOTICE.md` copied from the repository root) | Added `LICENSE` and `NOTICE.md`; skill files unmodified |
| `skills/impeccable-claude-code/` | https://github.com/pbakaus/impeccable | 2f97a85a4a87a80066a693bd3546b092bd300772 | `.claude/skills/impeccable` (installed as `impeccable` for Claude Code) | Apache-2.0 | Same as above |
| `skills/impeccable-hermes/` | https://github.com/pbakaus/impeccable | 2f97a85a4a87a80066a693bd3546b092bd300772 | `.hermes/skills/impeccable` (installed as `impeccable` for Hermes) | Apache-2.0 | Same as above; 1.5.0 adds a "De-slopping a shipped interface" section to `SKILL.md` and `reference/deslop-existing-ui.md` |
| `skills/caveman/`, `skills/caveman-commit/`, `skills/caveman-review/`, `skills/caveman-help/` | https://github.com/JuliusBrussee/caveman | 9b68f7ed12b05e7efaff18e65c5a3fc2849fd0a4 | `skills/<name>` (installed for OMP only) | Apache-2.0 (`LICENSE` copied from the repository root) | Added `LICENSE`; skill files unmodified |
| `skills/styleseed/` | https://github.com/bitjaru/styleseed | ce66f1dc1d14609ec43bc48eed1d97abb51489c8 | `skills/styleseed` (installed for OMP only) | MIT (`LICENSE` copied from the repository root) | Added `LICENSE`; skill files unmodified |

Retrieved 2026-10-31. To update a skill, replace its folder from the upstream path at a newer commit, update this table and `manifest.json`, then regenerate `CONTENTS.sha256` and run the tests.

## Runtime behavior to know

- `impeccable`: its launcher (`scripts/impeccable`) downloads a platform engine binary from the upstream GitHub releases on first run unless one is already present, and verifies it against `scripts/engine-checksums.txt`. The profile treats that download as a new installation that needs approval once. Its design hook is off unless the user turns it on.
- `webapp-testing`: its scripts drive a browser through Python Playwright, which must be installed in the project environment.
- `styleseed`: its workflows include Node scripts (`spawnSync` for its doctor, evidence gate and functional tests) and an update preflight that can check the network. They run only when a styleseed workflow is used.
- `caveman-*` skills here are Markdown only. The Caveman plugin's hooks, proxy, browse and compress scripts are not bundled.
- These third-party scripts were reviewed statically for network and process use when bundled. They were not executed in the build environment.

## Considered and not bundled

| Skill | Reason |
| --- | --- |
| ui-ux-pro-max (nextlevelbuilder, MIT) | Large local data set whose role overlaps frontend-design and impeccable; its broad trigger competes with the design-concept router |
| taste-skill (Leonxlnx, MIT) | Not bundled: it enforces its own house style, which conflicts with the profile rule that the user's brief and approved direction win. If it is already installed as `design-concept`'s optional route `design-taste-frontend`, it is used for reference-led look and feel only |
| web-design-guidelines, writing-guidelines (vercel-labs/agent-skills) | No license file found in the repository at the time of review, so not redistributed; install from upstream if wanted |
| theme-factory (anthropics/skills) | Preset themes for documents and slides; overlaps the concept step |
| ponytail (DietrichGebert, MIT) | The profile core carries the Ponytail principle with an explicit scope; installing the skill would add a second, unscoped copy. OMP already runs the upstream npm plugin |

## Installed by `scripts/externals.py`, not redistributed

These are fetched from their registries at install time with an exact pinned version, only when the user runs the script.

| Item | Source | Pin | License |
| --- | --- | --- | --- |
| context7 MCP server | npm `@upstash/context7-mcp` | 4.4.2 | MIT |
| headroom CLI | PyPI `headroom-ai` | 0.41.0 | Apache-2.0 (per the upstream repository) |

OmniRoute is catalogued in `manifest.json` and not installed: it is a model gateway and changing the model route is outside this kit.
