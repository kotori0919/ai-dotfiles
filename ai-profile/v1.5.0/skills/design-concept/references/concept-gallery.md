# Concept gallery inside a shipped app

For step 4 when the project already runs: the concept lives as a route in the real app so it becomes the first story, and needs three things that a standalone page does not.

## The shell will hide your route

A route added under an existing root layout inherits the app's gates. A boot gate, an auth gate or a first-run sequence renders its own screen **instead of** your children, so a headless capture shows the gate and every measurement you take is of the gate, not the gallery. Symptom: selector count zero, page height exactly the viewport height, no console error.

- Give the route an explicit allow-list entry in the gate (a path regex beside the existing sign-in bypass). It renders no account data, so it does not belong behind a boot sequence.
- Before reading any measurement, assert your own root exists: `await page.waitForFunction(() => document.querySelectorAll('.gallery-root').length > 0)`. A zero count is a gate, never a layout bug.

## The shell locks the document

Game and app shells set `html, body { overflow: hidden; height: 100% }` so the canvas owns the frame. A document-shaped gallery is then clipped: `scrollHeight` equals `innerHeight` and everything below the fold is unreachable and missing from `fullPage` screenshots.

```css
html:has(.gallery-root),
body:has(.gallery-root) {
  overflow: auto;
  height: auto;
}

/* a single document with no navigation to skip */
body:has(.gallery-root) .skip-link {
  display: none;
}
```

Scoped with `:has()` so the shell keeps its lock on every other route.

## Token blocks the linter accepts

Hallmark's `sloplint` recognises a token block only when the selector is `:root`, `html`, or `[data-theme]` / `[data-mode]` / `[data-scheme]`. A custom name such as `[data-dir="a"]` is reported as a colour literal on every line, and a selector list such as `:root, [data-theme="a"]` is not parsed at all. Write one `:root` block for the default direction and one `[data-theme="b"]` block for the override; leave the direction label off the default.

## Specimens that survive the copy and markup rules

- **Sample first, spec after.** A small label placed above a specimen heading is read as an eyebrow (Floor 9) and fails. Put the sample at the top of the row and the spec values underneath as a caption in the mono/number face, separated by a hairline — that is a spec sheet, not a decorated heading.
- **Meta strings split into columns.** `128bpm · 6레인 · 0.29` is a middle-dot meta string (Floor 10). Use separate spans, or let a grid do the separation.
- **Labels in the body face.** A tracked or capitalised micro-label fails; sentence case, untracked, body face, one step smaller.

## Loading states read as broken buttons

Hiding a label with `color: transparent` and swapping in a spinner produces a button that a reviewer, and a user, reads as empty or disabled. Keep the label visible, place the spinner to its left with `padding-left`, and set `aria-busy`. On an accent fill, the spinner ring is the on-accent token, not the lane colour.

## Repaint a fill only with its foreground

Pinning or restyling a control and giving it a new background drops the paired text colour. A navy label on a dark surface measures 1.18:1 and reads as disabled; the same label on the accent fill is 7.8:1. Change fill and foreground tokens in the same rule, then measure with `scripts/contrast.py --pair` rather than judging from a screenshot.

## The decisive moment belongs in the gallery

For a game or an editor, the specimen that decides the system is the busiest real frame, not the component list: the note crossing the judgment line while the judgment word is drawn over it. Reproduce it in CSS so its proportions are readable from tokens and it survives without the renderer:

```css
.playfield { container-type: size; aspect-ratio: 16 / 11; }
.note { height: calc(100cqw / 6 * 0.29); }   /* 6 lanes, 0.29 of the lane pitch */
.judge-line { top: 76%; }
```

Container query units let the note height derive from the lane pitch, so the specimen keeps the silhouette at any width — the same rule the renderer uses.

## Standalone draft switchers

When a concept-only comparison lives outside the app, add an explicit `.variant[hidden] { display: none; }` (use the actual variant selector). Author `display: grid` or `flex` can override the browser's default `[hidden]` rule, making inactive variants consume space even when the switcher state is correct. Assert exactly one rendered variant and measure the visible primary action before capturing.

## Compare composition before styling

When the brief asks for genuinely different directions, sketch each core screen around a different primary action or spatial arrangement before sharing a component tree. Compare the sketches in grayscale at the same viewport: the focal point, reading order or selection gesture should distinguish them without the palette. If they still read as the same screen, change the structure before polishing; shared tokens and branding need not imply shared chrome.

When the user names reference games and orientations by platform, inspect an actual frame of the same task for each reference before drawing variants. Preserve the platform's browsing flow and control placement; vary the composition inside those constraints. Marketing art, gameplay footage, and screenshots of a different mode do not establish the target screen's layout.

## Capture and review loop

1. Render at 1440 and 375, screenshot the page and one crop per direction: `(await page.$('[data-theme="b"]')).screenshot({ path })`.
2. Assert no horizontal overflow (`scrollWidth - innerWidth === 0`) at both widths.
3. Prove the direction switch applied by reading computed values per direction, not by eye: `getComputedStyle(el).fontFamily`, `borderRadius`, `minHeight` on the same component selector under each theme.
4. Dump `document.body.innerText` to a file and run `scripts/copy_check.py` on it; run `sloplint` on the CSS and TSX.
5. Have a vision model read the crops, one image per direction plus the decisive specimen at native size. Treat every finding as a hypothesis: it reports intentional specimen states (a loading button, an offscreen skip link, a fixed element placed by a full-page capture) as defects. Confirm each against a measurement or the rule that produced it before changing anything.
