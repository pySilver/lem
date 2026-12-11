# Small defects from the suite designs

careful: yes, because criterion 3 changes when a pull request says green (the topic "A pull request says green when it should not"), criterion 1 decides whether a developer's local branch and its unpushed commits go into a task's pull request (the topic "Lem changes a developer's repository without his word"), and criterion 4 decides when the personas settle a decision of the ladder (the topic "A decision that is the owner's is taken without him").

## Acceptance criteria

Size: full, because the request holds seven defects in five parts of Lem: the open of a task, the green verdict, the ladder's vote, the start of the board's server and the next step of a landing.

1. When a local branch that no open task of Lem uses has the new task's branch name, such as the developer's own branch `fix/report-dates` with two commits he never pushed, `lem task open report-dates` stops with exit 1 and the code `branch-taken`, names that branch, tells him to add a word to the task's name or to give another `--branch`, writes no task, and leaves the branch and its commits as they are.
   1. The developer has the local branch `fix/report-dates` with two commits that origin does not have.
   2. He asks Lem for the task `report-dates`.
   3. `lem task open` stops with exit 1, the code `branch-taken` and the name `fix/report-dates`.
   4. No task `report-dates` is written, and `fix/report-dates` still points at his second commit.
2. When the open task `gift-note` already uses the branch `feat/gift-note`, `lem task open gift-note-twice --branch feat/gift-note` stops with exit 1, the code `branch-taken` and the words "gift-note holds feat/gift-note", also when origin has `feat/gift-note`; it writes no new task, never says that no task here holds the branch, and no later step shows a raw git error.
   1. The open task `gift-note` uses the branch `feat/gift-note`, and origin has that branch.
   2. `lem task open gift-note-twice --branch feat/gift-note` runs.
   3. It stops with exit 1 and the code `branch-taken`, and its reason names `gift-note`.
   4. No task `gift-note-twice` is written.
3. When the checks passed on the tip `abc123` and a new run of `lem criteria red`, the run that tests each criterion on the branch and on the base, then has criterion 2's test fail on the branch of that same tip, the pull request is no longer green, and its reason names criterion 2 and its test.
   1. The checks pass on the tip `abc123`, and the pull request is green.
   2. A new run of `lem criteria red` on the same tip has criterion 2's test fail on the branch.
   3. The pull request is not green, and its reason names criterion 2 and its test.
   4. A later run of `lem criteria red` on which that test passes on the branch, and a review that accepts it, make the pull request green again.
4. The same persona's vote in the same model family counts once: `lem decisions log --chose A` with `--vote "Ania, opus=A"` given twice holds one vote, so the personas do not settle the decision and the ladder goes on; `--vote "Ania, opus=A" --vote "Ania, sol=A"` is one persona in two model families, two votes, and settles it.
5. `lem corrections worker`, the background job that Lem's correction hook starts after a message the owner types, never starts the board's server: with no server running, after the owner ended it, a run of `lem corrections worker` leaves no server running, and the next `lem task list` still starts it.
6. While another approved task holds the front of the merge line, the one approved task that merges next, `lem land next` of an approved task gives the step `wait` and names that task: the owner approved `review-rounds` and then `wemake-limits`, and while `review-rounds` runs its checks again on the moved base, `lem land next wemake-limits` says "review-rounds holds the front of the merge line", never that the board's server merges it now.
   1. The owner approved `review-rounds`, then `wemake-limits`.
   2. Origin's base moved, and `review-rounds` runs its checks again on it, so it holds the front of the merge line.
   3. `lem land next wemake-limits` gives the step `wait` and names `review-rounds`.
   4. When `review-rounds` has merged or left the front, `lem land next wemake-limits` says that the board's server merges it.
7. The docstring of `tests/unit/guides/test_wemake_limits.py` says that 15 members and 20 imports are the pick of the maintaining session, the agent session that maintains Lem: the owner's ruling took away wemake's limits of 7 members and 12 imports, and named no new numbers.

## Tasks

Tasks 1 to 5 are tests first: the ask says that nobody ran these defects, so each test fails on the base before its fix. Task 6 changes one docstring and no test: the ask says "No test changes for it", and the "Done when" of `task.md` names a test for h, i, j, k, l and n only. A Codex candidate for every task is the commit `5af2cc176` (the local tag `archive/portable-lem`); a builder may start from its part, and reads it as a draft of somebody else, not as a decision.

1. **The open refuses a branch that is taken** (criteria 1 and 2). Under the claim lock of the open, a branch that an open task holds, or a local branch that no open task holds, refuses the open before its record is written; the check of open tasks comes first, so that its refusal names the task also when origin has the branch. The branches an open task holds are the one its record names; with no branch on record, the one `where.named` would give it, `TYPE/SLUG`, once its type is known; and with no type yet, every `TYPE/SLUG` of `taken.names`. So a task read as `docs` with no branch yet holds `docs/gift-note` and not `feat/gift-note`. The cut refuses too, since a branch can appear between the open and the worktree (a queued task waits for hours): `heads.cut`, from `worktree.made`, takes a local head that is there only when the task's record named that branch before this call (an earlier cut wrote it, a resume reserved it with git's create-only command, or `--branch` at the open put it there after the open's check). A local head that the record did not name is not Lem's: the cut refuses it with the code `branch-taken` and the open's words, writes no branch on the record, and leaves the head as it is. A task whose worktree was removed names its branch on record, so the old case `test_a_branch_the_checkout_has_is_taken_as_it_is_with_no_fetch` (2b0b24b0c) still holds. Files: `src/lem/app/tasks/open.py`, `src/lem/app/tasks/taken.py`, `src/lem/app/tasks/worktree.py`, `src/lem/app/tasks/heads.py`, tests in `tests/unit/task/` (the open, and the cut of a task with no branch on record over a local head).
2. **A failed branch run of the proof makes the request not green** (criterion 3). The verdict of a review binds no test whose newest run failed on the branch, and the reason names the criterion and its test. Files: `src/lem/model/landing/green_proof.py`, perhaps `src/lem/app/landing/checks_criteria.py`, a test in `tests/model/` or `tests/unit/landing/`.
3. **A repeated vote counts once** (criterion 4). A vote's identity is its persona and its model family: the label (`PERSONA, FAMILY`, the form `VOTE` of `src/lem/model/decisions/log.py`) split at its last comma, each part with its spaces trimmed and compared with no regard to case. `by_personas` counts distinct identities, never labels as typed, so `"Ania, opus"`, `"Ania,opus"` and `"ania , Opus"` are one vote; `"Ania, sol"` is a second. The test holds the three spellings and the two families. Files: `src/lem/model/decisions/ladder.py`, a test of `by_personas`.
4. **The corrections worker starts no server** (criterion 5). One unit case holds both halves of the criterion through `look.looked` with no server alive and `look.started` replaced by a recorder: the words `corrections worker` start nothing, and the words `task list` start the server once. A case that asserts only the first half also passes when no command takes the look. Files: `src/lem/__main__.py` or `src/lem/board/look.py`, a test in `tests/unit/cli/` or `tests/unit/board/`.
5. **`lem land next` names the task at the front** (criterion 6). Files: `src/lem/model/landing/merge.py`, a test of `due` with two approvals.
6. **The docstring of the wemake limits** (criterion 7). The docstring only; no test is written or changed for it. File: `tests/unit/guides/test_wemake_limits.py`.

Tasks 2 to 6 share no file, and run beside each other; task 1 runs alone first, since it is the largest.

## Decisions of the plan

- The check of a taken branch runs under the claim lock in `created` of `src/lem/app/tasks/open.py`, on the task records read there. Outside the lock, `taken.checked` only fetches and gives the names that origin has (or the line that the fetch did not run); it refuses nothing. Under the lock, in this order: a name that an open task holds refuses with that task named; then a name origin has refuses with "no task here holds it", which is then true of the records of now; then a local branch (criterion 1). So a task published while the second open fetched is the one its refusal names. It rests on the code: `published` runs `taken.checked` before the lock today, so its words "no task here holds it" reach the case of criterion 2. The test of criterion 2 has origin holding the branch, as the criterion says.
- An ended task (`landed`, `answered`, `dropped`) holds no branch. A local branch that an ended task left behind is a local branch that no open task holds, and criterion 1 refuses it: the developer deletes it or names the new task otherwise. It rests on `lem land clean`, which leaves a branch with commits of its own for the developer to delete.
- A branch is Lem's when a task's record names it, and the cut is the one place that makes the ref of a task with no branch on record. It rests on the code: `worktree.made` writes the branch on the record after `heads.cut`, `opening.fresh` writes only a `--branch` name, and `resume_claim` reserves its branch before it publishes. A name given with `--branch` is on record from the open, after the open's check, so a head of that name that the developer makes after the open is taken by the cut: the one case this rule leaves, for a name given by hand that a task already holds on record.
- The resume of a task keeps its own path (`src/lem/app/tasks/resume_claim.py`, `heads.fresh`), which makes its branch with git's create-only command, and no check of this plan reaches it.

## Not verified

- A real repository with origin's branch and a task here holding it is a unit case with a fake git, not a journey: the rule takes the facts (the tasks, the local heads, origin's heads) and gives the refusal.
