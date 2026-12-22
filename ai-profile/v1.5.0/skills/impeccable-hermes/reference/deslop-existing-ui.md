# De-slopping an existing UI

Use when the request is "AI 느낌 없애줘", "make this look like a person made it", or "polish it without touching the mood".

## Scope

- The incumbent palette, type, spacing, motion and layout are fixed inputs. Change copy, states and detail only.
- Preserve facts: claims, numbers, legal text, citations, and any string a test asserts. Rewrite chrome and status prose, not substance.
- One pass covers copy + visual detail + state behavior. Only one of the three reads as an incomplete pass.

## Copy tells

- **Eyebrow labels above a title** ("28명 · 하나의 방", "검토 모드 · 서버 연결 없음") — delete; the title already carries the meaning.
- **Middle-dot-joined meta strings** in labels and captions — write a sentence or separate the fields. Keep `·` only as a real separator inside a one-line stat.
- **Bureaucratic progress** ("불러오고 있습니다", "준비하고 있습니다") — name the action: "읽는 중입니다", "만드는 중입니다".
- **Over-explanation of an obvious affordance** ("직접 입력할 필요가 없습니다") — delete the sentence.
- **Runtime identifiers in the UI** (`minigame_giant_dwarf`, `full`, enum values) — map them through one shared label module, fall back to the raw value only when unmapped.
- **Engineering notes in product copy** (roadmaps, "다음 구현 단계에서 연결합니다", file paths the user cannot act on) — delete or move to operator docs.
- **Raw counts** (`40982`) — locale separators (`40,982`), consistently across surfaces.
- **The same status stated three times** (badge, body, aria-label) — keep one and let the others be silent.
- **One register everywhere** — match the surface: player-facing game copy uses the informal polite voice, operator and legal surfaces stay formal. Uniform formal Korean in a playful product is itself a tell.

## Detail tells

- Thick one-sided accent borders (`border-left: 4-6px`) on cards and rows — replace with a full 2px border or a background tint. Detector rule: `side-tab`.
- 4px underline tab bars — a boxed 2px tab or a filled active state instead.
- Text below 11px, including breakpoint downscales that quietly drop labels to 10px — raise the floor to 11px at every breakpoint the product actually ships to.
- Inset 4px accent bars marking a selected list row — a 2px outline or a full background.
- Mixed radius in one view (10px control next to 0px cards), emoji used as an icon, gradients and `backdrop-filter` where the world is flat print.

## Flow audit (the half that gets skipped)

Walk the product's own sequence in each role and at each device class, not a single desktop window.

- Idle/lobby, countdown, paused, stopped and settled each need one sentence saying what is happening and what to do next; "시작 대기" alone is not a state.
- A time-boxed step needs a visible clock; the operator's clock does not help the participant.
- Controls must be reachable without scrolling at the shortest supported viewport, not only at desktop height.
- Exit and other destructive actions get a confirm step, especially on touch devices.
- The end state must not leave disabled controls occupying the screen ahead of the result.
- The operator needs readiness (`n/N`) and the reason a step cannot advance, phrased with the count.
- Keyboard hints, hover-only states and operator navigation do not belong on a participant device.

## Verification

- `impeccable detect <src>` for the static rules it can see; it reports an undercount without a parsed page, so state that limitation rather than claiming a clean bill.
- Then measure the rendered app per device class (see `webapp-testing` → device matrix): viewport fit of the controls, sub-11px text, horizontal overflow, touch media state.
- Close with the numbers you measured and the decisions still open (e.g. a seating policy that blocks start, an input rate the server contract has to answer). Do not quietly change requirements the audit exposes.

## Pitfalls

- Moving a shared label module means updating every import and deleting the old file only after typecheck; a missed import surfaces as a dead component, not a build error.
- A review-only route can go dead when another surface is added; confirm the route before crediting it with coverage, and revert any temporary route you add for verification.
- Detector hits on chart segment separators and tab underlines are structural, not side-tabs — say why you kept them instead of changing them silently.
