# The README opens with the problem Lem solves

careful: no. The one topic in reach is "A change bends a ruling of the owner": this plan keeps each README ruling of `docs/rulings/rulings.md` ("The README, the guides and the logo"), criterion 8 names them, and the change is one text file with no code.

## Acceptance criteria

Size: full, because the pitch gets four new parts, a chart, two pictures and a table, and the owner's README rulings bound each one.

1. Under the logo, the title "Lem" has one line under it, "Come back to a reviewed pull request.", the same line as on Lem's website.
   - no test: a sentence of the README, which no topic and no compatibility rule reaches.
2. The part "The problem" states the problem in the words the owner approved for the landing page: a newcomer reads "A lone coding agent writes the code, tests it and calls it done. You become the only reviewer, and every doubt waits for you." or the same words in a shorter form, with no new claim.
   - no test: a sentence of the README, which no topic and no compatibility rule reaches.
3. The part 'The problem' has a small chart that GitHub draws: on one side a single agent writes, tests and approves its own work, and on the other side Lem has a second agent review the change.
   - no test: GitHub's render is seen only on the pushed branch, in the look of criterion 9. No picture: only GitHub draws the README's chart (the docs site does not build the README), and it draws the branch only after `lem land propose` pushes it; the landing's session looks at the chart on GitHub there, before the merge.
4. "How Lem helps" has short lines, each saying what Lem does and which command or step does it, with a link to that step's docs page, then a light and a dark picture of the board with a caption that says it shows demo data.
   1. A visitor with GitHub in the light theme sees `docs/assets/screens/board-light.png`.
   2. A visitor with GitHub in the dark theme sees `docs/assets/screens/board-dark.png`.
   3. Under it he reads a caption that says the board shows demo data.
   - no test: GitHub's render is seen only on the pushed branch, in the look of criterion 9. No picture: GitHub picks the light or the dark picture of the README only on its own render of the pushed branch, which comes after `lem land propose`; the landing's session looks at both themes on GitHub there, before the merge.
5. The part 'What you use it for' is a four-row table (a typo, a feature, no time, a Linear ticket), and each row shows a command that works in the current Lem and what it gives back, for example `/lem new <request> --auto` gives a pull request that lists each decision taken for you.
   - no test: a table of the README, which no topic and no compatibility rule reaches; the writer checks each command against `docs/index.md` and `docs/tickets.md`.
6. The part "A task from start to end" shows the same short example talk as the docs home page and says it is an illustration, not a real run.
   - no test: a text of the README, which no topic and no compatibility rule reaches.
7. The text above `## Install` holds about 250 words, counted without the chart and the picture markup: a newcomer scans it in about one minute and reaches the install steps.
   - no test: a count of one file, which the writer's report gives with its command.
8. The README keeps the owner's rulings on it: ASD-STE100, no run of Lem reported (no count of tests or pull requests, no pySilver/lem#355), no operating system named, no history and no reasons, and no word only Lem uses as a noun.
   - no test: the review reads the diff against these rulings, and the landing's note names each sentence over 25 words (`tests/sentences.py`).
9. The README reads correctly on GitHub's render at a desktop width and at a phone width of 390: the chart draws, the pictures show, and the table fits or scrolls.
   - no test: GitHub draws the README only on the pushed branch, so the look comes after `lem land propose` and before the merge. No picture: no builder pushes the branch, and nothing here draws the README as GitHub does; the landing's session looks at the branch's README on GitHub after `lem land propose`, at a desktop width and at 390, light and dark, before the merge.

## Tasks

1. **The pitch of `README.md`** (documentation task, the writer). Serves criteria 1 to 8. Files: `README.md` only, the part from `# Lem` down to the line before `## Install`. The parts from `## Install` down stay as they are.
   - The order: the title and its one line (criterion 1); `## The problem` with the two sentences of criterion 2 and the Mermaid chart of criterion 3; `## How Lem helps` with its short lines and links, then the board picture and its caption (criterion 4); `## What you use it for` with the table of criterion 5; `## A task from start to end` with the talk of criterion 6; then the bold line that points to the site, before `## Install`.
   - The problem's words are those criterion 2 quotes (decision 6), not the landing page's words of now.
   - The picture names `assets/screens/board-light.png` and `assets/screens/board-dark.png`, the real files: `docs/assets/screens/board-*.png` are git links to them (decision 7). Copy the `<picture>` form of `docs/index.md`, with its alt text and a `width` that lets the picture shrink on a phone.
   - Today's line "For a developer who works alone, and for a team on Linear or GitHub Issues." leaves the place under the title (criterion 1 allows one line there). It may go into `## What you use it for`.
   - The chart: a `mermaid` flowchart, every node's and edge's text in double quotes, no `#` and no `;` in a text (`skills/lem/prompts/writing.md`, "The flowchart"; `AGENTS.md`, "Documentation describes the current state"). About a dozen nodes at most.
   - The table's four rows and their commands come from `docs/index.md` ("What you type") and `docs/tickets.md`: a typo and a feature with `/lem <request>`, no time with `/lem new <request> --auto`, a Linear ticket with `/lem new ABC-12`. Each row says what the developer gets back, true of the docs as they are.
   - Each line of "How Lem helps" links the docs page of its step on the site (`https://pysilver.github.io/lem/docs/PAGE/`), as the README's links do today.
   - The talk is the `text` block of `docs/index.md`, "How a task goes", word for word, with a line that says it is an illustration, not a run.
   - The count of criterion 7: the words above `## Install`, without the `mermaid` block and the `<picture>` markup, with the command that counted them in the report. About 250; the talk counts.
   - The rulings of criterion 8, and the sentence check: no sentence over 25 words by `tests/sentences.py` (`long_of("README.md", text)`), 20 at most in an instruction. No word only Lem uses as a noun ("seat", "ask", "track" as a noun of its own, "breaker"). No operating system, no count of a run, no date, no "now" or "before".

## Decisions

- 6: the problem's words are those criterion 2 quotes. It assumes the owner's approval of criterion 2, given after the code check showed him the landing page's new words, holds them.
- 7: the picture names the real files under `assets/screens/`. It assumes GitHub may show a git link as its path text; the real file shows the same picture either way.
- The plan has one task, the documentation task, so the writer starts and no builder and no tester start (`stages/build.md`, step 4).

## Not verified

- Criterion 9, and the draw of the chart (3) and of the pictures (4) on GitHub: nothing in this repository draws the README as GitHub does, and the site does not build it. The landing's session looks at the branch's README on GitHub after `lem land propose`, at a desktop width and at 390, light and dark, before the merge.
