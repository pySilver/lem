# An explainer at each approval, kept in the task

careful: yes, because "A decision that is the owner's is taken without him, or one taken for him is missing from the pull request he reads" is in reach of task 5 (the short body of the pull request), and "A pull request says green when it should not" and "The landing lets through a change that should not land" are in reach of task 4 (the landing makes a page before every proposal and a merge that is his takes it).

Source: Part 3 of the owner's approved plan, `.claude/reviews/2026-12-07/plan-one-contract.md` (as it stands since 14:40 CET, 2026-12-07), his notes in `~/.plannotator/claude-code-mod/1fe25c0b-d7fa-4454-920a-d8d7ebf0852c/1796642334666-2-be6871/feedback.md`, and the inventory `.claude/reviews/2026-12-07/contract-inventory.md`, item 16.

## Acceptance criteria

Size: full, because it changes the asks, the Inbox messages of a breaker, a plan and a merge, the landing, the pull request, the board and `lem doctor`.

1. Each question page the owner gets has an explainer page made for it before it reaches him. A question without one is stopped and never shown to him. A plain yes/no or a question for his own words needs no explainer.
   1. The interview of gift-note-in-export has three questions ready.
   2. The session makes `explainer/interview-1.html` in the task's folder.
   3. The page of the three questions opens over the session.
   4. Had the session made no explainer, no page would open, and the session would say in one line what is missing.
2. A question page shows one line with the explainer's link and path under its title, and then the questions. In the Inbox the same message also carries the explainer as an attachment that he can open on his phone.
   1. The criteria of gift-note-in-export wait for his yes in the Inbox.
   2. The message starts with one line: "Explainer:", the link and the path of `explainer/criteria-1.html`.
   3. The page is attached to the message; the questions follow.
3. When a task stops for the owner (a safety stop or a plan for him to read), Lem makes that stop only with an explainer page, and the message he gets opens with its link and carries the page.
   1. Safety stop 1 of gift-note-in-export trips.
   2. Without an explainer, the stop is refused; with `explainer/breaker-1.html`, the task stops.
   3. His Inbox message about the stop opens with that page's link and carries the page.
4. Before a pull request opens, Lem makes its explainer page and a readable picture of it for that exact commit. It posts the picture as one comment, which the picture of a newer commit replaces, and names the page's path in the body. A proposal with no page or no picture is refused. When the merge is his to make, his merge question goes out at once with that same page attached.
   1. Commit a1b2c3d of gift-note-in-export passed its checks and its review.
   2. Lem makes `explainer/a1b2c3d…/explainer.html` and its picture.
   3. Pull request 42 opens with one comment that holds the picture, and its body names the page's path.
   4. A new round proposes commit e4f5a6b: the old comment goes, and one comment holds the new picture.
   5. The merge agent calls the owner; his Inbox question goes at once, with the page attached.
5. The pull request body opens with the decision (green or not green, and what the owner must do), then five lines of results at most, then the explainer pages. Each decision that no person took sits in a closed fold named "Decided without a person", with its story. `merge-review.md` takes the same order.
   1. Pull request 42 is not green: a decision of the dialectic.
   2. Its body opens with "Not green" and the reason, then four lines of results, then the paths of `explainer/criteria-1.html` and of the merge page.
   3. The decision of the dialectic is in the fold "Decided without a person", with its story.
6. Each explainer holds its Markdown version for agents, in a fold the owner can open and copy; Lem reads that Markdown back out of the file, word for word. Example: a page whose Markdown is "# The criteria of gift-note-in-export" gives back that text, also when it holds `<` and `&`.
7. The task's panel on the board lists its explainer pages, newest first, each with its title and what it is for (interview, criteria, question, safety stop, plan, merge); a click opens the page over the board with a way back, and "Copy path" copies the full file path.
   1. The owner opens the panel of gift-note-in-export.
   2. He sees "Explainers": the merge page, the criteria page, the interview page.
   3. A click on the criteria page shows it over the whole board, with a way back.
   4. "Copy path" puts `/Users/…/.lem/state/tasks/gift-note-in-export/explainer/criteria-1.html` on his clipboard, on the Mac and on his phone over the tailnet.
8. When the skill plannotator-visual-explainer is not installed, `lem doctor` shows a red "required" row that says what the skill does, the one command that installs it and where it goes; a task that reaches a question page without the skill stops before the page, and the session says in one line that the skill is missing and to run `lem doctor`.
   1. The owner's Mac has no such skill.
   2. `lem doctor` shows the row as missing and required, with the install line.
   3. A task reaches its criteria page: no page opens, and its session says that the skill is missing and to run `lem doctor`.
9. Settings have no way to turn explainers off. An old `branch.explainer = false` line still loads for one release and does nothing, and `lem doctor` says it is ignored and can be removed.
10. The pages of release 0.4.26 still work: an `explainer/TIP/explainer.html` with its `explainer.json` made by 0.4.26 shows on the board and goes with his merge question. A pull request that 0.4.26 opened keeps its body and gets no picture until its next proposal, which takes the new body and its picture.

## How it works

```mermaid
flowchart TD
  A["A step needs the owner's answer"] --> B{"A page, or a line?"}
  B -->|"a line"| L["The line goes as today, with no explainer"]
  B -->|"a page, a breaker, a plan"| C["The session or the lead makes explainer/KIND-N.html"]
  C --> D["lem keeps it, with its Markdown inside"]
  D --> E["The question opens with its link and path"]
  P["A tip passes its checks and review"] --> Q["A builder makes the tip's page and its PNG"]
  Q --> R["The pull request opens: a comment with the PNG, the page's path in the body"]
  R --> S{"Is the merge his?"}
  S -->|"yes"| T["His question goes at once, with the same page"]
  S -->|"no"| U["The merge agent merges"]
  E --> V["The board lists every explainer of the task"]
  R --> V
```

## Tasks

1. **The explainer file.** A command, `lem task explainer SLUG --kind interview|criteria|question|breaker|plan --page HTML --markdown MD`, puts the Markdown into the page in a fold before `</body>` (agdoc's form: a `<details>` with a read-only `<textarea>`, between two marker comments, the text HTML-escaped), writes it as `explainer/KIND-N.html` in the task's folder (N the next free number of that kind; for a breaker, its number), and prints its name, its absolute path and its board address. It refuses a page with no `</body>`, an empty Markdown, and a page that is not HTML. One function reads the Markdown back out of a page. `lem land explainer SLUG --tip TIP --made` takes `--markdown MD` and puts it into `explainer/TIP/explainer.html` the same way, and refuses `--made` without it; `explainer.json` keeps its form. The board address of an explainer is one function here, which task 6 serves. `lem doctor`: the skill's row becomes required, used for "the explainer page of each approval and of each pull request". `branch.explainer` stops doing anything: the key still loads for one release, nothing reads it, and `lem doctor` says it is ignored and can be removed, after the precedent of the parked `[auto_pick]` (`src/lem/settings/personal.py`, `src/lem/cli/doctor/old_settings.py`). Criteria 6, 8 (the row), 9. Files: `src/lem/cli/task/`, `src/lem/app/tasks/`, `src/lem/model/landing/explainer.py`, `src/lem/cli/land/explainer.py`, `src/lem/app/landing/explainer_*.py`, `src/lem/cli/doctor/plannotator_words.py`, `src/lem/cli/doctor/explainer.py`, `src/lem/cli/doctor/old_settings.py`, `src/lem/settings/personal.py`, `src/lem/settings/effective.py`, `src/lem/app/owner/merge_bases.py`, `src/lem/app/owner/merge_look.py`, `src/lem/model/owner/looks.py`, `tests/unit/`.
2. **The asks carry their explainer.** `lem ask put` takes `--explainer NAME` (a name task 1 printed); an ask of kind page, and `--criteria` of the standard track, that will reach the owner (a talk or the Inbox) is refused without it (`explainer-missing`, its fix naming `lem task explainer` and `lem doctor`). A task that goes alone sends nothing, so it needs none. The stored question gets one line under its title: "Explainer:", the board link and the absolute path; an Inbox ask attaches the page (`Ask.attachments`, as the criteria's copy is attached today). The texts: `skills/lem/harness/claude-code/ask-owner.md` and `skills/lem/stages/interview.md` say who makes the page (the task's session, with `load-skill` of plannotator-visual-explainer: the decision first, one story in steps, charts, the reasoning folded, then its Markdown) and pass it. The session makes the page before it puts the ask, so a refusal comes only when it cannot (the skill is missing); each question still holds its whole context, so the owner can answer from the question page alone. Criteria 1, 2, 8 (the refusal at the put). Files: `src/lem/cli/ask/put.py`, `src/lem/app/asks/`, `src/lem/model/asks/`, `src/lem/records/asks.py` only if a key is added beside the old ones, the two texts, `tests/unit/`.
3. **A breaker and a plan to read carry their explainer.** `lem decisions breaker` and `lem task plan-waits` take `--explainer NAME` and refuse without it. The board server's Inbox message for each finds the newest `explainer/breaker-N.html` for breaker N, or `explainer/plan-N.html`, attaches it (`Material.files`, as `prepare.merged` does) and opens with the line "Explainer:", its link and path. The lead makes the page before it records the stop, and no builder works meanwhile: the refusal never lets a build go past a safety stop. The page stays in the task's folder and goes into no commit. The texts: `skills/lem/stages/breaker.md` and `skills/lem/stages/plan.md`, step 3. Criterion 3. Files: `src/lem/cli/decisions/breaker.py`, `src/lem/app/decisions/breaker.py`, `src/lem/cli/task/plan_waits.py`, `src/lem/app/tasks/plan_*.py`, `src/lem/addons/inbox/prepare.py`, `payload.py`, `breaker_parts.py`, `summary.py`, the two texts, `tests/unit/`.
4. **Each pull request gets its explainer before it opens.** The landing starts the explainer's builder for the tip it will propose, after the review and before `lem land propose` (`lem land next` names the step; the builder's job is `skills/lem/prompts/landing.md`, "The explainer page", which now also writes its Markdown and takes one PNG of the page with `take-screenshot` as `explainer/TIP/explainer.png`, with nothing private in it: the picture is public in a public repository). `lem land propose` refuses a tip with no page or no picture, and after the pull request opens or updates runs `gh pr comment N --attach "PNG#ALT"` once for the tip; a newer tip's comment replaces the older one, which Lem deletes by its comment id (`gh api`), never by `--delete-last`, which takes the last comment of the account. A pull request that 0.4.26 opened gets its new body and its picture at its next proposal. His merge question takes the page that exists: the 20-minute hold, `LIMIT`, `holds` and the server's held rows go, and the `Missing:` line stays for a page given up. The texts: `skills/lem/stages/land.md`, `skills/lem/stages/land-owner.md`, `skills/lem/prompts/landing.md`. Criteria 4, 10. Files: `src/lem/app/landing/`, `src/lem/model/landing/`, `src/lem/addons/inbox/explaining.py`, `snapshot.py`, `prepare.py`, the adapter that runs `gh`, the three texts, `tests/`.
5. **The short pull request body and merge review.** The body's order: the decision (green or not green, the reasons, what the owner does), the results in five lines at most, the paths of the task's explainers (absolute), then the request, the criteria, the checks and every decision that no person took in closed `<details>` folds (that one named "Decided without a person", with each story), so that none is dropped. `skills/lem/prompts/merge.md` and `src/lem/app/landing/merge_brief.py` give `merge-review.md` the same order, the Verdict, Base and Gap lines unchanged where code reads them. Criterion 5. Files: `src/lem/app/landing/pr_*.py`, `src/lem/model/landing/green.py` only for words, `templates/pr.md.j2`, `skills/lem/prompts/merge.md`, `src/lem/app/landing/merge_brief.py`, `tests/unit/`.
6. **The board shows the explainers.** The task's panel gets a list "Explainers" of every `.html` under `explainer/` (both forms), newest first, with the page's `<title>` and its kind; a click opens a view over the whole board (the address of task 1) with the page in the sandboxed frame of `taskfiles.raw`, a way back, and "Copy path" with the absolute path, which works over plain HTTP on the tailnet too (no `navigator.clipboard` alone). Pictures for the report: the panel and the view, desktop and 390 px. Criteria 7, 10 (the board). Files: `src/lem/board/views/`, `src/lem/board/own_routes.py`, `src/lem/board/templates/`, `tools/board-kit/controllers/`, `skills/lem/assets/board.css`, `skills/lem/assets/vendor/board-app.js` (built), `tests/`.
7. **The documents and the rulings.** `docs/install.md` (the skill is required), `docs/merge.md`, `docs/phone.md`, `docs/when-lem-needs-you.md`, `docs/settings.md` (`branch.explainer` ignored) and any other page that names the explainer say the new state. `docs/rulings/rulings.md`: the bullet "A page that needs his read is a short, beautiful explainer with charts ..." takes his words of Part 3 (an explainer made with plannotator-visual-explainer at each approval and each pull request, kept in the task, with its Markdown inside); the bullet "agterm, the mailbox chat, revmux and Plannotator, with its Inbox, are required" names plannotator-visual-explainer among the required tools. No criterion.

Order: 1, then 2 and 6 at once (no common file), then 3, 4, 5, 7.

## Decisions the plan takes

- Which questions get an explainer: every page ask that reaches him, a breaker, a plan, and each pull request; a line gets none (decision 5; his note "unless it's really simple questions").
- The files: `explainer/KIND-N.html` for the new kinds; the merge page keeps `explainer/TIP/explainer.html` and `explainer.json`, so no record changes form (decision 6).
- `branch.explainer` is ignored for one release, and `lem doctor` says so (decision 7).
- One picture comment for each pull request, which a newer tip replaces (decision 12); a pull request of 0.4.26 takes the new form at its next proposal (decision 13); a missing skill stops a task at its page or its proposal, never at its start (decision 14).
- Every pull request gets its page and a PNG comment (decisions 10 and 11, from the plan's text as it stands).
- One plan of seven tasks on one branch (decision 9).
- The page of an ask is made by the task's session itself, of a breaker or a plan by the lead, of a pull request by a builder: the session already holds the questions, and the landing's builder keeps the diff out of the session's context.
- The texts stay under `tests/unit/texts/word_limits.toml`: a text that gains a sentence loses one.

## What it will not verify

- How Plannotator draws an HTML attachment in the Inbox on the phone: Plannotator is not in this repository. The tests check what Lem sends.
- The look of a page that plannotator-visual-explainer makes: it is the skill's. The tests check the fold of its Markdown and the refusals.
