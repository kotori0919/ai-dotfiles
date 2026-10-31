---
name: design-concept
description: Use before building screens for a new product UI, a redesign, or a changed visual direction. Builds an interactive concept component on provisional design tokens, gets the user's approval of the visual direction, then freezes the tokens and writes the project DESIGN.md. Also use to set up or run UI copy checks and to propose frontend guardrails. Do not use for small additions inside an already approved design system.
---

# Design concept before screens

Part of the personal AI profile (ai-profile-kit). The profile core governs authority, approval, and reporting; this skill adds the frontend procedure. Read only the sections the task needs.

## When this applies

| Situation | Action |
| --- | --- |
| New product UI, no design system | Full procedure below |
| Redesign or changed visual direction | Full procedure, scoped to what changes |
| Repository already has tokens and components | Skip the concept. Read them and write or update DESIGN.md (step 6) |
| New screen inside approved tokens | No concept. Build with existing tokens and components |

## Procedure

1. **Gather context.** Audience, purpose, the core task the UI serves, references the user gave, brand words, platform, existing assets. Read the repository's current styling setup. Ask only for what changes the result; infer the rest and state it.

2. **Decide how many directions.** One when references or an existing brand settle the direction. Two or three only when it is open. When making several, choose and name the axes they differ on (type pairing, density, color temperature, shape language, motion amount). Without named axes, generations converge on the same defaults.

3. **Write provisional tokens first.** Copy `templates/tokens.css` (or the DTCG `templates/tokens.json`) into the project and fill values for each direction. Every color, size, radius, shadow, and duration in the concept reads a token. No literal values in concept components. This makes approval equal to approving token values.

4. **Build the concept component.** One route or story per direction that a person can click through. Contents are in `references/concept-checklist.md`. Use real product copy, not lorem or mock names. Keep the concept inside the project's normal stack so it can become the first story or visual baseline.

5. **Check before showing.** Render it and look at it at a narrow and a wide width. Run `scripts/contrast.py` on the text/background token pairs and `scripts/copy_check.py` on the concept's text. Confirm every state in the checklist exists. Report what was checked and what was not.

6. **Ask for approval of the visual direction.** Present each direction with: what it optimizes, the axes it differs on, the token values that define it, your recommendation, and what approval unlocks (freezing tokens, DESIGN.md, building screens). Keep preparing work that does not depend on the choice. A partial approval ("direction B, but the density of A") is applied only within its stated scope.

7. **Freeze and record.** Update the token file with the approved values and delete unused directions' token sets. Write `DESIGN.md` from `templates/DESIGN.md`: approval record, decisions, token summary, component rules, copy rules, what is fixed and what remains open. Keep the approved concept as the first story or visual-regression baseline.

8. **Build screens from the frozen system.** New screens use the tokens and existing components only. A needed new token or a change to an approved value is a visual-direction change: propose it with a rendered example.

## UI copy

Product copy states what the user can do, what happened, and what to do next. Leaked authoring language reads as AI output and gives the user nothing:

- rhetorical negation or contrast that rebuts a claim the user never made
- descriptions of the stack, framework, or technique
- stated design intent ("placed here to build trust")
- empty adjectives (intuitive, seamless, powerful)
- placeholder content (TODO, lorem, mock names)

Status negatives that report a real state ("Not saved. Try again.") are fine. Keep all user-facing strings in message files when the project allows it, and run:

```sh
python3 scripts/copy_check.py path/to/messages/ko.json path/to/rendered-text.txt
python3 scripts/copy_check.py --selftest
```

`copy_check.py` reads JSON string values, plain text, Markdown, and HTML text. It does not parse JSX or TSX source; scan the message files or the rendered page text instead. Add project-specific allowed phrases with `--allow FILE` and drop the technology category with `--skip tech` for developer-facing products.

## Guardrails for the project

Mechanical checks (layer boundaries, token-only values, no hardcoded JSX strings, copy check in CI, unused and duplicate code, visual regression) belong to the project, not to this skill. Adding them is a project decision. Use `references/project-guardrails.md` to propose them with scope and a baseline, then install only what the user approves.

## Files

| Path | Use |
| --- | --- |
| `references/concept-checklist.md` | What the concept contains, how to present it |
| `references/project-guardrails.md` | Proposal template for project checks |
| `templates/DESIGN.md` | Project design record after approval |
| `templates/tokens.css`, `templates/tokens.json` | Provisional token structure (CSS variables or DTCG 2025.10) |
| `scripts/copy_check.py` | Leaked authoring-language check, stdlib only |
| `scripts/contrast.py` | WCAG contrast ratio for color pairs or token pairs, stdlib only |
