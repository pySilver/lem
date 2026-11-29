# The docs and the landing page: light, dark or system, with three buttons in the header

careful: no, because no task reaches a sentence of `flow.topics`: the change is the site's
templates, its style, one script of the site and the site's tests, and no pull request verdict,
landing, task record, setting, hook, plugin load or worktree (the scout's check, section 4, and
the lead's read of the plan against each topic).

## Acceptance criteria

Size: full, because two sites, the docs and the landing page, get a switch of three schemes and share one stored choice, and a test of today forbids a switch.

1. Every page of the docs and the landing page has three buttons in its header: light, dark and system. The button that is on shows as on, each button shows its name when a pointer rests on it and gives that name to a screen reader, and the three stay in the header on a phone. On a first visit, system is on.
   1. A reader with a new browser opens https://pysilver.github.io/lem/docs/install/ and sees the system button shown as on.
   2. The pointer rests on the middle button, and its name "dark" shows; a screen reader reads the three as "light", "dark" and "system".
   3. On a phone 375 pixels wide, the same three buttons are in the header, with no menu to open.
   - test: `.venv/bin/python -I -B tests/__main__.py --level browser tests/browser/test_site_scheme.py::test_a_first_visit_has_system_pressed_and_each_button_gives_its_name` in `tests/browser/test_site_scheme.py`, `tests/browser/site_server.py`
   - test: `.venv/bin/python -I -B tests/__main__.py --level browser tests/browser/test_site_scheme.py::test_the_three_buttons_stand_in_the_header_of_a_phone_beside_the_search` in `tests/browser/test_site_scheme.py`, `tests/browser/site_server.py`
   - test: `.venv/bin/python -I -B tests/__main__.py --level browser tests/browser/test_site_scheme.py::test_the_landing_page_has_the_three_buttons_with_system_pressed_at_a_first_visit` in `tests/browser/test_site_scheme.py`, `tests/browser/site_server.py`
   - test: `.venv/bin/python -I -B tests/__main__.py --level browser tests/browser/test_site_scheme.py::test_the_brand_the_links_and_the_switch_stand_on_one_line_of_a_phone` in `tests/browser/test_site_scheme.py`, `tests/browser/site_server.py`
   - test: `.venv/bin/python -I -B tests/__main__.py --level unit tests/unit/guides/test_site.py::test_each_docs_page_has_lems_switch_of_the_scheme_and_no_palette_of_zensicals` in `tests/unit/guides/test_site.py`
   - test: `.venv/bin/python -I -B tests/__main__.py --level unit tests/unit/guides/test_site.py::test_the_landing_page_has_the_same_switch_in_its_bar_and_keys_its_dark_on_it` in `tests/unit/guides/test_site.py`
2. With system on, a page follows the device's scheme at every visit and while it is open, with no click and no reload.
   1. At 10:00 macOS is light. The reader opens the docs, and they are light.
   2. At 20:00 macOS is dark. The reader opens the docs again, and they are dark.
   3. A docs tab opened at 09:00 stays open all day. At 20:00 macOS turns dark, and the open tab turns dark with no reload.
   - test: `.venv/bin/python -I -B tests/__main__.py --level browser tests/browser/test_site_scheme.py::test_with_system_on_the_page_follows_the_device_with_no_reload` in `tests/browser/test_site_scheme.py`, `tests/browser/site_server.py`
3. A browser that saved a scheme before this change follows the device after it.
   1. The owner's Safari saved "light" at his first visit in the day, and he never clicked anything.
   2. After the release, macOS is dark, and he opens the docs.
   3. The docs are dark, and the system button is marked.
   - test: `.venv/bin/python -I -B tests/__main__.py --level browser tests/browser/test_site_scheme.py::test_a_scheme_zensical_saved_before_the_switch_gives_way_to_the_device` in `tests/browser/test_site_scheme.py`, `tests/browser/site_server.py`
4. A reader's pick holds on each page of both sites and on each later visit, in the same browser.
   1. The reader clicks dark on https://pysilver.github.io/lem/, and the landing page turns dark.
   2. The reader opens https://pysilver.github.io/lem/docs/phone/. It is dark, and the dark button is marked.
   3. The next day, with macOS light, the reader opens the landing page. It is still dark.
   4. The reader clicks system on a docs page. Both sites follow macOS again.
   - test: `.venv/bin/python -I -B tests/__main__.py --level browser tests/browser/test_site_scheme.py::test_a_pick_on_the_landing_page_holds_on_the_docs_and_later_until_system_on_the_docs` in `tests/browser/test_site_scheme.py`, `tests/browser/site_server.py`
5. In dark, the header shows the night mark, the favicon is the night one and each board picture is its dark file; in light, each is the light one. This follows the page's scheme, not the device: a reader picks dark while macOS is light, and `docs/phone.md` shows `phone-dark.png`, not `phone-light.png`.
   - test: `.venv/bin/python -I -B tests/__main__.py --level browser tests/browser/test_site_scheme.py::test_dark_picked_while_the_device_is_light_shows_the_night_mark_favicon_and_pictures` in `tests/browser/test_site_scheme.py`, `tests/browser/site_server.py`
   - test: `.venv/bin/python -I -B tests/__main__.py --level browser tests/browser/test_site_scheme.py::test_dark_picked_on_the_landing_page_while_the_device_is_light_shows_each_dark_file` in `tests/browser/test_site_scheme.py`, `tests/browser/site_server.py`
   - test: `.venv/bin/python -I -B tests/__main__.py --level unit tests/unit/guides/test_home.py::test_the_tab_icon_is_the_figure_alone_by_day_and_by_night` in `tests/unit/guides/test_home.py`
6. Each page and each chart reads in both schemes at every width that `tests/browser/test_site_layout.py` opens. A click of dark on a page with a Pele chart draws the chart in the dark colors, with no reload.
   - test: `.venv/bin/python -I -B tests/__main__.py --level browser tests/browser/test_site_scheme.py::test_a_click_of_dark_turns_a_chart_with_no_reload` in `tests/browser/test_site_scheme.py`, `tests/browser/site_server.py`
   - test: `.venv/bin/python -I -B tests/__main__.py --level browser tests/browser/test_site_scheme.py::test_dark_picked_on_the_landing_page_while_the_device_is_light_shows_each_dark_file` in `tests/browser/test_site_scheme.py`, `tests/browser/site_server.py`
7. The board stays as it is: dark only, with no switch. After the change, the board of `lem serve` at http://127.0.0.1:4536/ shows the same dark page as before, and no theme button.
   - no test: the branch changes no file of the board (`git diff --stat main...HEAD -- skills/lem/assets src/lem/board` prints nothing), so no test can fail on the base; `unit.board.pages.test_routes.test_a_board_page_has_no_switch_of_the_sites_scheme` in `tests/unit/board/pages/test_routes.py` guards it against a later change.

## How it works

A page reads the reader's pick from the browser, or follows the device when there is none.

```mermaid
flowchart TD
  A["A reader opens a page of the docs or the landing page"] --> B{"Did the reader pick light or dark in this browser?"}
  B -->|"light"| L["The page is light"]
  B -->|"dark"| D["The page is dark"]
  B -->|"no pick, or system"| C{"Is the device dark now?"}
  C -->|"yes"| D
  C -->|"no"| L
  D --> M["The night mark, the night favicon and the dark pictures"]
  L --> N["The day mark, the day favicon and the light pictures"]
```

While system is on, a change of the device's scheme runs the same read again in an open page.

Today and after, for the owner's Safari (criterion 3):

| Step | Today | After |
| --- | --- | --- |
| First visit in the day, no click | Zensical saves "light" under its own key | Nothing is saved |
| Evening, macOS dark, docs again | Light page, dark pictures and dark favicon | Dark page, dark pictures, night favicon |
| What decides the scheme | the saved "light" | the device, until the reader clicks |

## The design

**One script, `docs/assets/lem-scheme.js`, decides the scheme on both sites.** The landing page
already loads its pictures from `docs/assets/` (`landing/index.html`), so it loads this script
from there too. The script:

- reads the pick from `localStorage` under one key of Lem's, `lem-scheme`, with the value `light`
  or `dark`. No key is system. A click of system removes the key. Both sites are on the origin
  `pysilver.github.io`, so both read the same key [checked: the landing page is at `/lem/` and the
  docs at `/lem/docs/`, `zensical.toml` `site_url` and `.github/workflows/pages.yml`]. The key
  holds Lem's name because other sites of the same GitHub account share that origin.
- gives the result to the page: `data-lem-scheme="light|dark"` and the `color-scheme` on
  `<html>`; on a docs page also `data-md-color-scheme="default|slate"` on `<body>`, which
  Zensical's style and `lem-site.css` key on.
- follows `matchMedia('(prefers-color-scheme: dark)')` while system is on, with a `change`
  listener, so an open tab turns with the device. It also listens to the `storage` event, so a pick
  in one tab reaches the other open tabs of the site.
- puts the three buttons into each element `[data-lem-scheme-switch]` of the page's header: one
  source of the buttons for both sites. Each is a `<button>` with an icon, a `title` and an
  `aria-label` of its name ("light", "dark", "system"), and `aria-pressed="true"` on the one
  that is on, which the style shows as on.
- sets each `<source media="(prefers-color-scheme: dark)">` of a `<picture>` to `media="all"` in
  dark and `media="not all"` in light, so a picture follows the page and not the device. The
  pages keep that `media` text, because GitHub shows `docs/*.md` and `README.md` by it.
- sets the favicon to `lem-mark-night.svg` in dark and `lem-mark.svg` in light.

**Zensical's palette becomes one entry and gives up the choice.** With two entries, Zensical's
bundle saves the scheme of the first visit under its key `__palette` and shows it on every later
visit (`zensical_ui/templates/assets/javascripts/bundle.9e76c64c.min.js`, functions `uf` and `wc`,
the scout's report). Zensical 0.1.3 makes one table (`[project.theme.palette]`) into a list of one
entry (`zensical/config.py`, lines 883 to 887, found by task 1's builder), so the table alone still
gives the palette form and its script. The header copy (`overrides/partials/header.html`) puts
Lem's switch in the place of that palette block, and then nothing reads `__palette` any more. That
is what makes criterion 3 hold, with no code that cleans an old key. Zensical's `palette.css` still loads,
so its `slate` rules stay [checked: `base.html` loads it under `if config.theme.palette`].

**The body's scheme is set before the text paints.** The script loads in `<head>`, where no
`<body>` exists yet, so the docs' header partial calls it once more right after the switch's
element, in an inline script, as Zensical's own palette script does from the same place
(`partials/javascripts/palette.html`). The landing page keys its style on `<html>` and needs no
second call.

## Tasks

1. **The switch on the docs.** Serves criteria 1, 2, 3, 5 and 6 for each page of the docs.
   - Add `docs/assets/lem-scheme.js` as "The design" says, and load it in `<head>` from
     `overrides/main.html` (block `extrahead`), with no `defer`.
   - `zensical.toml`: one palette entry, `scheme = "default"`, `primary` and `accent` `custom`;
     the comment above it says the scheme is Lem's script's.
   - `overrides/partials/header.html`: put the switch's element and the inline call into the
     header, where Zensical puts its palette form. That is a second change to the copy:
     `test_the_header_is_zensicals_own_with_the_site_name_as_a_link` and the copy's own comment
     name both changes.
   - Add `overrides/partials/logo.html` with both marks, and show one by the scheme in
     `lem-site.css`. The header and the menu's drawer both include that partial.
   - `overrides/main.html`: one favicon link that the script sets, in place of the two with a
     `media`.
   - `docs/assets/lem-site.css`: the switch's look (the board's hues and lines, `--lem-*`), the
     button that is on, and a fit in Zensical's header at 375 px beside the search button; the
     file's first comment says the scheme comes from the switch.
   - `docs/assets/lem-charts.js`: make sure a chart turns with the scheme with no reload. Pele
     writes `var(--pele-*)` into the drawing (`skills/lem/assets/vendor/pele.js`, the scout's
     report), so a change of `data-md-color-scheme` may be enough: check it in the browser, and
     draw the charts again on a change only when it is not. Its first comment says which.
   - The icons are sun, moon and monitor. Take the paths from a set already in the repository
     or in Zensical (`zensical_ui/templates/.icons/material/weather-sunny.svg`,
     `weather-night.svg`, `monitor.svg`), and name their source and license in `NOTICE` when it
     is a new one. Never from another host: `test_no_page_loads_a_thing_from_another_host`.
   - Tests: in `tests/unit/guides/test_site.py`, replace
     `test_no_page_loads_a_web_font_or_offers_a_switch_of_the_theme` by a test of no web font
     and a test that each page of the docs has one switch element and loads the script, and no
     Zensical palette form (`for="__palette_`). In `tests/browser/`, a test file of the switch
     (say `test_site_scheme.py`), on the site built as `test_site_layout.py` builds and serves
     it: a first visit has system pressed (1.1); each button's `title` and accessible name
     (1.2); the three buttons in the header at 375 px, inside the screen (1.3); a page opened in
     light and in dark (`page.emulate_media`) is light and dark, and an open page turns with no
     reload (2); a `__palette` that Zensical saved, set in `localStorage` as Zensical writes it
     (its scoped key), with the device dark, gives a dark page and system pressed (3); dark
     picked while the device is light gives the night mark, the night favicon and
     `phone-dark.png` on `docs/phone/` (5); and a click of dark on a page with a chart changes
     the chart's drawn colors with no reload (6). `test_site_layout.py` keeps its two schemes
     through the device, which with no pick is system.
   - Files: `docs/assets/lem-scheme.js`, `zensical.toml`, `overrides/main.html`,
     `overrides/partials/header.html`, `overrides/partials/logo.html`,
     `docs/assets/lem-site.css`, `docs/assets/lem-charts.js`, `NOTICE`,
     `tests/unit/guides/test_site.py`, `tests/browser/test_site_scheme.py`, and
     `tests/browser/test_site_layout.py` only if its measure must skip the switch.
2. **The switch on the landing page, and one pick for both sites.** Serves criteria 1, 4, 5 and
   6 for the landing page, and 4 across the two sites. Starts after task 1.
   - `landing/index.html`: load `docs/assets/lem-scheme.js` in `<head>`, put the switch's element
     in `.top`, beside the nav, and one favicon link in place of the three.
   - `landing/style.css`: key the dark values on `:root[data-lem-scheme="dark"]` in place of
     `@media (prefers-color-scheme: dark)`, the switch's look in the page's own variables, and
     a fit of the brand, the three links and the switch on one line at 375 px; the first comment
     says the scheme comes from the switch.
   - The scene (`lem-night.svg`) and the brand mark follow the page through the script's
     `<picture>` rule. Check the scene's fog values in dark at 375 and 1280 px: they read
     `--fog-*` of the dark block.
   - Tests: the unit test of task 1 also reads the landing page (one switch element, the
     script). The browser test file of task 1 gets: the landing page's switch as 1.1 to 1.3;
     criterion 4's case on the served site (dark on `/`, then `docs/phone/` dark with dark
     pressed, then `/` again in a fresh page with the device light, still dark, then system on a
     docs page and both sites follow the device); the scene and the mark in dark picked while
     the device is light (5). `tests/browser/test_site_opening.py` and `test_site_layout.py` pass
     in both schemes.
   - Files: `landing/index.html`, `landing/style.css`, `tests/unit/guides/test_site.py`,
     `tests/browser/test_site_scheme.py`.
3. **The board stays, and the texts say what is.** Serves criterion 7, and corrects each text the
   change makes false.
   - A test that the board's page of `lem serve` loads no `lem-scheme.js` and has no element
     `[data-lem-scheme-switch]`, where the board's tests already render its page (find the
     nearest existing test of the board's HTML under `tests/unit/board/` or `tests/browser/`).
     The branch changes no file of `skills/lem/assets/` and `src/lem/board/`: the builder checks
     that with `git -C WORKTREE diff --stat main...HEAD`.
   - `AGENTS.md`, "Layout": the `landing/` line says "Its one script is the copy buttons"; the
     landing page now also loads the site's scheme script from `docs/assets/`. The line of
     `zensical.toml`, `overrides/` and `docs/assets/` names the switch.
   - `docs/rulings/rulings.md`, "The README, the guides and the logo": one bullet of the
     owner's ruling of 2026-11-27, in the form of the AGENTS.md rule: the docs and the landing
     page have one switch of light, dark and system, with system the default, and one pick for
     both, his words "site should have the same switch (light | dark | system) with `system` as
     default"; the board is out of it.
   - Comments that say "no switch": `landing/style.css`, `docs/assets/lem-site.css`,
     `docs/assets/lem-charts.js`, `zensical.toml`, if tasks 1 and 2 left one.
   - Files: `AGENTS.md`, `docs/rulings/rulings.md`, one test file of the board.

## Decisions of the plan

- **Lem's own script picks the scheme, not Zensical's palette toggle.** Zensical's toggle is one
  button that steps to the next entry, and it saves a scheme at the first visit (the scout's
  report, section 2); the criteria ask for three buttons shown at once and for no saved scheme
  without a click. Rests on: the bundle's palette code and `partials/palette.html` of
  `zensical_ui` 0.0.43.
- **A reader with no JavaScript sees the light page on both sites, with no switch.** The switch
  needs the script, and Zensical's one palette entry is `default`. Rests on: a reader of a
  developer tool's docs with no JavaScript is rare (unmeasured estimate).
- **The pick is one key of `localStorage`, `lem-scheme`.** A cookie would reach the server on each
  request, and GitHub Pages reads none.
- **Zensical's old `__palette` key stays in the browser, unread.** Nothing reads it once the
  palette has one entry; a script that deletes another tool's key adds code that guards nothing.

## What it will not verify

- Safari and Firefox: the browser tests run Chromium only (`tests/browser/chromium.py`). A
  favicon that changes while a page is open is drawn by each browser in its own way; the tests
  read the link's `href`, not the tab's icon.
- The published site: it changes only when the owner starts `.github/workflows/pages.yml`.
- A screen reader itself: the tests read each button's accessible name and `aria-pressed`.

## The bar

- tests/unit/guides/test_home.py: `test_the_tab_icon_is_the_figure_alone_by_day_and_by_night` asserted three icon links on each site, one with a media query for dark and one for light; the change replaces them with one link to the day mark, which `lem-scheme.js` sets to the night mark by the page's scheme. The test now compares the whole list of icon links on each site with one `==`, which holds more than the four asserts it replaces. The night mark is held where it now happens: `tests/browser/test_site_scheme.py` reads the favicon in dark on the docs and on the landing page, and `test_the_scripts_and_the_pictures_the_build_copies_are_the_files_of_the_checkout` in `tests/unit/guides/test_site.py` finds `assets/lem-mark-night.svg` in the build.
