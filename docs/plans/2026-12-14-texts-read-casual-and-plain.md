# Lem's flow pictures are clean drawings, and its texts speak to you in one friendly voice

careful: no. The ASD-STE100 ruling stays, the README still shows a small flowchart (now a drawing), the rule that each chart label is quoted stays for the charts of plans and task documents, and the writer seat is no setting of the checks, the topics or who lands; the edit of `.lem/settings.toml` still gets the landing's full review by the landing's own rule.

## Acceptance criteria

Size: full, because the change redraws two flow charts, proofreads every published text and moves the documentation agent's seat and voice rule.

1. The flow chart of "How a task flows" (`docs/flow.md`) is an SVG drawing by Astra in place of its Mermaid chart, and it follows the site's light, dark and system switch: a developer on a 390 px phone in the dark theme sees the drawing with dark colors and reads each of its words with no zoom.
   1. The developer opens `docs/flow.md` on a phone of 375, 390 or 430 px, on a tablet or on a desktop.
   2. The site's switch is on light, dark or system.
   3. The drawing shows in the colors of that theme, and no word of it is cut or smaller than the page's small text.
   - no test: a picture of the docs reaches no topic of `flow.topics` and no compatibility rule; the writer's screenshots at the five widths in both themes are its proof.
2. The flow chart that the task readme-pitches-the-problem adds to `README.md` is an SVG drawing by Astra, in a light and a dark file: a reader whose GitHub shows the dark theme opens the repository's page and sees the dark drawing.
   - no test: a picture of the README reaches no topic and no compatibility rule; GitHub draws the README only on the pushed branch, where the landing looks at it.
3. Astra proofreads each page of `docs/` that the site builds, `landing/index.html` and `README.md`, and each text speaks to "you" in a friendly tone inside the ASD-STE100 limits: no contraction, no idiom, 25 words at most in a description and 20 in an instruction. The landing's "You don’t have to be your coding agent’s only reviewer." reads "You do not have to be your coding agent’s only reviewer."
   - no test: a change of words reaches no topic and no compatibility rule; `tests/unit/guides/test_home.py`, `tests/unit/guides/test_rulings_held.py` and `tests/unit/texts/test_word_counts.py` on the base already hold the words the texts must keep.
4. Later docs changes keep the same voice: `.lem/settings.toml` names `codex/gpt-6.3-astra:medium` as the writer seat, and the docs rules of `AGENTS.md` hold the voice rule of criterion 3, which the writer reads. A later task that changes `docs/install.md` gets `codex/gpt-6.3-astra:medium` from `lem seat show SLUG writer`, with `.lem/settings.toml` as its source.
   - no test: the writer seat is no setting of the checks, the topics or who lands, so no topic is reached; the seat's reading is the code of the base, which this change does not touch.
5. The texts stay inside their checks: `.venv/bin/zensical build --clean` builds the site with no error, and the word count of the landing page stays at 978 words or fewer, as `tests/unit/guides/test_home.py` asks.
   - no test: `tests/unit/guides/test_home.py` and `tests/unit/guides/built.py` on the base hold it, and the checks before the pull request run them.

## Tasks

1. **The site's Mermaid goes, and the writer seat is Astra** (builder, Opus). Serves criteria 1 and 4. Tests after: the change removes code that only the old chart used, and the suite on the base holds the build.
   - Remove the site's Mermaid parts, which no page uses once task 2 replaces the one chart of `docs/flow.md`: `docs/assets/vendor/mermaid.min.js` and `docs/assets/vendor/mermaid-LICENSE.txt`, `docs/assets/lem-chart-theme.js`, its line in `docs/assets/eslint.config.mjs`, the `--md-mermaid-*` block and the chart box style of `docs/assets/lem-site.css` (lines 66 to 77 and 155 to 163 on the base, with their comments that name the removed `tests/browser/test_site_charts.py`), the Mermaid loader of `overrides/main.html` and its docstring sentences, the `superfences` custom fence and its comment in `zensical.toml` (and the Mermaid words of its line 9 comment), and the part "The site's Mermaid" of `NOTICE`. Keep `pymdownx.superfences` itself when another fence needs it. Leave the Mermaid block of `docs/flow.md` as it is: task 2 replaces it.
   - In `.lem/settings.toml`, `[seats]`: `writer = "codex/gpt-6.3-astra:medium"`, with the comment above it kept true.
   - Proof: `.venv/bin/zensical build --clean` with no error, `.venv/bin/python -I -B tests --level unit tests/unit/guides`, and `node_modules/.bin/eslint docs/assets`.
2. **Astra draws the two flow pictures** (writer seat, Astra). Serves criteria 1 and 2.
   - `docs/flow.md`: the Mermaid block becomes a `<picture>` of two SVG files, `assets/flow-light.svg` and `assets/flow-dark.svg`, each linked into `docs/assets/` as `lem.svg` is (a git link `../../assets/NAME`), with a `<source media="(prefers-color-scheme: dark)">` that `docs/assets/lem-scheme.js` turns with the site's switch, and an `alt` that says the flow in words. The drawing shows the same steps as the chart of today: your request, the fast track's "Go?" with y, careful and n, the standard track's interview if needed, the acceptance criteria, the plan and build, one builder, the checks and review, the pull request. It is drawn for a narrow column: at 375 px no word is smaller than the page's small text and none is cut.
   - `README.md`: `assets/problem-light.svg` and `assets/problem-dark.svg` drawn again by Astra, the same two groups one above the other (one agent alone, and With Lem with its loop of review and repair), the `alt` kept true.
   - The palette is the site's (`docs/assets/lem-site.css`) and the landing's figures' (`landing/index.html`), and the drawings bring no web font.
   - Proof: `.venv/bin/zensical build --clean`, then screenshots of `flow/` on the built site at 375, 390, 430, 820 and 1440 px, in light and in dark, into `media/` of the task directory; and the README's two SVG files drawn at 390 and 1440 into the same folder. When the sandbox does not start a browser, the report says so, and the lead has a builder take the screenshots.
3. **Astra proofreads the texts and writes the voice rule** (writer seat, Astra). Serves criteria 3, 4 and 5. The documentation task.
   - Each page of the nav of `zensical.toml`, `landing/index.html` and `README.md`: a friendly tone to "you", no contraction (three on the landing on the base: lines 42, 161 and 220), no idiom, 25 words at most in a description and 20 in an instruction. Facts, commands, links and headings stay; `tests/unit/guides/test_rulings_held.py` names the words that must stay (the tool headings of Install, the Codex link under Recommended, "Lem needs agterm" in Overview).
   - `AGENTS.md`, its docs rule ("Documentation describes the current state"): the voice rule of criterion 3, and that a flow picture on the site or in the README is an SVG drawing in a light and a dark file of `assets/`; the sentence that each chart label is quoted stays, for the charts of plans and task documents.
   - Word counts: the landing at 978 words or fewer (`tests/unit/guides/test_home.py`); each guide under two times its line in `tests/unit/texts/word_limits.toml`, and no line or total moves.
   - Proof: `.venv/bin/zensical build --clean`, `.venv/bin/python -I -B tests --level unit tests/unit/guides tests/unit/texts`, and the look at the built site at 375, 390, 430, 820 and 1440 px of each page that changed, as task 2 says.

## Decisions

- The two writer runs. The owner picked "Astra writes" on the writer seat for both the drawings and the proofread; one run of both is too large for one context, so the writer seat takes tasks 2 and 3 as two runs, 2 before 3. Rests on: his pick in `directions.md`.
- The Mermaid parts of the site go with the one chart that used them (task 1). Rests on: no page of `docs/` other than `docs/flow.md` holds a chart (the scout's read), and the owner's word that each step removes what it replaces.
- The writer seat of this task is Astra only after the owner's two steps on this Mac: `lem settings set seats.writer codex/gpt-6.3-astra:high --local`, and the Codex rule `prefix_rule(pattern=["lem"], decision="allow")` in `~/.codex/rules/default.rules`. The seat is read from the main checkout's settings, so task 1's line takes effect only after the merge. Tasks 2 and 3 wait for these steps; task 1 does not.

## Not verified

- GitHub's draw of the README: only the pushed branch shows it, and the landing's session looks at it at 390 and at a desktop width, light and dark.
