# Claude Code: take-screenshot

A part of `../claude-code.md` for pictures of the product. Lem takes the explainer's picture
itself at `lem land explainer --made`.

## take-screenshot

Use the program after "at" in the `browser` row of `lem doctor`. On macOS give it
`--use-mock-keychain`, a throwaway profile and a throwaway home (`CFFIXED_USER_HOME`).
Chrome keeps its crash settings under the home. A new profile alone can turn off the
developer's crash reports. A desktop picture with Google Chrome:

```bash
(
  folder=$(mktemp -d) || exit 1
  trap 'rm -rf -- "$folder"' EXIT
  mkdir "$folder/home" || exit 1
  CFFIXED_USER_HOME="$folder/home" "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
    --headless=new --use-mock-keychain --user-data-dir="$folder/profile" --hide-scrollbars \
    --window-size=1440,900 --force-device-scale-factor=2 --screenshot=media/NAME-after.png URL
)
```

Google Chrome and Playwright's Chromium each wrote a 2880 x 1800 picture with this call
(macOS, 2026-12-19). Playwright's Chromium took 1.5 s for a local file on 2026-12-08.
Omit `--virtual-time-budget` on a page that holds a request open.
Chrome took the board's picture in 3.9 s with its event stream open. With the budget it
wrote no picture in 30 s (Chrome 157.0.8103.51, macOS, 2026-11-22).

A phone, a dark scheme, a click before the picture or a part of a page take the DevTools protocol:
`Emulation.setDeviceMetricsOverride` (390 x 844, `deviceScaleFactor` 2, `mobile` true),
`Emulation.setTouchEmulationEnabled`, `Emulation.setEmulatedMedia` with `prefers-color-scheme`,
`Page.navigate`, then `Page.captureScreenshot`. A project with Playwright or another driver of its
own uses that. Else use a short script (phone checked with Chrome 157.0.8103.51 and Node
26.9.0 on macOS, 2026-11-20). Give the browser the same throwaway home, profile and mock
keychain. Use a driver also to wait for a page that draws after load.

A built page at several widths: one driver run over the page's file (`file://` and its absolute
path) or the project's own server, with the same throwaway home, profile and mock keychain, which
it removes after the run. For each width, `Emulation.setDeviceMetricsOverride` with that
width (`mobile` true for a phone's), `Page.navigate` to the page, a wait for `Page.loadEventFired`
(an `errorText` in the answer of `Page.navigate` is a width not looked at), then
`Page.captureScreenshot` into `media/PAGE-WIDTH.png`.
The plain call above, one for each width, is checked at 1440 only.

For a native window or a terminal, say in one line why you took no picture.
