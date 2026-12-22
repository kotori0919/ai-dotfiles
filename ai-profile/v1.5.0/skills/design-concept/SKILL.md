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
| Critique, polish, or fix an existing screen | Routing table below; for "keep this look, remove the generated feel" go to the mood-preserving de-AI pass |

## Bundled design skills and when to use each

| Step or need | Skill | Notes |
| --- | --- | --- |
| Propose directions, token plan, copy voice | `frontend-design` (Anthropic) | Its two-pass plan (token system, then review against the brief) is the source for each concept direction |
| Product context file, shaping a surface, critique, audit, polish, clarify copy, harden states, onboarding and empty states, typeset, layout, animate | `impeccable` | Use one named command at a time. Its DESIGN.md follows the same spec as this skill. Its `document` command can write DESIGN.md from frozen tokens |
| Design rules, a scored gate and rendered evidence for a screen already built | `styleseed` (bundled on OMP) | Read one workflow only. Its score does not replace the approved DESIGN.md or the user's acceptance. Its update preflight can use the network; skip it unless the user asks to update |
| A new page that must look made rather than generated, or a named `redesign` | `hallmark` | New builds, or `redesign <path>` when the user names it. On an existing design, naming Hallmark without `redesign` means apply its Floor as a checklist inside the project's own system, never run its restyle flow |
| Art direction, reference images and a browser check, when `design-taste-frontend` is installed | `design-taste-frontend` | Not bundled by this profile. Use it for reference-led look-and-feel only; the approved tokens still decide values |
| Look at the running UI: screenshots, interactions, console | `webapp-testing` (Anthropic) | Needs Python Playwright in the project environment; installing it is a project decision |
| Copy and contrast checks | this skill's `scripts/` | Standard library only |

Impeccable's launcher downloads its engine binary from the project's GitHub releases on first run. That download is a new installation: if the engine is not already present, ask once before letting it run. If the user declines or the download fails, follow Impeccable's own "Launcher unavailable" path and read PRODUCT.md and DESIGN.md directly. Impeccable's design hook stays off unless the user turns it on.

When two skills disagree, the user's brief and the approved DESIGN.md win, then this profile, then a skill's house taste. No skill's score replaces the user's judgment.

## Procedure

1. **Gather the brief.** Audience, the core task the UI serves, platform, existing assets and brand colors. Turn a vague brief into two or three mood adjectives plus concrete form words: material, color temperature, corner shape, density. "Calm and warm, earthy colors, rounded corners" steers; "make it pretty" does not. Named fonts and colors beat descriptions. Record product context in PRODUCT.md (Impeccable's `init` writes it when installed). Ask only for what changes the result.

   **For exact reproduction, establish the baseline before choosing tokens.** Open the specified frame or artifact and verify the intended screen and state actually rendered. A page title, canvas, cover, or loaded component thumbnail is not the target frame; distinguish displayed thumbnail size, image pixel size, and logical frame dimensions. If access is blocked, ask for a viewable original or, for static comparison, native-size exports of the required frames and states. Keep related kits and previews as secondary evidence; substituting one changes the brief. Compare the running UI against the baseline at matched viewport, scale, theme, content, and state. A still image supports only what is visible in it; leave hidden states, motion, and unobserved design values unverified rather than inventing them or claiming a match.

2. **Decide how many directions.** One when references or an existing brand settle the direction. Two or three only when it is open, differing on named axes (type pairing, density, color temperature, shape language, motion amount). Without named axes, generations converge on the same defaults. Use frontend-design's plan-then-review pass for each direction.

3. **Write provisional tokens first.** Copy `templates/tokens.css` (or the DTCG `templates/tokens.json`) into the project and fill values for each direction. Every color, size, radius, shadow, and duration in the concept reads a token. Approval then equals approving token values.

4. **Build the concept component.** One clickable route or story per direction. Contents are in `references/concept-checklist.md`. Use real product copy, not lorem or mock names, so wrapping lines and awkward button labels show up now. Keep it inside the project's stack so it can become the first story or visual baseline. Inside an already-running app the shell interferes: a boot or auth gate renders instead of your route, and the shell's `html, body { overflow: hidden }` clips a document-shaped gallery. `references/concept-gallery.md` has the gate allow-list, the `:has()` scroll restore, the token-block selectors the Hallmark linter accepts, and the specimen layout that passes the copy rules.

5. **Check before showing.** Render it at a narrow and a wide width and look (webapp-testing or the harness browser). If Playwright is not installed, use the harness's built-in browser or a browser tool the user already approved; if none exists, run only the static checks below and report the render as not checked rather than installing Playwright. Run `scripts/contrast.py` on text/background token pairs and `scripts/copy_check.py` on the concept text. Confirm every checklist state exists. Report what was checked and what was not. A second model reading the captures is useful and fallible: it reports intentional specimen states (an empty-looking loading button, an offscreen skip link, a fixed element placed by a full-page capture) as defects, so confirm each finding against a measurement before changing anything.

6. **Ask for approval of the visual direction.** For each direction: what it optimizes, its axes, its defining token values, your recommendation, and what approval unlocks. Keep preparing work that does not depend on the choice. A partial approval ("B, with A's density") applies only within its stated scope.

7. **Freeze and record.** Update tokens with approved values and delete unused direction sets. Write `DESIGN.md` from `templates/DESIGN.md`, which follows the DESIGN.md spec (YAML token frontmatter plus up to eight sections in fixed order); Impeccable's `document` can generate it from the frozen tokens. Record the approval, copy rules, and open items in `design/decisions.md` from `templates/decisions.md`, kept separate so a tool that regenerates DESIGN.md does not erase them. Keep the approved concept as the first story or visual baseline. Commit.

8. **Build screens one section at a time.** First screen, feature list, pricing table, and so on: build one, show it, adjust, then move on. Sections may carry different moods within the frozen system. Decide empty, loading, error, and signed-in versus signed-out variants while building each screen. Commit each accepted state so experiments can return to it. A needed new token or a change to an approved value is a visual-direction change: propose it with a rendered example.

## Change requests

Read each change request as three parts: what changes, where, and what must not change. Example: "make the booking button larger and orange (what), only in the top section of the first screen (where), keep the rest of the screen and the fonts as they are (must not change)." When the third part is missing, everything outside the named target stays. Confirm the three parts in one line before a broad or ambiguous edit.

For AI assistance inside a document editor, turn the reference into an interaction before choosing a look. If the assistant is meant to write on the user's page, keep question entry in the editor and anchor the answer to that page in a separate, non-destructive layer that follows zoom and scroll. A handwriting font in a popup changes the appearance, not the interaction. Keep Back visibly labelled with its destination (e.g. `‹ 문서함`); test the label as rendered, not just its tooltip or accessibility name.

Any tutor activity where the student writes or fills something in (review problem, step blank, answer) goes on the paper: a movable card overlaid on the canvas (`Stack`/`Positioned` over the platform view, so the paper rect never moves), with the blank rendered inline inside the expression (`1/3 = [ ] /6`), and only a one-line entry point left in the toolbar. If adding a strip shifts the paper, overlay on the canvas; do not squeeze the activity into the toolbar. Give a card's close button its own hit area beside the drag handle, not under it, or the handle swallows the tap. Assert in widget tests that the card rect lies inside the paper rect and the blank sits between the expression's left and right parts.

When the user questions a design choice ("why is X in the narrow bar?"), answer the why in one line and then make the implied fix in the same turn; asking permission to do what the complaint already asks for is treated as an incomplete turn.

Standing preference of this user for product UI: minimal text, operable by anyone from icons and placement alone, and native to the target platform. On iPad that means iPadOS conventions, not Material. Before reporting a screen done, audit it for Material convergence and fix it at the source: tonal filled selection tile plus underline bar (use a tinted glyph on a faint plate), Material glyphs such as `edit`/`auto_fix`/`border_color` (use SF-style `CupertinoIcons`), a check mark inside the selected swatch (use a ring around it), count badges in pills (plain number), Material `TextButton`/`InkResponse` ripples (use `CupertinoButton`/`GestureDetector`), and Google's dark palette (`#202124`, `#8ab4f8`-like blues; use iPadOS system dark `#1c1c1e`/`#2c2c2e`/`#0a84ff`). Change the palette with one hex→hex mapping applied across the native app, the web views it embeds and any native web-view background, so every surface stays in one family. An embedded auth or web surface must use the app chrome's colours and keep only the input, the primary action as an arrow, and what the next step needs (for an email code: the sent-to address, the code boxes, resend); drop titles, subtitles, footers and explanatory lines; see `references/embedded-auth-surfaces.md`. Tests that located selection by a decoration (an image inside a swatch) must switch to semantic state (`isSelected`, semantics flags) when the decoration changes. Widget-by-widget replacements (dialogs, menus, snackbar, sliders, text fields), the iOS ink palette, drawing missing glyphs such as the eraser, and the test finder changes are in `references/ipados-native-ui.md`.

For an interactive learning tutor, make the learning loop one tap per step: mode icons in the ask strip (explain, hint, check, similar problem) where every mode except explain sends with an implied question, and after an answer a follow-up row on the same page (next hint, check what was just written, similar problem, ask again, close). Carry the mode to the model as a field and append only that mode's rules to the system prompt; state in each addendum that it overrides the base answer rules, because a base rule like "point out the error, then show the corrected solution" otherwise leaks into hint and practice answers. Require a single verdict word for check mode. Validate each mode against the real model on a deliberately wrong worked solution and read the replies (answer hidden in hint, first wrong line only in check, problem only in practice); unit tests prove the plumbing, not the answer shape. Reject unknown modes at every boundary (native payload builder, web bridge, server). Record the mode tag in the saved thread so the next hint can escalate. The implied question sent when the typed field is empty must tell the model to answer a question handwritten inside the selection and only otherwise explain (e.g. "고른 부분에 적힌 질문이 있으면 답하고, 없으면 설명해 주세요."); a bare "explain this part" overrides the handwritten question even though the image carries it. Verify with the real model on a synthetic page whose question is written in a bundled handwriting font (e.g. NanumPen) with the typed field empty. Check documented pen gestures (such as writing `?` to ask) against the code before describing them to the user; the state card can describe behavior the current code no longer has. For a one-off live call to an unexported model function, copy the server file beside the original (its relative `require`s must resolve) with one appended `module.exports.__fn = fn` line, load the key from the service's env file into that process only without echoing it, run a `node --test` probe, then delete the copy and confirm `git status` is clean of it.

For handwritten tutor answers, keep the model reply unchanged. At display time, distinguish formatting delimiters from literal punctuation; keep Korean prose in the selected character pack’s hand and reveal whole glyphs, not detached contours. Use a separate handwriting face with verified math glyphs. Stack numerator and denominator across a fraction bar, center sum and limit conditions, and respect the integral’s specified bound placement. A font swap alone cannot do this: pass the original grouped formula to layout, not its linear accessibility text. See `references/korean-typography.md` for font selection and a same-answer visual check.

For a speaking tutor, show the decisive moment: submit a question through the editor, observe new writing while the answer is audible, then submit a different question before the first finishes. Check that the old ink stops advancing, its audio stops, and the new answer belongs to the new question. One completed answer demonstrates neither interruption nor full-duplex input; keep typed replacement and microphone barge-in as separate checks.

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

## Mood-preserving de-AI pass (existing screens)

When the brief is to remove the generated look but keep the decided one, the palette, type direction, spacing scale, radii, shadows, and layout are frozen. Copy and detail change; a new color, font, radius, or shadow is a visual-direction change and needs the step 8 proposal.

Naming Hallmark for this pass does not authorize its redesign flow: keep the project's own system and use its Floor as the checklist for copy and detail.

Order, cheapest correction first:

1. **Delete the meta chrome before rewriting sentences.** A decorated label above every heading, dot-joined metadata lines, and formal status prose are the strongest generated look, and removing them costs nothing. The heading already carries the hierarchy.
2. **Say the thing and the next action.** Cut rhetorical negation, stated design intent, reassurances that answer a doubt nobody had, and internal roadmap or stack detail ("the next phase connects…", file paths, engine names).
3. **One register per surface.** Student- or player-facing screens take the casual register and operator or review screens the formal one; do not switch inside a single screen.
4. **Replace exposed identifiers with the screen's words** (a runtime enum, a mode slug, a generator name) and format counts with the locale separator.
5. **Audit the mechanical tells:** one-sided 4–6px accent borders, accent borders on rounded cards, `transition: all`, text below 11px, list rows whose height changes when a conditional line is absent, and unstyled browser surfaces (`::selection`, `caret-color`, `scrollbar-color`).
6. **Verify in the order the compiler can check:** typecheck, tests, build, then rendered evidence at the target viewport. `references/de-ai-pass.md` holds the tell table, the browser audit, and the gated-screen trick.

Pitfalls:

- Removing a conditional label shrinks its rows. Give the row a `min-height`; do not re-add filler text to hold the height.
- A patch that rewrites a CSS rule must carry the whole original rule. Replacing a base rule with only its `:hover` form deletes the base declarations, and no linter catches it — read the returned diff.
- Long JS audits pasted inline into a browser tool call are where syntax slips in. Write the audit to a `.js` file so it gets checked, then evaluate the file's contents.
- A green test run before the last CSS edit is not evidence. Re-run typecheck, tests, and build after the final change.

## Guardrails for the project

Mechanical checks (layer boundaries, token-only values, no hardcoded JSX strings, copy check in CI, unused and duplicate code, visual regression) belong to the project. Adding them is a project decision. Use `references/project-guardrails.md` to propose them with scope and a baseline.

## Files

| Path | Use |
| --- | --- |
| `references/concept-checklist.md` | What the concept contains, how to present it |
| `references/concept-gallery.md` | Building the concept route inside a shipped app: gates, viewport lock, token blocks the linter accepts, decisive-moment specimens, capture and review loop |
| `references/de-ai-pass.md` | Tell table, rendered audit, and copy rules for polishing an approved design |
| `references/ipados-native-ui.md` | Flutter on iPad: Material→iPadOS widget map, palette, custom glyphs, test finder changes |
| `references/embedded-auth-surfaces.md` | Hosted sign-in inside a native app: theming to the app chrome, minimal copy, Clerk v6 vanilla quirks, WKWebView bridge origin check |
| `references/project-guardrails.md` | Proposal template for project checks |
| `templates/DESIGN.md` | Design system record in the DESIGN.md spec format |
| `templates/decisions.md` | Approval record, copy rules, open items |
| `templates/tokens.css`, `templates/tokens.json` | Provisional token structure (CSS variables or DTCG 2025.10) |
| `scripts/copy_check.py` | Leaked authoring-language check, stdlib only |
| `scripts/capture-gallery.mjs` | Page shot plus one crop per theme at 1440 and 375, overflow assertion, rendered-text dump |
| `scripts/contrast.py` | WCAG contrast ratio for color pairs or token pairs, stdlib only |

Sources for the procedure: Anthropic, "Improving frontend design through Skills" (2025-11-12); aiapp.help, "바이브코딩 앱 화면 디자인" (2026-10-24, mood adjectives, named colors and fonts, real copy, section-by-section edits with what/where/keep); DESIGN.md format spec (google-labs-code/design.md, alpha).
