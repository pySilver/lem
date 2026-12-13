# The landing page sells Lem in its own design

careful: yes, because the change reaches the topic "A change bends a ruling of the owner": the page's word bound guards the ruling "the landing page holds no guide text of its own" (`docs/rulings/history.md`), and `README.md` carries the rulings on its opening sentence about agterm, its ASD-STE100 form and "no report of what ran".

## Acceptance criteria

Size: full, because the landing page gets new sections with their figures, and `README.md` and many docs pages change with it.

1. The landing page's headline is "Come back to a reviewed pull request.", and under the install lines its sections come in this order: "Leave routine decisions to Lem", "Who checks the work", "Lem builds Lem", "Run several changes at once", "What waits for you", "The docs", then the footer.
   1. A visitor opens https://pysilver.github.io/lem/.
   2. The headline says "Come back to a reviewed pull request."
   3. Under the install lines, the line "All 1,740 tests passed on this pull request. Lem still said not green." links to the section "Lem builds Lem".
   4. In that section, a click or a tap on "What the reviewers caught" opens the case of pySilver/lem#355, and a second one closes it.
   - no test: the copy and the order of a hand-written page, which the look of criterion 2 shows; no topic and no compatibility rule is reached.
2. At the widths 375, 390, 430, 768 and 1440 pixels, in the light and in the dark theme, every part of the page reads clearly, the large picture at the top never covers the header, every figure follows the chosen theme, and no text runs out of its box.
   1. A visitor with a dark system theme opens the page on a phone 375 pixels wide.
   2. The mark, the word "Lem", the links Docs, Install and GitHub and the theme switch read clearly above the large picture, with no part of the picture over them.
   3. Each figure of the new sections uses the night colors of that picture, and no line of text runs out of its box or under another part.
   4. The visitor picks "light" on the switch, and every part, the figures too, takes the day colors.
   - no test: a look at the built page; the screenshots of each width and theme go into the report.
3. The landing page keeps the three install lines of `docs/install.md`, and links each page of the docs: the line `brew install pySilver/tap/lem` comes first, and "How a task goes" leads to `docs/flow/`.
   - no test: caught by test_the_landing_pages_install_lines_are_those_of_the_install_guide and test_the_landing_page_links_each_page_of_the_docs_and_holds_no_guide_text in `tests/unit/guides/test_home.py`, run with `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_home.py`
4. The landing page names agterm once, in the requirements line under the install lines, which also says that Lem needs a Mac; everywhere else it says "a terminal session", and it names Claude Code and Codex only in the install lines, the requirements line and the links to the docs.
   - no test: a text check of one page, which the review reads in the diff; no topic is reached.
5. Each claim on the landing page is checked against the branch the change merges into; a claim that is true there stays, and a claim that is not true comes off the page with its part of the picture, and the pull request lists it.
   1. The page says "Lem has merged at least 202 pull requests into its own main."
   2. On the branch the change merges into, the count of merged pull requests of Lem is 202 or more, so the line stays.
   3. A claim such as "A reviewer can read the diff while your checks run", whose proof is not on that branch, comes off the page, and the pull request lists it under the claims it dropped.
   - no test: the claims are checked one by one against the base, and the check goes into the task directory as `claims-check.md`.
6. `README.md` describes only what is true on `main`, in the project's plain controlled English, names agterm once, in one Install sentence that says Lem is a plugin that works closely with agterm and what else it needs, names no operating system, and quotes no single pull request and no count of merges.
   - no test: a text of one page, which the review reads in the diff against the rulings on the README.
7. A docs page changes only where a sentence is false or undersells what the branch the change merges into already does: a fix for something already merged goes in, in the docs' plain controlled English; a fix that depends on work not yet merged waits; each page keeps its own words about agterm; and the task's report lists each sentence it changed and why.
   1. `docs/flow.md` says "Claude Code compacts", which is false on that branch, so it takes a true sentence.
   2. The task server-takes-the-front-of-the-merge-line is not merged, so `docs/board.md` keeps "The server does not rebase a branch".
   3. `docs/install.md` names agterm in its own steps, and those words stay.
   - no test: text of the guides; the docs build with `--strict` shows a broken link or anchor.
8. The landing page stays one hand-written page: its two files, `landing/index.html` and `landing/style.css`, which the site's workflow copies, the pictures and the switch of `docs/assets/`, the tokens and the fonts of `landing/style.css`, no framework and no build step; its motion is CSS only and stops when the system asks for reduced motion.
   - no test: the review reads the diff for a new file, a font, a color family or a script; no topic is reached.
9. Without a click, the landing page shows that Lem calls the developer into a session only at a few steps, so he never jumps between sessions to follow a task, and that each decision reaches him as one short page with the decision first, easy to read and to understand, so he never approves blind.
   1. A visitor reads the page down to "What waits for you" at 390 pixels.
   2. A part of the page says that Lem asks for him at few steps and that he does not jump between sessions to follow a task.
   3. A part of the page says that each decision comes to him as one short page with the decision first, which he can read and understand before he says yes.
   4. Each of these lines has its proof on the branch the change merges into, as criterion 5 says.
   - no test: the copy of a hand-written page, which the look of criterion 2 and the check of criterion 5 show.

## Tasks

The owner's word of 2026-12-13 sets the order: the README and the docs first, and the port only when `status.txt` in `site-copy/`, the folder above `prototype/`, says `revised-2` (it does since 2026-12-13) (the prototype then holds his two aims of criterion 9).

1. **The documentation** (criteria 6, 7), by the writer, first. `README.md` takes the rows of `docs-made-false.md`, part "On main", "README", within the rulings on the README (plain controlled English, ASD-STE100; no report of a run; an example no run produced says it is an illustration; no operating system: the row "Install the app once on your Mac" loses "on your Mac"), with agterm in one sentence of its Install section that says Lem is a plugin that works closely with agterm; the place of that ruling in `docs/rulings/history.md` ("The README says a plugin that works closely with agterm") then names `README.md` (its Install section) in place of its opening, and no other word of that file changes. The docs pages take the rows of "On main" and the rows of "Conditional changes" by criterion 7, each checked against the base first; the pages keep ASD-STE100 and their own words about agterm. The writer's report lists each sentence it changed, with its file and why. `.venv/bin/zensical build --clean --strict` passes. Files: `README.md`, `docs/rulings/history.md`, the pages of `docs/` that `docs-made-false.md` names.
2. **Port the prototype into `landing/`** (criteria 1, 2, 3, 4, 8, 9), only after `status.txt` says `revised-2`. Tests after: the tester's change is the bound of an existing test, whose number the ported page decides. The prototype is `.claude/reviews/2026-12-12/astra-deep-review/site-copy/prototype/` of the main checkout (git ignores it; read it there, copy nothing else from that folder). `landing/index.html` takes its body; the sections and their order are criterion 1's, not the prototype's: at `revised-2` the prototype opens with "Keep your place" (`#focus`) and "See what your yes means" (`#approve`), and no section is headed "Leave routine decisions to Lem". So the first section under the install lines takes that heading and holds the matter of both (the two aims of criterion 9, which the fourth addendum of `brief.md` lets be "one section or two ... near the hero"), each of the two old headings an `h3` inside it, and then come "Who checks the work", "Lem builds Lem", "Run several changes at once", "What waits for you" and "The docs". `landing/style.css` takes its part under the comment "Prototype additions" after the existing rules, which stay as they are. The requirements line says that Lem needs a Mac (criterion 4). The line of criterion 9's step 3 says only what the records hold: the criteria, a stop (a breaker) and a pull request each come with a short explainer page, the decision first, one case in steps and the reasons folded (`docs/when-lem-needs-you.md`, "The explainer page"); each question with options gives its context, one case in steps and its options in the message itself ("A question with options"); the fast track's go is one line in the terminal (`skills/lem/stages/start.md`, step 4). "Each decision" on the page names that set by its words, and no sentence says that every question is a page. Each `https://pysilver.github.io/lem/docs/...` and `https://github.com/pySilver/lem/blob/main/docs/...` link becomes the relative link `docs/NAME/` (with its anchor), each `../../../../../../docs/assets/` path becomes `docs/assets/`, and the anchors must exist on the built docs. Build the site as `tests/unit/guides/built.py` does and take the screenshots of criterion 2 (10 shots, plus the opened case at 390 and 1440 in both themes) into the task directory's `media/`, with a headless Chromium on `--use-mock-keychain` and a throwaway `--user-data-dir`, removed after. Files: `landing/index.html`, `landing/style.css`.
3. **The test's bound** (criterion 3), by the tester after task 2. `LANDING_WORDS` in `tests/unit/guides/test_home.py` takes the ported page's count of visible words with a margin of about ten percent, and its comment says why; the link test compares each `docs/` link without its `#anchor`, so a link to `docs/flow/#the-fast-track` counts as the link to `docs/flow/`. Files: `tests/unit/guides/test_home.py`.
4. **Check every claim against the base** (criteria 5, 9). A builder fetches origin's `main` and checks each line of the page against its row of `claims.tsv` in the prototype's folder of the main checkout: the record (a file and line, a command, a pull request) must hold on `origin/main`. A claim that fails leaves the page with its part of the figure; the builder writes `claims-check.md` in the task directory: each claim, its row, what it ran, holds or dropped. Tests after: no test is written for it. Files: `landing/index.html`.

## Decisions of the plan

- **The word bound rises with the page.** The ruling of 2026-11-27 is that the landing page holds no guide text; the bound of 240 words is how a test holds it. The owner's ask ports a page of 667 visible words (the prototype, counted with the test's own `visible()`), each a pitch line that links to a guide, so the bound moves to the ported count with a margin and the guard stays. It rests on the owner's ask and his picks, quoted in `brief.md` of the prototype's folder.
- **agterm in the README.** The owner's note of 2026-12-13 asks for agterm once, where the install needs it; the ruling of 2026-11-18 says the README says a plugin that works closely with agterm. One sentence of the Install section says both, and only the place of that ruling in `docs/rulings/history.md` moves. It rests on the two texts, which this sentence both keeps.
- **The Mac on the page, not in the README.** The ladder settled it (the personas, then the dialectic): the landing page's requirements line says Lem needs a Mac, since no ruling names an operating system for the page; the README names none, by its ruling in `docs/rulings/history.md`.
- **Product names.** The owner's note 4 keeps Codex and Claude Code to the install lines and the links to the docs; the requirements line under the install lines, which says where to run the lines and links "Set up Codex", is part of the install. Plannotator leaves the landing page and the README with the line "Plannotator is where you answer"; the Inbox is named through the link to the phone page.
- **The README reports no run.** The rulings say the README and the docs report no run; the landing page carries the case of pySilver/lem#355 and the count of merges on the owner's pick Q4-B, and the README does not.

## What it will not verify

- The published site: a release publishes it, so the look is on the site built in the worktree.
- A visitor's response, or any speed: the prototype's report says no record shows either, and the page claims neither.

## The bar

- tests/unit/guides/test_home.py: `LANDING_WORDS` rises from 240 to the ported page's count with a margin, because the owner's ask ports a page of 667 visible words; the test still fails a page that grows a guide's paragraph past it.
