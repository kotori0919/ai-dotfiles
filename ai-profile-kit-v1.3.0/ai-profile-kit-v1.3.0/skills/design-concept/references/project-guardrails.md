# Project guardrail proposal

Use this to propose mechanical checks for a frontend repository. Each item is a project decision: present the scope, the tool, how existing violations are handled, and the cost, then install only what the user approves. Prefer tools the repository already has.

## Candidates

| Check | Prevents | Common tools | Baseline approach |
| --- | --- | --- | --- |
| Layer boundaries | Feature-to-feature imports, UI calling the API directly, cycles | eslint-plugin-boundaries, dependency-cruiser, Steiger for Feature-Sliced Design | Record existing violations, fail only new ones |
| Token-only values | Hardcoded colors, sizes, arbitrary Tailwind values | stylelint `declaration-strict-value`, a Tailwind config without arbitrary values, a small custom lint | Fail on changed files first |
| No hardcoded UI strings | Copy scattered in components where nobody reviews it | `react/jsx-no-literals`, `i18next/no-literal-string` | Start with new components |
| UI copy check | Leaked authoring language in product text | this skill's `scripts/copy_check.py` on message files and rendered text | Allow-list legitimate phrases |
| Unused code | Dead files, exports, dependencies | knip | Warn, then error per category |
| Duplicate code | Copy-pasted blocks | jscpd | Threshold on changed files |
| Edit-time feedback | Violations accumulating during an agent session | harness hooks that run lint after edits | Only checks that are fast |
| Visual regression | Unnoticed layout breakage | Storybook stories with a screenshot diff service, Playwright screenshots in CI | Approved concept is the first baseline |

## Proposal format

```text
Check: <name>
Why now: <observed problem in this repository, with an example>
Tool and config: <tool, files touched>
Scope: <paths, file types>
Existing violations: <count from a dry run> -> <baseline / fix now / warn first>
Cost: <install size, CI time, false-positive risk>
Rollback: <how to remove>
```

## Layer rule for a small app

When Feature-Sliced Design is more structure than the project needs, a four-layer rule captures most of the benefit:

```text
app -> pages -> features -> shared
```

A layer imports only from layers to its right. Features do not import each other. `shared` holds the UI kit, tokens, utilities, and API client, and no business logic.
