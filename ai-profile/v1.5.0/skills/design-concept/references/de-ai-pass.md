# De-AI pass on an approved design

Scope: strings, label presence, borders, sizes below the floor, state styling, number formats. Frozen: palette, type direction, spacing scale, radii, shadows, layout, component structure.

## Copy tells

| Tell | Why it reads as generated | Replacement |
| --- | --- | --- |
| A decorated label above every heading (eyebrow/kicker) | Uniform decoration no editor would add to 35 headings; it restates the heading | Delete it; let the heading carry the hierarchy |
| Dot-joined metadata lines in prose (counts, modes, owners joined by `·`) | Machine assembly of facts into a sentence | A sentence, or a data table when it is really data |
| Formal register on a playful surface | One voice for every surface is a template, not a product | Match the register to who is reading that screen |
| Reassurance that answers an unasked doubt ("no need to type it yourself") | Generated copy explains away a problem the user never had | State what happens, once |
| Internal roadmap, file paths, engine or mode names in the UI | Development artifacts leaking into product copy | Keep them in the docs; the screen says what the user does |
| Raw runtime identifiers (`minigame_giant_dwarf`, `full`) | Enum values are not words | Map to the screen's own label; keep the raw value in a `title` attribute or the payload |
| Unformatted counts (`40982`) | Machine output | `toLocaleString` for any count a person reads |
| Loading/error prose in bureaucratic form | "...is being loaded" | "Reading…", "Building the link…", with the retry action named |

Deleting the meta chrome is worth more than rewriting every sentence; do it first and re-read the screen before touching prose.

## CSS tells

| Tell | Detector name | Replacement |
| --- | --- | --- |
| 4–6px accent on one edge of a card | `side-tab` | Full 2px border in the ink color, or a tinted background |
| Accent border on a rounded card | `border-accent-on-rounded` | Drop one of the two; prefer a boxed tab over an underline under a rule |
| Text below 11px (badges, footnotes, labels) | `tiny-text` (rendered only) | Raise to 11px and let the row grow |
| `transition: all` | — | Name the properties. `transition-property: all` at `0s` is the CSS default, so filter by duration before reporting it as a finding |
| List rows that shrink when a conditional line is absent | — | `min-height` on the row, not filler text |
| Selected row marked with a 4px inset edge | — | 2px `outline` with `outline-offset:-2px` |
| Browser-default selection, caret, scrollbar | — | `::selection`, `caret-color`, `scrollbar-color` in the palette |
| A CTA on the accent background with no hover change | — | Hover to the second accent; the global hover rule already paints other buttons |

Run the bundled detector over the sources first; it is regex-only there, so a clean result is an undercount, not a clean bill:

```sh
impeccable detect apps/web/src
```

URL scanning needs a Chromium binary the environment may not have; when it is unavailable, run the source scan and the rendered audit below instead of skipping verification.

## Rendered audit

Fix the viewport first, then evaluate one audit expression per route. Write it to a `.js` file and evaluate the file's contents; inline one-liners are where syntax slips in.

```python
cdp('Emulation.setDeviceMetricsOverride', width=1600, height=900, deviceScaleFactor=1, mobile=False)
script = open('audit.js').read()
for path in routes:
    goto_url(base + path); wait_for_load(); print(path, js(script))
```

The audit returns: `documentElement.scrollWidth` against the viewport, elements whose box crosses the viewport edge (a parent with `overflow-x: auto` makes that intentional — print the ancestor chain before calling it a bug), text-bearing elements below 11px, real transitions (`transitionProperty === 'all' && duration !== '0s'`), and whether `:focus-visible` and `prefers-reduced-motion` rules exist.

Measure what the copy change moved: a removed label shifts a composition, and a hidden conditional line changes row heights. Compare `getBoundingClientRect()` of the heading, the tallest neighbour, and the footer, and confirm the page still fits the target height.

## Rendering a gated screen

A route behind a ticket or token usually renders its pre-connection UI before the server rejects anything. Check the client's session module for the storage key it reads, seed that key, and reload; the gated screen appears without valid credentials. Clear the key afterwards so later checks see the real state.

## Report

State routes checked, viewport, the detector result before and after, and each measured number (overflow count, sub-11px count, row heights). Say plainly which screens could not be rendered and why; a rendered check of six routes is not a check of seven.
