# The board follows the agterm theme

careful: yes, because task 3 changes the words of the owner's ruling that the board "stays dark only" ("A change bends a ruling of the owner"), on his own Yes of 2026-12-05; and criteria 5 and 6 keep today's behavior, so a test of either is no proof that fails on the base for its own reason ("A criterion's test is taken as its proof when it is not"), which decision 7 answers.

## Acceptance criteria

Size: full, because the colors of every Lem page change in agterm, across the shared stylesheets, the script that picks the palette, their tests and a ruling.

1. In agterm, a Lem page takes its background, its text and its surfaces from the selected theme: the background is the theme's background, the text is the theme's foreground, and the cards, the lines and the quieter texts are fixed mixes of the two. Under Nord the board's background is #2e3440 and its text #d8dee9.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_scale.py` in `tests/unit/board/pages/test_scale.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_palette.py` in `tests/unit/board/pages/test_palette.py`, `tests/unit/board/pages/palette.mjs`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_agterm_theme.py` in `tests/browser/test_agterm_theme.py`
2. In agterm, the six marks take the theme's palette by slot: the lead slot 6, Lem slot 5, the owner and the accent slot 3, a failure slot 1, the review gate slot 4, a success slot 2. Under Nord a card of the lead has the mark #88c0d0, a red "not green" row #bf616a, and a green merged card #a3be8c.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_scale.py` in `tests/unit/board/pages/test_scale.py`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_agterm_theme.py` in `tests/browser/test_agterm_theme.py`
3. A light agterm theme gives a light page, with the day picture of the logo.
   1. The owner selects Catppuccin Latte in agterm (background #eff1f5, text #4c4f69).
   2. He opens the board.
   3. The board's background is #eff1f5, its text #4c4f69, the lead's mark #179299, and the logo is its day picture.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_palette.py` in `tests/unit/board/pages/test_palette.py`, `tests/unit/board/pages/palette.mjs`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_agterm_theme.py` in `tests/browser/test_agterm_theme.py`
4. No contrast rule holds for the colors that come from the agterm theme: Lem shows the theme's colors as the mixes give them, also where a text or a mark is weak, and no test fails for a theme's contrast.
   - no test: the rule is an absence; no test of this change computes a theme's contrast, and the colors of the theme come from the mixes that criteria 1 and 2 test
5. Outside agterm, on the phone and in a browser, a Lem page keeps Lem's own palette, light or dark by the system's setting as today, with no switch, and with its colors and its contrast of today: Safari on a phone in dark mode shows the board on #1a1813 with the lead's mark #33a6a0.
   - no test: the change keeps this behavior (decision 7); the suite runs `test_outside_agterm_the_board_keeps_lems_palette_and_follows_the_system` of `tests/browser/test_agterm_theme.py`, which fails on the base only for criterion 1's reason
6. A change of the agterm theme reaches an open page at its next load, and Lem adds no watch for it.
   1. The board is open in agterm under Nord.
   2. The owner selects Catppuccin Latte.
   3. The open board still shows Nord's colors.
   4. He opens the board again, or it reloads.
   5. The board shows Catppuccin Latte's colors.
   - no test: the change keeps this behavior (decision 7); the suite runs `test_a_theme_change_shows_at_the_next_load_and_not_on_the_open_page` of `tests/browser/test_agterm_theme.py`, which fails on the base only for criterion 1's reason
7. Every Lem page that agterm opens takes the theme, not only the board's pages: under Nord the workspace list and the joined machines' switcher have the background #2e3440 too.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_palette.py` in `tests/unit/board/pages/test_palette.py`, `tests/unit/board/pages/palette.mjs`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_agterm_theme.py` in `tests/browser/test_agterm_theme.py`
8. The rulings list says the new rule: in agterm the board takes the selected theme's own colors, light or dark; on the phone and in a browser it keeps Lem's own palette, light or dark by the system, with no switch. The words "stays dark only" leave the list.
   - no test: the change is a sentence of `docs/rulings/rulings.md`; `tests/unit/guides/test_rulings.py` holds only the bullet's form

## How it works

`lem.js` picks the palette once, when the page loads. The theme's variables come first, on every page agterm opens: a page by its address (the board, the workspace list, the switcher) and a file page (the onboarding's hand-over) both get them (agterm's skill reference, "Every page gets the terminal theme as CSS variables", read 2026-12-05).

```mermaid
flowchart TD
  A["A Lem page loads"] --> B{"Does the page have the theme's background variable?"}
  B -->|"yes"| C["The page is marked as the agterm theme"]
  C --> D{"Is the theme's background dark?"}
  D -->|"yes"| E["Dark mark: the night logo"]
  D -->|"no"| F["Light mark: the day logo"]
  E --> G["Colors: the theme's background and text, the fixed mixes, the six slots"]
  F --> G
  B -->|"no"| H{"Did agterm give a light or dark scheme?"}
  H -->|"yes"| I["Lem's own palette of that scheme"]
  H -->|"no"| J["Lem's own palette, light or dark by the system, and again when it changes"]
```

## Decisions of the plan

Each is the lead's, taken from the code, the directions and the agterm reference.

1. **One mark, one rule.** `lem.js` sets `data-theme="agterm"` on `<html>` when `--agterm-background` holds a hex color, beside `data-palette`, which it still sets to `dark` or `light` by Lem's luminance rule (0.18, the same rule as today; directions: Lem keeps its own rule for the logo). One rule in `lem.css`, `:root[data-theme="agterm"]`, after the dark palette's rule, sets every color token from the variables. Assumes: a custom property that a rule reads from `var(--agterm-...)` resolves on the root where agterm declares it. Rests on: the proof page `.claude/reviews/2026-12-05/board-theme-probe.html`, which drew this way in agterm 0.44.1 under Nord (the ask).
2. **The variables before agterm's scheme.** Today `lem.js` returns at once on agterm's `color-scheme` of a file page; it now reads the variables first, so the hand-over takes the theme too (criterion 7, "every Lem page that agterm opens"). The re-read at `DOMContentLoaded` and `load` stays for a page whose variables come after the script (the comment of `lem.js`).
3. **The mixes are the proof page's.** In the mark's rule: `--bg` is the theme's background, `--fg` its foreground; `--card`, `--card-hi`, `--line`, `--line-strong`, `--dim`, `--faint`, `--quiet` are the foreground at 4.5%, 8%, 11%, 22%, 64%, 58% and 36% in the background; `--lead` slot 6, `--lem` slot 5, `--you` and `--accent` slot 3, `--bad` slot 1, `--gate` slot 4, `--ok` slot 2 (directions), each with Lem's own hue of the same name as the fallback of its `var()` (`--lead: var(--agterm-color-6, #33a6a0)`), as the proof page's `.theme` rule has it: agterm writes no slot when the theme gives no 16 colors, and none for an entry that is no hex color (`HtmlOverlayTheme.init` and `stylesheet(themed:)` in agterm's `agtermCore/Sources/agtermCore/HtmlOverlay.swift`), and a bare `var()` of a slot that is not there leaves the mark with no color at all; `--accent-ink` the accent at 70% in the foreground, as the proof page; `--accent-hover` at 55%, so that it moves toward the text as Lem's own hover does (`#cfbd8d` against `#cab57c` in the dark palette). No contrast rule (criterion 4).
4. **What stays keyed on light or dark.** The mixes of `board.css` (`--side`, `--tray`, `--tile`, `--tile-hi`) are mixes of `--card` and `--bg`, so they follow the theme with no change. The fixed shadows, the scrims and `--shadow-pop` stay as they are under `data-palette`: they are no color of a theme. The number on a fill of `--you` (`board.css`, `.rbtn em.you` at line 110 and the switcher's count `.ws-cur em` at line 433, both `#1d1a12` today) is text, so in agterm it takes a color of the theme (criterion 1): a new token `--on-you`, `#1d1a12` in Lem's palettes as today (criterion 5) and the theme's background `var(--bg)` in the mark's rule, the ink a terminal draws on a color of its palette in reverse video; `.ws-cur em` reads `var(--on-you)`. `.rbtn em.you` matches no element (the rail's buttons write a bare `<em>`, `sidebar.html:37` and `:42`, and no script adds the class), so task 1 removes that rule. Over the 820 themes of agterm 0.44.1 (its `Contents/Resources/ghostty/themes`, read by the defender on 2026-12-05), the theme's background stands 3:1 or more against slot 3 in 744, Lem's `#1d1a12` in 748 and the theme's foreground in 103; under GitHub Light High Contrast (slot 3 `#3f2200`) Lem's ink would not show at all. No contrast rule holds for it (criterion 4).
5. **Lem's own palette stays in `lem.css` as hex values.** The `:root` and the dark rule keep today's values word for word: they are the palette outside agterm (criterion 5), and `tests/unit/guides/test_home.py` reads the six hues there for the site.
6. **Agterm's variables in a test.** A browser test stands in for agterm with a script that runs before the page's own (`add_init_script`) and does what agterm's does (`HtmlOverlayTheme.script(themed:)` in agterm's `agtermCore/Sources/agtermCore/HtmlOverlay.swift`): it prepends to `<html>` one `style` element with the id `agterm-theme` and agterm's own text, `:where(html) { --agterm-background: ...; --agterm-foreground: ...; --agterm-color-0: ...; ... }`, with `color-scheme` and `color` before the variables for a file page (`themed`), and never sets a property on the element itself. So a Turbo refresh that drops that element fails the test. A theme change is what agterm does: it installs the new script for the next load and leaves the open document alone (`applyTheme` in agterm's `HtmlOverlayRegistry.swift`). The stand-in reads which theme to write from a value that outlives a reload of the tab (its `sessionStorage`), and the test changes that value with no change to the open document's style, then reloads. The values of Nord, Catppuccin Latte and Hot Dog Stand come from the theme files that agterm reads; the builder names the file it read in the test's comment.
7. **Criteria 5 and 6 keep behavior, and the suite holds them.** The base already gives Lem's own palette outside agterm, light or dark by the system, and already reads agterm's background once at the load with no watch (`if (theme !== null) return mark(theme)` before the system's listener in `lem.js`). So each has no test line: a red proof of either would fail on the base only because the theme's colors are absent, which is criterion 1. The browser cases stay and run in the suite: one runs the same page twice, with no variables and with Nord's, and finds Lem's colors only in the first, so that the criterion's "outside agterm" holds against the change; the other reloads under other variables and finds the new theme while the open page kept the old one.
8. **A red "not green" row is a conflict row.** Criterion 2's example is read as "a conflict row has the mark #bf616a" (directions, the fixes above the criteria): a "not green" merge row is the owner's yellow, and red only for a conflict or a refusal (`src/lem/board/views/waits/kinds.py:100`). Words in a hue stay `--ink`, a mix of the hue and the text; only dots, bars and fills take the slot's color exactly.
9. **An old hand-over keeps its old colors.** A page that an onboarding made before the change has its own copies of `lem.css` and `lem.js` (`skills/lem/stages/init.md`, its `show-page` step); nothing reaches them, and the plan changes nothing for them (directions).

## Tasks

1. **The palette from the theme.** `skills/lem/assets/lem.js` reads the variables first and sets the mark (decisions 1, 2); `skills/lem/assets/lem.css` gets the mark's rule with the mixes and slots (decision 3), and its comments say the new rule (the header's "in two palettes of Lem's own", the hues' "The same in both palettes"); `skills/lem/assets/board.css` line 3's comment too, `.ws-cur em` reads `--on-you` and the dead rule `.rbtn em.you` goes (decision 4). The unit tests that held the old rule state the new one: `tests/unit/board/pages/test_scale.py` (`test_the_six_hues_keep_their_values_in_light_and_in_dark`: Lem's two palettes keep the hues, and only the agterm rule sets them, each from its slot), `tests/unit/board/pages/test_sections.py` (`test_handover_has_the_shared_style_palette_and_no_inline_styles`, which forbids `--agterm-` in `lem.css`: the variables now stand in that one rule only, and never in a declaration of `--agterm-*`), `tests/unit/board/pages/test_routes.py` (the docstring "dark only"). Serves criteria 1, 2, 3, 4, 5, 7.
2. **The browser proves it.** New cases in `tests/browser/` (a file of its own, `test_agterm_theme.py`, with the helpers of `tests/browser/board_ui.py` and `conftest.py`): the board under Nord (background, text, the lead's card mark, a conflict row's mark, a merged card's mark, and a card's fill, its line and a dim text, each the color of its mix of decision 3 that the test computes from Nord's background and foreground, so that a token the agterm rule leaves out shows as Lem's own value and fails), under Catppuccin Latte (light, the day logo, the lead's mark, and a card's line and a dim text by their mixes), the workspace list and the joined machines' switcher under Nord, each on a fixture that draws it: the list on the `two_machines` fixture of `tests/browser/test_workspace_index.py` (with one workspace `render.workspaces` sends the root to the board, so a body color there proves nothing), where a row's `.box` has the mix of `--card` and the page `#2e3440`; the switcher on the `joined_board` fixture of `tests/browser/test_joined_switcher.py`, opened, where `.ws-menu` has the background `#2e3440` (its `var(--bg)`, `board.css`), as criterion 7 says, the board with no variables in dark (Lem's `#1a1813` and `#33a6a0`, decision 7), and the same open board after the system turns light (`page.emulate_media(color_scheme="light")`, no reload), which shows Lem's light `#fbf9f5`, so that the system's listener of `lem.js` (branch J of the chart) stays, a reload under other variables that shows the new theme while the open page kept the old one (criterion 6), and a Turbo refresh of the board that keeps the theme. The hand-over as a file page (`skills/lem/assets/handover.html` by its `file://` address, as `pages_of` in `tests/browser/test_type.py` opens it), under the stand-in's file form (`themed`: `color-scheme: dark` before the variables) of Hot Dog Stand (background `#ea3323`), which agterm's rule calls dark (`ThemeBrightness.isDark`, Rec. 601 luminance under 0.5) and Lem's calls light (WCAG luminance above 0.18): the page has `data-theme="agterm"`, `data-palette="light"`, the day logo and the background `#ea3323`, so that an old `colorScheme` return still first in `lem.js` fails (decision 2). Two screenshots for the report, the board under Nord and under Catppuccin Latte, into the task directory's `media/`. Serves criteria 1, 2, 3, 5, 6, 7.
3. **The words.** `docs/rulings/rulings.md`: the bullet of the docs' switch says the board's new rule in place of "stays dark only" (criterion 8), his day added. `src/lem/board/templates/tasks.html:10`: the label "Something in amber" names the meaning, and its test where one reads the label. The dot shows for every part in the owner's look (`signed` in `src/lem/board/views/tasks.py`, `AMBER = "you"`): a part of the column's line, or a chip of a card, which is "not green" (`marks.py`), "careful" (`careful_chip`, `chips.py`) or "breaker N waits" (`chips.py`). So the label says that something in the column is marked for the owner, and names no one of these, and no color. `docs/board.md`: "in amber" (line 43) and "a green 'live', or amber or red words" (lines 51 to 53) name the meaning, and one sentence says that in agterm the board takes the theme's colors and elsewhere Lem's own, light or dark by the system. `skills/lem/stages/init.md:340`: "in the same light or dark" says the same colors. Serves criterion 8.

## What the plan does not verify

- The board in agterm itself under Nord and Catppuccin Latte. The browser level's own server is no risk (a Lem home of its own and a port the kernel gives, `tests/browser/server.py`, `serve`); the obstacle is the theme: a change of agterm's theme is a change of the owner's own terminal, which no builder makes. So the first "Done when" line of `task.md` is closed by the two pictures of task 2, which are Chromium's with agterm's own stylesheet text for each theme (decision 6), and the report says so in those words, never "in agterm". What stays unseen is WebKit's drawing of the board: the proof page drew the same `color-mix()` forms in agterm 0.44.1 under Nord (the ask), and the owner sees the board in his own agterm at the merge.
- The hand-over page as agterm opens it as a file: agterm's reference says a file page gets the variables and reloads on a theme change; no test here opens a file page in agterm.
- Contrast under any theme: criterion 4 drops that rule.

## Plan talk

Who argued the plan:

- The reviewer: Codex, model GPT 6.2 Sol, effort high, as its pane's status line showed them; the seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`. Another family than the defender's.
- The defender: Claude Code, model Opus 5.5, effort high, as its pane's status line showed them.

The talk had 7 turns over 9 questions (bound 38). Agreement carries no authority: the review before the pull request reads each settled position as a claim.

The reviewer's list, and how each question ended:

1. A theme with no ANSI slots, or with one invalid slot, leaves a bare `var()` of a slot with no value, and the mark loses its color (decisions 1 and 3). Settled: decision 3 gives each slot Lem's own hue as the fallback of its `var()` (`aa2011b4b`; agterm's `HtmlOverlayTheme.init` and `stylesheet(themed:)`). Settled by the two, not checked by the review.
2. What closes the first "Done when" line of `task.md`, the board in agterm under Nord and Catppuccin Latte (task 2, "What the plan does not verify"). Repaired once (`c4475d4a7`: the server reason went, the pictures are named as Chromium's with agterm's stylesheet), then held twice. A design choice: the plan's position, that the approved criteria are the contract (Lem's `SKILL.md`), task 2 checks their values with agterm's own stylesheet text, and the live look is the owner's at the merge agent's call (`prompts/merge.md`, "a look that only the owner can give"); the reviewer's position, that the Chromium pictures do not close that line and only the owner's live check in agterm does (`task.md`, "Done when"; `prompts/merge.md`, the call for an observation the evidence cannot settle). Decision 2 of the task's log, by the personas: A, the plan as it stands (the developer, sure; the teammate, leaning; the gate held it).
3. No case shows that a file page takes Lem's rule for the logo where agterm's rule differs (decision 2). Settled: task 2 opens the hand-over as a file under Hot Dog Stand `#ea3323`, dark by agterm's rule (Rec. 601 0.407) and light by Lem's (WCAG 0.200) (`e58da7e4e`). Settled by the two, not checked by the review.
4. The number on a fill of `--you` (`board.css:110`, `:433`) keeps Lem's fixed ink, which no criterion names (decision 4). Refuted once, then repaired at the cause (`ee6d5cb3b`: a token `--on-you`, `#1d1a12` in Lem's palettes and the theme's background in agterm), then held. A design choice: the plan's position, the theme's background as the ink, as a terminal draws in reverse video (3:1 or more against slot 3 in 744 of agterm's 820 themes, measured by the defender on 2026-12-05); the reviewer's position, the theme's foreground, by criterion 1's "the text is the theme's foreground" (3:1 or more in 103 of the 820; under Nord `#d8dee9` on `#ebcb8b`). Decision 3 of the task's log, by the personas: the theme's background, the plan as it stands (the developer and the newcomer, both leaning; the gate held it and added a fourth option, the number in slot 3 with no fill, which no persona took).
5. No test checks a surface, a line or a quieter text (criterion 1). Settled: the Nord and Latte cases check a card's fill, its line and a dim text by their mixes (`fcc8374b8`). Settled by the two, not checked by the review.
6. The stand-in set inline properties on `<html>`, so a refresh that drops agterm's style element would pass (decision 6). Settled at the cause: the stand-in prepends agterm's own `style#agterm-theme`, and a theme change reaches only the next load, as agterm's `applyTheme` (`af71d444e`). Settled by the two, not checked by the review.
7. Nothing checks criterion 5 after the system changes its scheme (decision 7). Settled: a case turns the system light with no reload and finds Lem's `#fbf9f5` (`3ea323f30`). Settled by the two, not checked by the review.
8. A body color under the one-workspace fixture proves nothing about the workspace list or the switcher (criterion 7). Settled: the list on `two_machines`, the opened switcher on `joined_board` (`46a0888a8`). Settled by the two, not checked by the review.
9. The folded dot's new label named only a pull request that is not green, while `signed` sets it for every part in the owner's look (task 3). Settled: the label says that something in the column is marked for the owner (`f82f8436a`). Settled by the two, not checked by the review.

Mechanisms that repairs added:

- The fallback of each slot's `var()` (question 1): a layer over decision 3, which rests on criterion 2 and the owner's slot mapping in the directions; the reviewer's word: closed, layer over decision 3.
- The stand-in's style element and its theme read from `sessionStorage` (question 6): decision 6 changed; the reviewer's word: closed, at the cause.
- The token `--on-you` (question 4): decision 4 changed, which rested on the planner's choice only; the reviewer held it as a design choice.

No question was raised after the first turn, and no addition was refused as unpriced.

What changed in the plan, by question and by task:

- Decision 3 (question 1): the fallbacks. Task 1.
- Decision 4 and task 1 (question 4): `--on-you` and the two rules of `board.css` that read it.
- Decision 6 (question 6): the stand-in. Task 2.
- Task 2: the surfaces, the line and the dim text (question 5); the list and switcher fixtures (question 8); the system's change of scheme (question 7); the hand-over as a file page under Hot Dog Stand (question 3).
- Task 3 (question 9): the label of the folded dot.
- "What the plan does not verify" (question 2): the reason, and the words the report uses for the pictures.
