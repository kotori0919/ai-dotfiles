# iPadOS-native UI in Flutter (de-Materializing)

Use when a Flutter app for iPad must read as iPadOS, not Material. `MaterialApp` can stay as the host; replace the visible widgets.

## Widget mapping

| Material | iPadOS replacement | Notes |
| --- | --- | --- |
| `IconButton` | `Tooltip(message:, child: CupertinoButton(padding, minimumSize: Size(44,44), child: Icon))` | Keep the tooltip text: tests and VoiceOver find controls by it |
| `TextButton`, `InkResponse` | `CupertinoButton` / `GestureDetector(behavior: opaque)` | No ripple |
| `AlertDialog` (name entry, confirm) | `showCupertinoDialog` + `CupertinoAlertDialog` with `CupertinoDialogAction(isDefaultAction)` | Icon as title instead of a text title |
| `AlertDialog` hosting a tool (colour editor) | `Dialog(backgroundColor: #2c2c2e, elevation 0, radius 14)` with a header row: xmark (cancel), preview, checkmark (save) | |
| `PopupMenuButton`, `SimpleDialog` chooser | `showCupertinoModalPopup` + `CupertinoActionSheet`; each action = system-blue icon + one word | Cancel row is the word `취소`, not an X glyph |
| `SnackBar` | `OverlayEntry` HUD (rounded #2c2c2e, check glyph + short text) removed after ~1.8 s | Do not await it inside the action that refreshes the screen |
| `Slider` (hue) | Custom rainbow capsule with a white-rimmed knob, `GestureDetector` tap + horizontal drag | Wrap in `Semantics(slider, value, increasedValue, decreasedValue, onIncrease, onDecrease)`: an increase action without `increasedValue` asserts in tests |
| `TextField` + `InputDecoration(errorText)` | `CupertinoTextField`; show invalid state by red text/border, not a helper line | |
| `Icons.*` | `CupertinoIcons.*` | Check the name exists in the vendored `cupertino/icons.dart` before using it |
| Text pill ("+ 새로 만들기"), item counts, empty-state sentences | A `+` icon button, nothing, a faint glyph | |

Palette: system dark `#1c1c1e / #2c2c2e / #3a3a3c`, separator `#38383a`, label `#f2f2f7`, secondary `#8e8e93`, accent `#0a84ff`, destructive `#ff453a`. Default ink on paper uses the light-mode Markup set `#1c1c1e #007aff #ff3b30 #ffcc00 #34c759`. Neutral controls (thickness capsule) use a white-alpha fill, not accent-tinted.

## Glyph gaps

- CupertinoIcons has no eraser or highlighter. Draw the eraser with `CustomPaint`: a rotated rounded block with a filled tip, stroke ~1.5/22 of the box, same optical size as neighbours, no baseline (a line under it reads as a Material tab indicator). Allow `IconData?` in the tool table and branch on null.
- `pen` and `pencil` look identical at 22 px; use `pencil_outline` (or another clearly different glyph) for the second.
- Look at a rendered strip of candidate glyphs before choosing; names mislead. Load the actual icon font in Flutter widget captures so missing-glyph boxes do not become visual references.
- Center a custom-painted glyph inside the selection plate: tight parent constraints override `CustomPaint(size:)`. Check the render bounds and an edge tap separately so shrinking the glyph preserves the hit target.

## Tests after the swap

- `find.byType(TextField)` and `widget<TextField>` miss `CupertinoTextField`; update finders and dialog-field predicates.
- Selection located by a decoration (check image, `IconButton.isSelected`) breaks; read `tester.getSemantics(find.byTooltip(..)).flagsCollection.isSelected == Tristate.isTrue` and give the custom control `Semantics(selected:, label:)`.
- A geometry assertion on a small icon (e.g. star must sit inside the cover) can fail when the icon moves from a centred `IconButton` to a 44 px box; centre the icon in the hit box.
- `Tooltip(excludeFromSemantics: true)` hides the label from XCUITest; put the same label on the wrapping `Semantics` so simulator UI tests can find the control.

## Review

Capture the toolbar, an open sheet and each dialog on the simulator and ask a vision reviewer specifically whether any element reads as Material, whether selection styles are consistent, and whether glyph weights match. Fix at the source, then recapture.
