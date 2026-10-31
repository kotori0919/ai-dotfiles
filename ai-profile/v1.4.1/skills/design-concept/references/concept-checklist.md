# Concept checklist

## Contents of one direction

The concept shows the surfaces the product will repeat. A landing hero alone cannot be judged for a product UI.

- [ ] Type scale in use: display or page title, section heading, body, caption, numerals in a data context
- [ ] Korean copy: real Hangul/Latin/digit mixed lines rendered at a narrow and a wide width, with the Hangul face, fallback stack, loading method and `word-break` choice recorded (see `references/korean-typography.md`)
- [ ] Color roles in use: background, surface, text, muted text, border, accent, danger, success
- [ ] Buttons: primary, secondary, quiet; default, hover, focus-visible, disabled, loading
- [ ] Inputs: label, value, placeholder hint, helper text, error with recovery message, disabled
- [ ] A list or table with realistic row count and long values
- [ ] A card or panel
- [ ] Navigation the product will actually use (sidebar, top bar, or tabs)
- [ ] Empty, loading, and error states for one data view
- [ ] Signed-in and signed-out variants of the header or navigation when the product has accounts
- [ ] One core screen of the product composed from the above, with real copy
- [ ] Dark mode when the product needs it
- [ ] Motion only where it will be used, with its duration and easing tokens

Use real product nouns, numbers, and messages. Lorem ipsum and mock names hide copy problems and make density impossible to judge.

## Several directions

Make directions differ on axes that are named before generation:

| Axis | Example poles |
| --- | --- |
| Type pairing | serif display with sans body / single grotesk / mono accents |
| Density | spacious / compact data-dense |
| Color temperature | warm neutrals / cool neutrals / high-contrast monochrome with one accent |
| Shape language | sharp, 0-2px radii / soft, large radii |
| Motion amount | static / one orchestrated entrance |

Directions that differ only in accent hue are one direction.

## Before showing

- [ ] Rendered at a narrow (about 375px) and a wide (about 1440px) width and looked at
- [ ] Text/background token pairs pass WCAG AA: 4.5:1 for body text, 3:1 for large text and UI boundaries (`scripts/contrast.py`)
- [ ] Focus is visible on every interactive element
- [ ] `scripts/copy_check.py` run on the concept text, findings fixed or explained
- [ ] No literal color, size, or duration values in concept components
- [ ] Every item above is present, or its absence is stated

## Presenting for approval

For each direction state:

1. What it optimizes (for example, scanning dense records quickly)
2. The axes it differs on
3. The token values that define it (fonts, base size and ratio, key colors, radius, spacing unit)
4. Your recommendation and why
5. What approval unlocks: frozen tokens, DESIGN.md, screens built from them

Ask about the specific open choice. Do not ask for blanket approval of details the direction already covers.
