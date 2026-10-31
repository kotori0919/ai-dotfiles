---
name: design-concept
description: Entry point for frontend visual work in this profile. Use before building screens for a new product UI, a redesign, or a changed visual direction, and to decide which bundled design skill to use (frontend-design, impeccable, webapp-testing, styleseed). Builds an interactive concept on provisional tokens, gets approval of the visual direction, then freezes tokens and DESIGN.md and builds screens section by section. Also runs UI copy checks. Not for small additions inside an approved design system.
---

# Design concept before screens

Part of the personal AI profile (ai-profile-kit). The profile core governs authority, approval, Ponytail scope, and reporting. This skill is the frontend procedure and the router to the other bundled design skills. Read only the sections the task needs.

## When this applies

| Situation | Action |
| --- | --- |
| New product UI, no design system | Full procedure |
| Redesign or changed visual direction | Full procedure, scoped to what changes |
| Repository already has tokens and components | Skip the concept. Read them into DESIGN.md (step 7) |
| New screen inside approved tokens | No concept. Build sections with existing tokens and components (step 8) |
| Critique, polish, or fix an existing screen | Go straight to the matching row of the routing table |

## Bundled design skills and when to use each

| Step or need | Skill | Notes |
| --- | --- | --- |
| Propose directions, token plan, copy voice | `frontend-design` (Anthropic) | Its two-pass plan (token system, then review against the brief) is the source for each concept direction |
| Product context file, shaping a surface, critique, audit, polish, clarify copy, harden states, onboarding and empty states, typeset, layout, animate | `impeccable` | Use one named command at a time. Its DESIGN.md follows the same spec as this skill. Its `document` command can write DESIGN.md from frozen tokens |
| Design rules, a scored gate and rendered evidence for a screen already built | `styleseed` (bundled on OMP) | Read one workflow only. Its score does not replace the approved DESIGN.md or the user's acceptance. Its update preflight can use the network; skip it unless the user asks to update |
| Art direction, reference images and a browser check, when `design-taste-frontend` is installed | `design-taste-frontend` | Not bundled by this profile. Use it for reference-led look-and-feel only; the approved tokens still decide values |
| Look at the running UI: screenshots, interactions, console | `webapp-testing` (Anthropic) | Needs Python Playwright in the project environment; installing it is a project decision |
| Copy and contrast checks | this skill's `scripts/` | Standard library only |

Impeccable's launcher downloads its engine binary from the project's GitHub releases on first run. That download is a new installation: if the engine is not already present, ask once before letting it run. If the user declines or the download fails, follow Impeccable's own "Launcher unavailable" path and read PRODUCT.md and DESIGN.md directly. Impeccable's design hook stays off unless the user turns it on.

When two skills disagree, the user's brief and the approved DESIGN.md win, then this profile, then a skill's house taste. No skill's score replaces the user's judgment.

## Procedure

1. **Gather the brief.** Audience, the core task the UI serves, platform, existing assets and brand colors. Turn a vague brief into two or three mood adjectives plus concrete form words: material, color temperature, corner shape, density. "Calm and warm, earthy colors, rounded corners" steers; "make it pretty" does not. Named fonts and colors beat descriptions. Record product context in PRODUCT.md (Impeccable's `init` writes it when installed). Ask only for what changes the result.

2. **Decide how many directions.** One when references or an existing brand settle the direction. Two or three only when it is open, differing on named axes (type pairing, density, color temperature, shape language, motion amount). Without named axes, generations converge on the same defaults. Use frontend-design's plan-then-review pass for each direction.

3. **Write provisional tokens first.** Copy `templates/tokens.css` (or the DTCG `templates/tokens.json`) into the project and fill values for each direction. Every color, size, radius, shadow, and duration in the concept reads a token. Approval then equals approving token values.

4. **Build the concept component.** One clickable route or story per direction. Contents are in `references/concept-checklist.md`. Use real product copy, not lorem or mock names, so wrapping lines and awkward button labels show up now. Keep it inside the project's stack so it can become the first story or visual baseline.

5. **Check before showing.** Render it at a narrow and a wide width and look (webapp-testing or the harness browser). If Playwright is not installed, use the harness's built-in browser or a browser tool the user already approved; if none exists, run only the static checks below and report the render as not checked rather than installing Playwright. Run `scripts/contrast.py` on text/background token pairs and `scripts/copy_check.py` on the concept text. Confirm every checklist state exists. Report what was checked and what was not.

6. **Ask for approval of the visual direction.** For each direction: what it optimizes, its axes, its defining token values, your recommendation, and what approval unlocks. Keep preparing work that does not depend on the choice. A partial approval ("B, with A's density") applies only within its stated scope.

7. **Freeze and record.** Update tokens with approved values and delete unused direction sets. Write `DESIGN.md` from `templates/DESIGN.md`, which follows the DESIGN.md spec (YAML token frontmatter plus up to eight sections in fixed order); Impeccable's `document` can generate it from the frozen tokens. Record the approval, copy rules, and open items in `design/decisions.md` from `templates/decisions.md`, kept separate so a tool that regenerates DESIGN.md does not erase them. Keep the approved concept as the first story or visual baseline. Commit.

8. **Build screens one section at a time.** First screen, feature list, pricing table, and so on: build one, show it, adjust, then move on. Sections may carry different moods within the frozen system. Decide empty, loading, error, and signed-in versus signed-out variants while building each screen. Commit each accepted state so experiments can return to it. A needed new token or a change to an approved value is a visual-direction change: propose it with a rendered example.

## Change requests

Read each change request as three parts: what changes, where, and what must not change. Example: "make the booking button larger and orange (what), only in the top section of the first screen (where), keep the rest of the screen and the fonts as they are (must not change)." When the third part is missing, everything outside the named target stays. Confirm the three parts in one line before a broad or ambiguous edit.

## Ponytail inside design work

The profile's Ponytail scope applies: the approved direction, its states, motion it calls for, and accessibility are the requested result. Inside it, reuse a house component or token first, then a native element styled to the direction, then new code. A bare native widget that breaks the approved look is not the smaller complete change. Ponytail still removes speculative props, wrappers, and options nobody asked for.

## UI copy

Product copy states what the user can do, what happened, and what to do next. Leaked authoring language reads as AI output and tells the user nothing:

- rhetorical negation or contrast that rebuts a claim the user never made
- descriptions of the stack, framework, or technique
- stated design intent ("placed here to build trust")
- empty adjectives (intuitive, seamless, powerful)
- placeholder content (TODO, lorem, mock names)

Status negatives that report a real state ("Not saved. Try again.") are fine. Keep user-facing strings in message files when the project allows it, and run:

```sh
python3 scripts/copy_check.py path/to/messages/ko.json path/to/rendered-text.txt
python3 scripts/copy_check.py --selftest
```

`copy_check.py` reads JSON string values, plain text, Markdown, and HTML text. It does not parse JSX or TSX source; scan message files or rendered page text. Add allowed phrases with `--allow FILE`; drop the technology category with `--skip tech` for developer-facing products.

## Guardrails for the project

Mechanical checks (layer boundaries, token-only values, no hardcoded JSX strings, copy check in CI, unused and duplicate code, visual regression) belong to the project. Adding them is a project decision. Use `references/project-guardrails.md` to propose them with scope and a baseline.

## Files

| Path | Use |
| --- | --- |
| `references/concept-checklist.md` | What the concept contains, how to present it |
| `references/project-guardrails.md` | Proposal template for project checks |
| `templates/DESIGN.md` | Design system record in the DESIGN.md spec format |
| `templates/decisions.md` | Approval record, copy rules, open items |
| `templates/tokens.css`, `templates/tokens.json` | Provisional token structure (CSS variables or DTCG 2025.10) |
| `scripts/copy_check.py` | Leaked authoring-language check, stdlib only |
| `scripts/contrast.py` | WCAG contrast ratio for color pairs or token pairs, stdlib only |

Sources for the procedure: Anthropic, "Improving frontend design through Skills" (2025-11-12); aiapp.help, "바이브코딩 앱 화면 디자인" (2026-10-24, mood adjectives, named colors and fonts, real copy, section-by-section edits with what/where/keep); DESIGN.md format spec (google-labs-code/design.md, alpha).
