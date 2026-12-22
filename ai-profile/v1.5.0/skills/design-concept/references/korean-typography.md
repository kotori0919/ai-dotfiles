# Korean (Hangul) typography for UI

Read when the product shows Korean text. Source tags: **[klreq]** = W3C Group Note "Requirements for Hangul Text Layout and Typography" (draft of 21 March 2026), **[MDN]** = MDN Web Docs, **[font repo]** = the font's own repository or license file, **[practice]** = working default, not a standard: tune it by rendering real copy.

The user has not set a default Korean or Latin typeface. Until they do, record the chosen pair in the project's DESIGN.md Typography section and treat the pair as that project's decision.

## 1. Choose a typeface that has Hangul

- Hangul Syllables are U+AC00–U+D7A3, 11,172 precomposed characters [klreq]. A font without them falls back to the OS default Korean font, so a Latin-only display face makes mixed text look unrelated.
- Horizontal mixed text uses Hangul syllables with proportional-width Latin and fixed- or proportional-width numerals [klreq]. Pick one family that covers all three, or pair a Latin face with a Hangul face.
- When pairing, render real mixed copy (product nouns, numbers, Latin brand names) and compare x-height, stroke weight, and apparent size at body size and heading size. Adjust with `size-adjust` on the `@font-face` of the fallback if one looks smaller [practice]. Do not judge from a Latin-only specimen.
- Write the full stack: Latin face, then Hangul face, then system Korean fonts, then the generic family. Example: `font-family: "Pretendard Variable", Pretendard, -apple-system, BlinkMacSystemFont, system-ui, "Apple SD Gothic Neo", "Noto Sans KR", "Malgun Gothic", sans-serif;` (the Pretendard README publishes a stack of this shape [font repo]).

## 2. Candidate typefaces (verified 2026-10-31)

All four are under the SIL Open Font License 1.1 [font repo]. Each license file names a Reserved Font Name. Clause 3 of the OFL says a Modified Version may not use the Reserved Font Name without written permission, and a subset you build yourself is a modification. Read the license file before shipping your own subset, and rename the subset if the license requires it.

| Typeface | Source | Weights and files | Notes |
| --- | --- | --- | --- |
| Pretendard | github.com/orioncactus/pretendard | 9 static weights, variable font (`"Pretendard Variable"`), dynamic-subset CSS | README says it is built from Inter, Source Han Sans (Korean) and M PLUS 1p, so Latin and Hangul come from one family |
| SUIT | github.com/sun-typeface/SUIT | Static and variable TTF/WOFF2 releases | README states OFL |
| Noto Sans KR | github.com/google/fonts `ofl/notosanskr` | Variable `wght` 100–900 (METADATA.pb) | Reserved Font Name in the license file is "Source" |
| IBM Plex Sans KR | github.com/google/fonts `ofl/ibmplexsanskr` | Static 100–700, seven weights (METADATA.pb) | Pairs with IBM Plex Sans / Mono for Latin |

## 3. Loading cost

Full-coverage Hangul fonts are large because of the 11,172 syllables. Measure the real file sizes of what you ship; do not assume.

- Load only the weights the design uses. A variable font replaces several static files when it covers several weights.
- Split by range with `unicode-range` so the browser fetches a file only when the page uses characters in it [MDN]. Pretendard's dynamic-subset CSS does this for you [font repo].
- Set `font-display: swap` (or `optional` for non-critical text) so text shows in the fallback while the font loads [MDN].
- Impeccable asks for self-hosted fonts. Keep that for the Latin face and for any Hangul face small enough to ship. For a full Hangul family, decide per project and record it in DESIGN.md: self-host a subset or variable build (check the license note above), or use the vendor's published CDN subset CSS and accept the third-party request. Do not silently choose either.

## 4. Line breaking and width

- Korean text separates words with spaces, and line breaking may be on a character or a word basis, chosen per paragraph [klreq 7.1.1].
- For running prose use `word-break: keep-all` so lines break at spaces and words stay whole [MDN]. Add `overflow-wrap: anywhere` (or `break-word`) so a long URL or identifier cannot overflow [MDN].
- In narrow containers (buttons, table cells, cards under about 12em) `keep-all` can leave very ragged lines or force overflow. Check those at the narrowest supported width with real strings; switch that component to the default breaking if it looks worse [practice].
- Do not insert manual spaces between Hangul and Latin or digits. The default inter-character spacing between Hangul and numerals or Latin is zero [klreq 7.3.2 issue note].

## 5. Line height and measure

- The note lists four ways to define line spacing (proportional to character size, fixed value, added space, minimum) and gives no number [klreq 7.4.1].
- Start body text near `line-height: 1.6` and headings near 1.3, then adjust by looking at a full paragraph at the shipped size [practice]. Dense Hangul blocks usually need more line height than the same Latin text; confirm in the render.
- Keep body measure to a comfortable line, roughly 30–45 Hangul characters per line in a single column [practice]. Check the longest realistic paragraph, not lorem ipsum.

## 6. Emphasis

- The klreq draft marks its sections on emphasis and on italics as unfinished, so there is no normative rule to cite.
- Avoid synthetic italic (browser-slanted) Hangul [practice]. Emphasize with weight, color, or a mark. `text-emphasis` draws a mark above or beside characters and is available in CSS; check it renders in the target browsers before relying on it [MDN].
- Make sure the chosen face has the bold weight you use for emphasis; a missing weight is synthesized by the browser and looks heavier and blurrier [practice].

## 7. Numerals

- Use `font-variant-numeric: tabular-nums` where digits align in columns or update in place (prices, counters, tables) [MDN]. The font must have the feature; confirm digits keep equal width in the render.
- Mixed lines such as "3개 항목" should not need extra spacing rules; see section 4.

## 8. Verify before showing

- Render the concept with real Korean copy and at least one line that mixes Hangul, Latin and digits, at a narrow and a wide width.
- Look for: fallback font showing after load, uneven weight between Hangul and Latin, ragged breaks in narrow components, tofu or missing glyphs in rarely used syllables, and layout shift when the font swaps.
- Report which of these you checked and which you could not.

### Handwritten Korean prose with inline mathematics

1. Trace one answer to the surface that actually paints the notebook. Changing a web font or model prompt will not fix a native glyph path. Separate prose slices from delimited expressions at that boundary; keep prices, code, URLs and literal operators intact. Test with both a formatted expression and a counterexample such as `2*3*4`.
2. Check the candidate font file before relying on fallback. With fontTools, inspect `TTFont(path).getBestCmap()` for each character in `Σ∑∫∏limπ∞→√`: `Σ` and `∑` are distinct, and `lim` needs three letters. Mynerve Regular is a redistributable candidate for this set; bundle its OFL with the actual font. In the installed app, check the resolved PostScript name and use `CTFontGetGlyphsForCharacters` on that face directly. A fallback can make a specimen look complete even when the intended hand is missing a symbol.
3. Feed grouped expressions to the typesetter: test a nested fraction, a sum with both bounds, a limit with `x→0`, and an integral with and without `\limits`. In CoreText, reserve the formula’s width, ascent and descent with `CTRunDelegate` and measure the page height after layout; otherwise a correct fraction path can overlap the next line. For unsupported syntax, fall back for the whole expression rather than silently dropping a term. Don’t infer grouping from an ambiguous slash chain.
4. Replay one decoded answer from a synthetic worksheet through both renderers at the same width, size and reveal state. Compare the SHA-256 of the UTF-8 answer, not of its JSON wrapper. Inspect matched crops for literal TeX, complete Hangul strokes, numerator/denominator order, bound placement, and the first line after the tallest formula. Label this as renderer replay. To claim the question-to-answer screen works, submit a new question through the installed editor and inspect that reply on the page; report only the symbols actually visible there.
