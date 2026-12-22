# Embedded auth surfaces inside a native app

A hosted sign-in (Clerk, etc.) shown in a WKWebView card is part of the app chrome. Style it with the app's tokens and strip it to the controls.

## Procedure

1. Render the embedded URL (`?embedded=1` or equivalent) in the harness browser at the native card size (`Emulation.setDeviceMetricsOverride`) and capture every step: identifier, code entry, failure. Entering a real address sends a real code email; say so in the report.
2. Hide page furniture with one class on `<html>` (`embedded`, plus a `signed-out` class for the standalone page) rather than per-element rules.
3. Theme the widget through its own API, then measure: read `getComputedStyle` of the element you changed before trusting a screenshot.
4. Size the native card from the measured content height of the tallest step (code step), not a guess.
5. Check the card in the real app on the simulator, not only in a browser: a desktop WebKit pass does not cover the native bridge. If the page loads in Safari but the app times out waiting for the page's ready message, inspect the bridge's origin check first: `WKSecurityOrigin.port` reports `0` for the default port while `URLComponents.port` is `nil`, so a strict `port == base.port ?? 443` comparison silently drops every message. Normalize 0 and nil to the scheme default and add a test with port 0.

## Clerk JS v6 (vanilla, no React)

- Load `@clerk/ui@1/dist/ui.browser.js` first, then `clerk-js@6` with `data-clerk-publishable-key` on the script tag; init with `Clerk.load({ ui: { ClerkUI: window.__internal_ClerkUICtor }, appearance, localization })`.
- `appearance.elements` values must be style objects; a string is applied as a className and does nothing visible.
- Hide `headerTitle` and `headerSubtitle`, not `header`: the header also holds `identityPreview` (the sent-to email chip the code step needs).
- OTP cells draw their edge with a `box-shadow` derived from `colorNeutral` and reset `border`; override with `otpCodeFieldInput: { boxShadow: '0 0 0 1.5px <color> !important' }`.
- Minimal copy without a localization bundle: `localization = { formFieldInputPlaceholder__emailAddress: '이메일', formButtonPrimary: '→', signIn: { emailCode: { resendButton: '다시 보내기' } } }`, plus `formFieldLabelRow` and `footer` hidden.
- Replace a failure paragraph with a short status word and a retry icon button that reloads.
