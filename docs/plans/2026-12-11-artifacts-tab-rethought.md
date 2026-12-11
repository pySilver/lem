# The Artifacts tab is one page to read

careful: yes, because the owner called it careful (2026-12-11), and task 1 reaches the topic "A task's record is lost or wrong: its state, its decisions and its approved criteria": it changes what retention keeps of an old task's folder and of its `task.json` (`src/lem/store/retention/rules.py`, `KEPT` and `cleared`).

## Acceptance criteria

Size: full, because the Artifacts tab gets a new form drawn from three documents, the Overview changes its order, and retention keeps two more files.

1. The Artifacts tab of a task opens on one page to read, not on a list of files.
   1. The owner opens the Artifacts tab of `tests-only-for-a-break-worth-catching`.
   2. The first line is the merge review's verdict, "Verdict: call.", with its five facts (Checks, Criteria, Rebase, Review round, Not yet seen) as a strip.
   3. Then the request: the ask in his words and the outcome of `task.md`.
   4. Then its 8 approved criteria.
   5. Then its explainer pages as cards: the newest pull request page, the criteria page and the interview page. A click opens one over the whole board.
   6. The last line is the link "All 155 files".
2. The board draws the page from the task's own Markdown files, in the look of the explainer pages, with no agent run: each of the 166 landed tasks of this repository shows its page, also one that landed before this release.
3. The link "All N files" opens the list of all the task's files, and each file opens as it does today: from the page of `tests-only-for-a-break-worth-catching`, "All 155 files", then a check log under `checks/`, opens that log. A link of another tab to a file of the Artifacts tab, such as "Open merge-review.md on Artifacts", still opens that file.
4. A part that a task does not have yet shows one line in its place: a task that has no approved criteria yet shows its request, "No criteria yet" and "No merge review yet", and a task with no explainer page shows "No explainer page yet".
5. A document whose form the board cannot read in its parts shows as its plain text, whole, in its place, with its file name: a merge review with no "Verdict:" line shows its Markdown text where the verdict strip stands, and nothing of it is lost.
6. The Overview tab of a task shows the Explainers card first: the Overview of `tests-only-for-a-break-worth-catching` opens with its 5 explainer pages, newest first, before the verdict.
7. A task that ended more than `state.keep_days` ago keeps `criteria.md` and `merge-review.md` beside `task.md`, and its Artifacts page stays whole: with `keep_days = 30`, a task that landed 31 days ago still shows its verdict, its request and its criteria.
8. The page reads with no sideways scroll at the phone widths 375, 390 and 430, at a tablet's width and on a desktop.

## How it works

Each part of the page takes one of three forms.

```mermaid
flowchart TD
  A["The board draws one part of the page"] --> B{"Does the task have the file?"}
  B -->|"no"| C["One line in its place: No merge review yet"]
  B -->|"yes"| D{"Can the board read its parts?"}
  D -->|"yes"| E["The part in the look of an explainer"]
  D -->|"no"| F["The plain text, whole, with the file name"]
```

## How it holds the load

The page reads three documents of the task (`task.md`, `merge-review.md`, and `criteria.md` only for a draft) and the record that the panel reads already, whatever the count of files. Each document goes through the board's read of a task file, which reads no text over 300,000 bytes (`src/lem/board/views/folder.py`, `text_of`, `CAP`); such a document shows its file name and a link to the whole file. The explainer cards come from the folder's stats and titles that the Overview's card reads today (`src/lem/board/views/panel/explainers.py`, `explainers_of`). The count of "All N files" is the length of the list that the tab builds today (`src/lem/board/views/artifacts/listing.py`, `entries_of`), so the task of 3,221 files costs the page the same walk as the tab of today, and the list behind the link keeps today's speed.

## Tasks

1. **Retention keeps the two documents and the approved criteria** (criterion 7). `src/lem/store/retention/rules.py`: `KEPT` takes `criteria.md` and `merge-review.md` beside `task.md`, and the module's docstring says so. `cleared` keeps the approved criteria in `task.json`: the size, its reason, the parsed criteria, their chart and digest, and the approvals; the rest of `task.criteria` (the reads, the grilling, the red runs, the change, the rewrites) goes as today. Of `task.decisions` it keeps each criterion change recorded after an approval (`CriterionChanged`, which `src/lem/model/decisions/changes.py`, `changes_of`, reads), and every other decision goes as today: a landed task's contract is its newest approval with those changes applied (`src/lem/model/criteria/contract.py`, `mark`), and 2 landed tasks of this repository have such changes (`explainer-at-each-approval`, 10 approved criteria and 5 changes; `board-quirks-copy-mark-and-spacing`, 2 changes), so the criteria the page shows and the contract's mark are the same before and after the cut. Nothing else of `cleared` changes. The form of the record does not change, so the two-release rule holds with no new key; a record that an earlier retention cleared stays as it is. `src/lem/board/views/panel/folder_line.py`: the small record's words name its criteria and its merge review when the folder holds them (Lem's read O4a). `src/lem/board/views/panel/pruned.py`: the words of what went with the events say that the approved criteria stay, and that the personas' read, the approval's history and the decisions went (O13a); when the Criteria tab of a pruned task shows no criteria, its line says that the Artifacts page shows them. Read `src/lem/store/retention/activity.py` first: the example of the criterion is a task 31 days after its last event, not after its landing (O14a). Tests first: criterion 7 reaches the topic "A task's record is lost or wrong", so the tester writes a unit case before the code (an old landed task with one approval and one criterion added after it keeps `criteria.md`, `merge-review.md`, its approval and that change after the cut, `changes_of` gives the same expected criteria before and after it, and the task loses a file of `checks/`), and that case fails on the base.
2. **The page's parts, read from the task's own files** (criteria 1, 2, 4 and 5). A new module or two under `src/lem/board/views/artifacts/` and their typed inputs in `src/lem/board/inputs/task/artifacts.py` build the page of one task with no agent run:
   - The verdict: the first line of `merge-review.md`, `Verdict: merge.`, `Verdict: call.` or the gap's form (`skills/lem/prompts/merge.md`, "Your review"), said in plain words, "The merge is yours" for a call, with the pull request's link from the record beside it (Lem's read 1a); then the strip, each list item before the first heading, its label before the first colon (O1a). A review with no list keeps the verdict and its sentence alone. The link "The whole merge review" opens `merge-review.md` on the list.
   - The request: the ask in his words (`ask` of the record) and the `## Outcome` part of `task.md`, rendered as Markdown with the board's renderer, whatever the other headings of `task.md` are.
   - The criteria: as the task's contract holds them, the newest approval of `task.criteria.approvals` with each change recorded after it applied (`changes_of`, its `expected`), each criterion with its case, with no test marks (O2a, O6a, O7a, O8a); a criterion that a change added or changed carries one mark that says so. With no approval: the line "No criteria yet", and a `criteria.md` that exists shows under it, marked "not approved" (O3a).
   - The explainer pages as cards, from `explainers_of`: the pull request's pages fold to the newest one, and every other page is a card of its own.
   - The link "All N files", N the length of `entries_of` (O9a).
   - A missing part is one line in its place: "No merge review yet", "No criteria yet", "No explainer page yet" (criterion 4, O12a). A document whose part the board cannot read (a merge review with no `Verdict:` line, a `task.md` with no `## Outcome`) is its whole text as the board shows a text file, with its file name (criterion 5). A document over the read limit is its file name and a link to the whole file (O11a).
   Then run the parts, read-only, over every task folder of the main checkout's `.lem/state/tasks/` and write into the task directory, as `page-probe.md`, how many tasks of each status read each part, fall back to the plain text or have no such file, with no fault (criterion 2). Tests after: a view of the board, so the tester judges the criteria by rule 2 once the parts exist.
3. **The page on the tab, the list behind its link, on every width** (criteria 1, 3 and 8). `src/lem/board/templates/task/artifacts.html` and the styles of the tab in `skills/lem/assets/board.css`: the tab with no file named draws the page of task 2 in the look of the explainer pages (a verdict band with its strip of facts, the ask as a quote, the outcome, the criteria as a numbered list, the explainer pages as cards that open over the whole board as the Overview's rows do, and the link "All N files" last). The link opens today's map with no file shown, at an address of its own that no file's address can take; an address that names a file opens the map and that file as today, and the map gets a way back to the page. Every link into the tab that exists today keeps its address and its result (`src/lem/board/views/artifacts/addresses.py`, `tab_href`; `src/lem/board/pages/routes.py`; `src/lem/board/pages/viewer.py`). Read `src/lem/board/views/artifacts/tab.py` before the change: the page takes the place of `first_of` only. The page has no sideways scroll at 375, 390 and 430 pixels, at a tablet's width and on a desktop. The builder starts no board server of the owner's and runs no `lem serve` from the worktree: pictures and widths come from the browser level's own server (`tests/browser/server.py`), and the pictures of the sample task at the five widths go into the task directory's `media/`, named by what they show. Run `tests/browser/test_kept.py` and `tests/browser/test_explainers.py`, which pin the panel's tab link and the explainer rows. Tests after: a view of the board, so the tester judges the criteria by rule 2.
4. **The Overview opens with its Explainers card** (criterion 6). `src/lem/board/templates/task/overview.html`: the Explainers card stands first, newest first as today; a merge review that calls the owner and a safety stop that waits for him stay above it, since they wait for him (Lem's read O5a, 6a). Nothing else of the Overview moves, and its view (`src/lem/board/views/panel/overview.py`) keeps its parts and its docstring says the new place. Run `tests/browser/test_explainers.py` and `tests/browser/test_kept.py`. Tests after: a view of the board, as task 3.
5. **The documents** (the documents the change makes false). The writer's task. `docs/board.md`, the part on the task's tabs and the card Explainers: the Artifacts tab opens on the page of the task, and "All N files" opens the list; the Explainers card stands first on the Overview. `docs/settings.md`, `[state]`: the small record also keeps the criteria, `criteria.md` and `merge-review.md`, and the board still shows the task's Artifacts page. `skills/lem/prompts/writing.md`, "Where a document goes": the sections are those of the list behind "All N files". Any other page of `docs/` or text of `skills/` that the writer's search finds saying the tab is a list of files. The pages of `docs/` that change are looked at on the built site at the widths `AGENTS.md` names.

## Decisions of the plan

- The pull request's explainer pages fold to the newest one on the page, and the other pages stay one card each: criterion 1 names "the newest pull request page" beside the criteria and interview pages, and the pull request's page is written again for each tip it describes. Taken by the lead.
- The merge review's sections after the strip ("What was built, and why" and the rest) are not drawn on the page: criterion 1 names the verdict and its facts, and the pull request's explainer page tells the rest. A link opens the whole review. Taken by the lead.
- The criteria on the page carry no test marks: the approved criteria have none, and the test lines live in the plan (O8a, decision 7). Taken by the lead, from the owner's approval of Lem's reads.
- The list's address is a new address of the tab, never a file's: a task folder may hold a file of any name. Taken by the lead.

## What it will not verify

- The page of a task that ended more than 30 days ago on the live board: no ended task is older than 30 days yet (the scout's `find -maxdepth 1 -mtime +30`, 2026-12-11). Task 1's case holds the rule, and the page reads the same files.
- How the owner likes the look: the pictures at five widths go to the pull request's review, and the look is his to judge at the merge.
