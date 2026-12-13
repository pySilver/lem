# Each tab opens with an overview

careful: yes, because the topic "A pull request says green when it should not: a check failed" is in reach: task 1 changes what sets the green mark of the checks on the board, and task 5 folds the checks' text in the pull request body, where a failed check could end up hidden.

## Acceptance criteria

Size: full, because three tabs of the task panel, the green mark of the checks and the pull request body change.

1. Criteria and decisions, Checks and review and Timeline each start with an overview that the board makes from the task's record when it draws the page, with no agent: a verdict line, a short strip of steps, the exceptions in view, and the details folded. The overview of a task that has not ended changes when its record changes, with no new agent and no new file.
2. The overview of Checks and review says the result of the newest run of the checks, its commit and its length, then what the review covered and who merges. For the landed task `repair-page-keeps-what-did-not-change` it reads, in this order:
   1. Checks passed on `d43245714` in 233 s.
   2. The newest round of the review, with its verdict.
   3. Who merged it, or who merges it.
3. A command row shows the command, its result and the clock time it ran, for example `.venv/bin/python -I -B tests --level landing` · passed · at 07:52, and its long last line (3,729 characters here) stays closed on this tab and on Timeline until someone clicks to open it.
4. The result of the run, not each command alone, sets the green mark of the checks: the overview of Checks and review, the checks tag of the panel and its Checks stat. A run that refused the change shows as not green in all three, also when each of its commands passed:
   1. The project's command `.venv/bin/python -I -B tests --level landing` exits 0.
   2. The check of the criteria then refuses the run.
   3. The command's row says passed.
   4. The overview says that the checks refused the change, with the reason in view; the tag and the stat say the same, and none of the three says green.
5. The pull request body on GitHub gives the checks as their result and the commit they ran on, and a command's last line only inside a closed fold. A run that failed or refused shows that, and its reason, outside the fold:
   1. For `repair-page-keeps-what-did-not-change`, the body says that the checks passed on `d432457`, and the 3,729 characters of the last line open only from their fold.
   2. For a run whose command exits 1, the body says that the checks are red, with the command and its exit, outside the fold.
6. Timeline keeps its chart, and under it shows only the events that explain it: the owner's decisions, the holds and their end, the changes of a criterion, the failed or refused runs, a run that ran again with its cause, and the end of the task. Every other event of the task is in one closed fold, with its count. For `repair-page-keeps-what-did-not-change`, the rows in view are the checks that ran again after the base moved, the passed run on `d43245714`, and the merge; the start and end rows of each agent and the state lines are in the fold.
7. The overview of Criteria and decisions puts a decision that waits for the owner first. With none, it says who approved the criteria and how many changed after that approval, then each decision taken for the owner by its choice and by who took it, with its reason in a fold. For a task where the owner approved 5 criteria and the lead changed one of them in the build, it reads that the owner approved 5 criteria and that 1 changed after, by the lead.
8. The notice above the tabs ("Merged: SLUG is on the base. ...") has the same side margins as the cards of the page, and it does not show once the task's record shows that the cleanup of the task is done.
9. Folding or shortening a command's long last line never cuts words from it: opened, it shows the full line exactly as the base has it, including every text that it names as over the word limit.

## Tasks

1. **The run's result sets the green mark.** Criterion 4. `board/views/marks.py` (`checks`, `command_line`), `board/views/panel/tags.py` (`checks_chip`), `board/views/panel/stats.py` (`checks`) read `Checked.outcome` (`records/landing/checks.py`) in place of the commands' `passed` alone; a run with no `outcome` that the old reader reads keeps today's answer. The hover keeps no long last line. Tests first: a `Checked` with `outcome="refused"` and every command passed is the red test, and today's code shows it green.
2. **The overview of Checks and review, and its rows.** Criteria 1, 2, 3 and 9 for this tab. One shared part of the template for the three overviews (verdict line, step strip, exceptions, fold), in the look of the explainer pages and with `skills/lem/assets/lem.css`; `board/views/checks/tab.py`, `commands.py`, `reviews.py`, `board/templates/task/checks.html`, `board/inputs/task/checks.py`. The verdict comes from task 1's rule, never from a rule of its own. The browser case of the checks screen (`tests/browser/test_panel_screens.py`) changes with it. Tests after: the shape of the overview decides where its case goes.
3. **The overview of Timeline, and its fold.** Criteria 1, 3, 6 and 9 for this tab. `board/views/timeline/view.py`, `board/templates/task/timeline.html` and `events.html` where the task's feed needs it. The workspace's Activity view shares `board/views/activity/happenings.py` and stays as it is. The command row of Timeline (`board/views/activity/tell_checks.py`) shows no long last line; the run's own row says its result. It uses task 2's shared part. Tests after.
4. **The overview of Criteria and decisions.** Criteria 1 and 7 for this tab. `board/views/criteria/tab.py`, `ordered.py`, `approved.py`, `says.py`, `board/templates/task/criteria.html`. "Taken for the owner" is the rule of `app/landing/pr_decisions.py` (`taken_for`), which the board takes as it is, so the panel and the pull request name the same decisions. It uses task 2's shared part. Tests after.
5. **The checks in the pull request body.** Criteria 5 and 9. `app/landing/pr_results.py` (`checks_line` and both its paths, the one command and the many), `app/landing/pr_checks.py` (`command_line`), and each body that prints them (`pr_text.py`, `pr_fast.py`, `pr_tests.py`). The result line comes from `Checked.outcome`; the last line goes into a `<details>` fold; a red or refused run keeps its reason outside the fold. The body's size limit (`pr_size.py`) still counts the fold. Tests first: a body for a refused run with a passed command is the red test.
6. **The merge notice.** Criterion 8. `board/templates/parts.html` (`note`), its style in `skills/lem/assets/lem.css` or the board's own style, and `board/pages/live.py` (`note_of`), which shows the server's line only while the task's cleanup is not done by its record. Tests after.
7. **The documentation.** `docs/board.md`, the paragraph on the tabs of a task: each of the three tabs starts with its overview, a command's last line opens on a click, and Timeline folds its routine events. `docs/pull-request.md`, the checks line: the result and the commit, and the last line in a fold. The writer takes it.

Criterion 9 is a rule that tasks 2, 3 and 5 share: each fold holds the command's last line as the record has it, whole, with no cut and no ellipsis, and no task edits `tests/levels.py` or `tests/__main__.py`, which write that line.

## Decisions

- **The verdict of the checks has one rule.** Task 1 writes it, and tasks 2, 3 and 5 call it, so that the board and the pull request cannot disagree on green. It rests on `Checked.outcome`, which the checks write for every run (`records/landing/checks.py`).
- **"Taken for the owner" is the pull request's rule.** Task 4 takes `pr_decisions.taken_for` as it is, so that the panel and the pull request list the same decisions.
- **A pruned task keeps today's tabs.** A task whose journal the prune folded shows today's notice on its tabs; the task `ended-task-goes-whole-after-keep-days` removes the fold.
- **The source line stays.** The owner's soft word-limit ruling (`docs/rulings/rulings.md`) needs the names in the test entry's last line, so the board and the pull request fold the line and never cut it.

## What this plan will not verify

- The look of the overviews on a real phone: the browser case renders the three widths of a phone (375, 390, 430), a tablet and a desktop, and the builder's screenshots show them; nobody looks on the owner's iPhone before the merge.
- The time a page takes to draw on a task with many events: no measurement is made.
