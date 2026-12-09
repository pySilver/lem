# A merge page with no code, and a second look that opens with what changed

careful: yes, because "A decision that is the owner's is taken without him, or one taken for him is missing from the pull request he reads" is in reach of tasks 2, 3 and 5 (the merge page and his Inbox merge question are rewritten around the decisions taken for him), and "A task's record is lost or wrong" is in reach of task 1 (a new record in the task's folder, `explainer/looks/`, keeps each look of his: the tip, its base, the moment and the page he got).

Source: the ask in the task's `task.md`, item 1 of the borrow consult of 2026-12-08 (`.claude/reviews/2026-12-08/borrow-consult/`), the owner's ruling of 2026-12-08 that his merge page has no code (his words in `task.md`), and three leftovers of PR 265 (explainer-at-each-approval). The text of each criterion was settled on the ladder after the personas' read: criterion 7 by the dialectic (decision 6), the others by the experts (decisions 7 to 13).

## Acceptance criteria

Size: full, because it changes the job of the merge page's builder, what `lem land explainer` gives that builder and keeps from it, the record of each page, the Inbox merge question, and two helpers of the question pages.

1. The owner's merge page shows no code. It opens with each criterion and what proves it (its test and what the check gave, or why it has none), then each decision taken for him, then what is still open: first what keeps the pull request from green, then the notes. The files of the change sit in one closed fold at the end, and each finding is told as what a person would meet.
   1. Pull request 301 of report-dates calls the owner at commit a1b2c3d.
   2. Its page opens with criterion 1, "A report keeps its dates whole", and its test, which passed; then criterion 2, with "no test: a stage text".
   3. Then decision 2, "out of scope: the CSV export", taken by Lem.
   4. Then what keeps it from green: "decision 3 was settled by the dialectic"; then the notes: "a date before 1970 shows as 0 in the report".
   5. The files are in a closed fold, "The files", at the end.
2. Every decision on the task's record that the owner did not take is on his merge page when it is made, as the pull request words it, with who took it. Lem keeps no page that leaves one out, and its refusal names it. A decision taken after the page reaches him in the pull request and in his Inbox merge question, which read the record when they go.
   1. report-dates holds decision 2, taken by Lem, and decision 3, taken by the lead.
   2. The builder's page names decision 2 only.
   3. Lem keeps no page: its refusal names decision 3.
   4. After the proposal, Lem takes decision 4 for him; the pull request and his Inbox question show it, the page does not.
3. When the owner looks at a change again, its page opens with what changed since his last look: one short section for each reason the task's own commits changed (a review finding, a gap the merge agent found, a repair of a failed check or of a conflict), each with the commit that did it; then, apart, what the base brought in by a rebase; and a link to the whole diff. Lem gives the page's builder the commit of his last look, its base, its page and the git range-diff from it to the new commit.
   1. His merge question of report-dates goes for commit a1b2c3d on base 0aa11bb.
   2. He answers Merge; Lem refuses it, since the base moved to 0cc22dd.
   3. The recheck on 0cc22dd fails; a builder repairs it at d4e5f6a, which ends his approval.
   4. Lem gives the page's builder a1b2c3d, 0aa11bb, the page of a1b2c3d and `git range-diff 0aa11bb..a1b2c3d 0cc22dd..d4e5f6a`.
   5. The page of d4e5f6a opens with "A repair: the date test failed on the new base", then "From the base: 3 commits of other tasks", and a link to the whole diff.
4. When Lem asks the owner about a task's merge for the first time, the page has no 'What changed since your last look' part, even when Lem made a page for an earlier commit that it never sent him. Lem marks a page as sent, with the moment, when his merge question goes with it, and his last look is the newest older page so marked.
   1. The merge agent finds a gap in commit a1b2c3d of report-dates; no question goes, so its page is not marked as sent.
   2. A builder closes the gap at d4e5f6a.
   3. His merge question goes with the page of d4e5f6a, which Lem marks as sent.
   4. The page of d4e5f6a is a first look.
5. When the commit of his last look is no longer in the repository (for example after a force push), the page opens with one line that says Lem cannot show what changed since then, and why, and then shows the whole change as on a first look.
   1. His merge question of report-dates went for commit a1b2c3d.
   2. A force push removes a1b2c3d from the repository.
   3. The page of d4e5f6a opens with "Lem cannot show what changed since your last look at a1b2c3d: that commit is no longer in the repository", then the whole change as on a first look.
6. His Inbox merge question says the same in plain words, with no code. Under the question it gives each option Lem took for him, then the approved criteria and the other decisions taken for him (not his own), each in a closed fold. On a second look its first line says that the attached page opens with what changed since his last look, and names that look by its day and its short commit: 'The explainer page opens with what changed since your last look, on 8 December (a1b2c3d).'
   1. His merge question of report-dates went with the page of a1b2c3d on 8 December.
   2. The merge agent calls him again on d4e5f6a.
   3. The message opens with "The explainer page opens with what changed since your last look, on 8 December (a1b2c3d)."
   4. Under the question: the options Lem took for him, then the criteria and the other decisions taken for him, each in a closed fold.
7. On a question page with two questions, each chart shows under its own question, never under the first question.
   1. A question page asks two questions; each has a flowchart in a fold under it.
   2. In his Inbox, the first flowchart stands under the first question, and the second under the second question.
8. When the owner says No to a change of a criterion that his own help on a safety stop made, and that change was asked on a page (its criterion holds a picture, a table or a chart), Lem's next question (what the criterion should say) carries the same explainer page, with its link line under the title.
   1. His help on safety stop 1 of report-dates changes criterion 2, which holds a chart; Lem asks him Yes or No on a page with `explainer/change-1.html`.
   2. He answers No.
   3. Lem's question of what criterion 2 should say carries `explainer/change-1.html`, with its Explainer line under the title.

## How it works

```mermaid
flowchart TD
  A["A new commit is proposed"] --> B{"Did his merge question go with the page of an older commit of the task?"}
  B -->|"no"| F["The page is a first look"]
  B -->|"yes"| C{"Is that commit still in the repository?"}
  C -->|"no"| D["The page opens with one line: what changed cannot be shown, and why"]
  D --> F
  C -->|"yes"| E["The page opens with what changed since that commit, one section for each reason, then what the base brought in"]
  E --> F
  F --> G["The criteria and what proves each, the decisions taken for him, what keeps it from green, the notes"]
  G --> H["The files, in a closed fold"]
```

## Tasks

1. **His looks, kept, and the last look** (criteria 3, 4 and 5). When his merge question goes with a page, Lem writes his look in the task's folder, once, and never writes that look again: `explainer/looks/AT/look.json`, a new record `Look` beside `Page` in `src/lem/records/landing/explainer.py` (the tip, the base its proposal's checks ran on, `Proposed.base` of the proposal of that tip, and the moment), with a copy of the page he got, `explainer.html`, beside it. A later round that makes the page of the same tip again rewrites `explainer/TIP/`, never a look, so neither a rebuild nor a new proposal erases what he saw. The Inbox add-on writes the look (`src/lem/addons/inbox/delivery.py`, `explaining.py`) at the Inbox's receipt (`Delivery.send` sets `sent`) of a merge question: an entry of kind `merge` whose wait names a session, since a wait with none is a note (`payload.message`), and whose payload still attaches the page (after `refused.without` dropped it, no look). The receipt of a retry under the same key writes it too, since the Inbox gives back the first message (`refused.py`). The base is read at that receipt from the record's proposal, whose tip must be the wait's tip; when it is another, no look is written. A pending entry that `rules.pending` forgets (its wait changed before any receipt came) writes no look, and the next page is a first look: this needs the Inbox to take the message, lose its reply, and give no receipt to any retry (one each look, 10 seconds, `rules.HOLD`) for a whole new round of checks, review and page. The plan takes that limit; the page is then whole, as criterion 5 shows it for a lost commit. `Page` and the landing's record keep their form. While the landing prepares a proposal, `lem land explainer SLUG` names, beside its inputs today, his last look: the newest look of a tip other than the tip now, with its tip, its base, the path of its copy of the page and the `git range-diff OLD_BASE..OLD_TIP NEW_BASE..NEW_TIP` command; or the one line that says that commit is no longer in the repository; or nothing on a first look. Files: `src/lem/records/landing/explainer.py`, `src/lem/app/landing/explainer_files.py`, `explainer_inputs.py`, `explainer_said.py`, `explainer_round.py`, a new module for the last look under `src/lem/app/landing/` or `src/lem/model/landing/` as the layers allow, the Inbox add-on's delivery; tests under `tests/unit/landing/` with `tests/unit/landing/worlds.py` and under `tests/unit/addons/outside/`, and a contract case only for what git alone shows (a commit no longer there).
2. **What the page's builder gets, and the decisions it must hold** (criteria 1 and 2). `lem land explainer` gives the builder, as files in the drafts' folder or in its result: each criterion with its test lines and what the check gave or why it has none (the lines `src/lem/app/landing/pr_criteria.py` writes for the pull request); each decision of the record that the owner did not take, in the lines `src/lem/app/landing/pr_decisions.py` writes, with `branch.one_lab` taken from the settings as the proposal takes it (`src/lem/app/landing/world.py`), not from a proposal that is not there yet; and what keeps the request from green as read now. `lem land explainer --made` refuses drafts that leave out one of those decisions, names it and the draft that lacks it, and writes nothing. It reads both drafts: the Markdown, and the page's own text as a person sees it (the HTML read with the standard library's `html.parser`, its tags dropped and its entities read, with no text of a `script`, a `style` or a `textarea`, so the Markdown that `explainer_fold.folded` puts in its closed `textarea` never counts for the page), each with its runs of white space made one space before it looks for each decision's line. Add the cases of `pr_decisions.line_of` and `breaker_line` that prove those lines (their old cases went with the suite in 57b1fc8cc). Files: `src/lem/app/landing/explainer_inputs.py`, `explainer_said.py`, `explainer_made.py` or `explainer_end.py`; tests under `tests/unit/landing/`.
3. **The Inbox merge question** (criterion 6). The merge message gets, for every merge question, the options Lem took for him (open, as the plan's question of a task that went alone has them), then the approved criteria and the decisions taken for him that are not his own, each in a closed fold; share the parts of `src/lem/addons/inbox/alone_plan.py` with a filter that leaves out his own decisions, and keep the plan's message as it is. On a second look, the message opens with the line of criterion 6, with the day of task 1's mark in the owner's own time zone, the one the machine runs in, and the short commit. The last look comes from task 1's module, so the message and the page agree. Files: `src/lem/addons/inbox/body.py`, `payload.py`, `alone_plan.py` (or a module both use); tests under `tests/unit/addons/outside/`.
4. **Two leftovers of the question pages** (criteria 7 and 8). `src/lem/model/asks/fold_charts.py:lifted` puts each chart before the outermost fold that holds it, not before the first fold of the message, with the unit case of two question blocks. Add the one case that runs `src/lem/app/asks/change_follow.py:drafted_of` on a change's ask that was a page and finds its explainer on Lem's question after his No, at the cheapest level. Files: `src/lem/model/asks/fold_charts.py`, `fold_depths.py`; tests under `tests/unit/asks/`.
5. **The stage texts, the ruling and the docs** (criterion 1, and the text side of criteria 2 to 5). Rewrite "The explainer page" of `skills/lem/prompts/landing.md`: a page with no code, in the order of criterion 1, from the files Lem gives (the decisions copied as they are), findings as what a person would meet, the files in one closed fold at the end; and, when the brief names a last look, "What changed since your last look" first: run the `git range-diff` it names, read the old page's Markdown, put each change of the task's own commits under its reason (a review finding, a gap, a repair of a failed check or of a conflict) with its commit, then what the base brought in (`git log OLD_BASE..NEW_BASE`), apart, and a link to the whole diff; with the line that says it cannot, that line first. When his approval of the older commit ended (the developer persona's point in the second read: "my earlier 'Merge' did not go through, and the page must say that plainly at the top"), the page says so in its first line, from what the landing's record holds. Keep `skills/lem/stages/land-owner.md` and step 6 of `skills/lem/stages/land.md` true to it. Add the owner's ruling as one bullet of `docs/rulings/rulings.md` under "The review, the pull request and the merge", with his day (2026-12-08) and his words "A page with no code". Add a short entry to `NOTICE` that credits sadensmol/skills for the idea of a second look sorted by reason (`skills/review/references/diff.md`), adapted with no text copied. Correct each page of `docs/` that describes the merge page or the merge question.

## Decisions of the plan

- **His last look is a record of its own, written once when his question goes** (criterion 4, decision 10). No other record says that a question went for an older commit, with its base and the page he got: the Inbox keeps one entry for each wait and drops the older one, a start over clears the landing's reads, a new proposal replaces `Proposed` and with it the old base, and a later round of the same tip rewrites `explainer/TIP/`. A look in `explainer/looks/` is never rewritten, so it survives all four.
- **No record changes form.** The looks are a new file that Lem 0.4.26 never reads; `Page`, the Inbox's entries and the landing's record stay as they are.
- **The range is computed across a rebase with each look's own base.** `git range-diff OLD_BASE..OLD_TIP NEW_BASE..NEW_TIP` compares the task's own commits only; what the base brought in is `git log OLD_BASE..NEW_BASE`, kept apart (criterion 3).
- **No section for his word.** A change he asks for after the build is a new ask (`skills/lem/stages/land-again.md`, step 1), so no commit of the same task answers him; the ask's form named one, and the experts left it out (decision 9).
- **The decisions are checked by Lem, and the rest of the page is the builder's.** A dropped decision reaches a topic of this project; a page that tells a finding badly does not, and its test is a real task. The check costs a small task nothing: a task with no decision taken for him passes it at once.
- **The Inbox merge question shares the parts of the alone plan's message**, with the filter of criterion 6, so one form says the decisions in every message.
- **NOTICE credits the idea.** No text of sadensmol/skills is copied; the entry says what was adapted, as the entry for interview-me does.

## What it will not verify

- How a page made by a builder reads. The job's text is a stage text; its test is a real task that calls the owner twice. This task's own landing runs the installed Lem, so it is not that test.
- A force push that removes a commit on GitHub: the contract case removes it in a throwaway repository.
