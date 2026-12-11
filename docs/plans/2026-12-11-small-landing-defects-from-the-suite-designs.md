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
2. **A failed branch run of the proof makes the request not green** (criterion 3). The gate is the run's own result, never a review's verdict: `checks.holds` (`src/lem/model/landing/checks.py`) gives the checks due again when the run of the criteria's tests on record did not hold (`red.ok` is false) and ran on the tip the passed checks cover, with the why in the words of `checks_red.failed`, which name the criterion and its test (`criterion 2: \`COMMAND\` ...`). `checks.holds` already reads that record for a run of the release before (`unheard`), and the open phase already turns a `Due` of it on the proposed tip into a new round (`phases.pending`), so no merge is due until a round runs; that round runs the tests again (`checks_judge.taken` takes no run that is not ok), and a run that fails again keeps the checks red with that reason, while one that passes, and a review that accepts it, make the request green again (step 4 of the criterion). `green_proof` and the evidence digest stay as they are: no verdict of a review can lift a failed run. Files: `src/lem/model/landing/checks.py`, a test in `tests/model/` or `tests/unit/landing/` of `holds` (passed checks on tip `abc123`, then a run on record on `abc123` whose criterion 2 failed on the branch: a `Due` whose why names criterion 2 and its command; the same run passing: held).
3. **A repeated vote counts once** (criterion 4). A vote's identity is its persona and its model family: the label (`PERSONA, FAMILY`, the form `VOTE` of `src/lem/model/decisions/log.py`) split at its last comma, each part with its spaces trimmed and compared with no regard to case. `by_personas` counts distinct identities, never labels as typed, so `"Ania, opus"`, `"Ania,opus"` and `"ania , Opus"` are one vote; `"Ania, sol"` is a second. The test holds the three spellings and the two families. Files: `src/lem/model/decisions/ladder.py`, a test of `by_personas`.
4. **The corrections worker starts no server** (criterion 5). One unit case holds both halves of the criterion through `look.looked` with no server alive and `look.started` replaced by a recorder: the words `corrections worker` start nothing, and the words `task list` start the server once. A case that asserts only the first half also passes when no command takes the look. Files: `src/lem/__main__.py` or `src/lem/board/look.py`, a test in `tests/unit/cli/` or `tests/unit/board/`.
5. **`lem land next` names the task at the front** (criterion 6). The next step says what the merge would meet: `decide` refuses every merge while another task holds the front (`merge_front.refusal`, called for every task in `merge.decide`), so `merge.due` checks the front first, before the merge agent's return and the owner's standing return, and gives `Due(step="wait")` with `merge_front.refusal`'s words, which name the task at the front. The merge verb stays admitted beside that wait (`merge_word.admits`, for the owner's word and the server's `--standing` merge), so `lem land merge` of the task behind the front still meets `decide`'s `front` refusal, never `not-due`, and `front_kept` still keeps the owner's word as his approval that stands; `merge_word.behind` keeps the moved-base wait of `merge_front.resumes` as it is. Tests: `due` with two approvals, the front `review-rounds` rechecking, for the younger task once with the merge agent's read and once with the owner's merge: step `wait`, `review-rounds` named; and the younger task's owner merge refused with the code `front`. Files: `src/lem/model/landing/merge.py`, `src/lem/app/landing/merge_word.py`, tests of `due` and of the merge's refusal.
6. **The docstring of the wemake limits** (criterion 7). The docstring only; no test is written or changed for it. File: `tests/unit/guides/test_wemake_limits.py`.

Tasks 2 to 6 share no file, and run beside each other; task 1 runs alone first, since it is the largest.

## Decisions of the plan

- The check of a taken branch runs under the claim lock in `created` of `src/lem/app/tasks/open.py`, on the task records read there. Outside the lock, `taken.checked` only fetches and gives the names that origin has (or the line that the fetch did not run); it refuses nothing. Under the lock, in this order: a name that an open task holds refuses with that task named; then a name origin has refuses with "no task here holds it", which is then true of the records of now; then a local branch (criterion 1). So a task published while the second open fetched is the one its refusal names. It rests on the code: `published` runs `taken.checked` before the lock today, so its words "no task here holds it" reach the case of criterion 2. The test of criterion 2 has origin holding the branch, as the criterion says.
- An ended task (`landed`, `answered`, `dropped`) holds no branch. A local branch that an ended task left behind is a local branch that no open task holds, and criterion 1 refuses it: the developer deletes it or names the new task otherwise. It rests on `lem land clean`, which leaves a branch with commits of its own for the developer to delete.
- A branch is Lem's when a task's record names it, and the cut is the one place that makes the ref of a task with no branch on record. It rests on the code: `worktree.made` writes the branch on the record after `heads.cut`, `opening.fresh` writes only a `--branch` name, and `resume_claim` reserves its branch before it publishes. A name given with `--branch` is on record from the open, after the open's check, so a head of that name that the developer makes after the open is taken by the cut: the one case this rule leaves, for a name given by hand that a task already holds on record.
- The resume of a task keeps its own path (`src/lem/app/tasks/resume_claim.py`, `heads.fresh`), which makes its branch with git's create-only command, and no check of this plan reaches it.

## Not verified

- A real repository with origin's branch and a task here holding it is a unit case with a fake git, not a journey: the rule takes the facts (the tasks, the local heads, origin's heads) and gives the refusal.

## Plan talk

Who argued the plan:

- Reviewer: codex, GPT 6.2 Sol, effort high (its pane's status line; the seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`). Another family than the defender's.
- Defender: claude, Opus 5.5, effort high (its pane's status line).

Seven turns, within the bound of 4 × 10 + 2. The turns are in `talk-turns.md` in the task's folder.

The list, as the reviewer numbered it:

1. **Does the open's check protect the first use of the branch?** A design choice. The repair (40c1a9610, 5a2f2b2bc) made the cut take only a local head that the task's record names. The reviewer held it twice: `heads.cut` reads the head before its fetch, and `Branches.worktree_add` (`src/lem/adapters/git_cli_acts.py`) reads it again after it, so a head the developer makes during the fetch (up to `TIMEOUT`, 300 seconds, in `src/lem/adapters/git_cli_shell.py`, a code limit, not measured) is taken. The defender's position: the window is one fetch and needs that exact name, so the input is not realistic. Both agree that `test_a_branch_the_checkout_has_is_taken_as_it_is_with_no_fetch` at 2b0b24b0c asserts the defect itself, so the plan's sentence that it "still holds" is wrong. The ladder takes it (step 5).
2. **Where does the owner see a failed run on a green pull request?** Open: what a person of the project sees. The reviewer: `pr_head.verdict` and `marks.verdict` keep the old proposal's status. The defender: the gate makes the new round due at once, and the words change at that round's proposal. The ladder takes it (step 5).
3. **Does a failed branch exit block a positive verdict?** A design choice. The repair (a859b22e7) moved the gate to `checks.holds`, a failed run on record on the checked tip making the checks due, at the cause. The reviewer held it twice: a later run on the same tip can exit 0 while it prints a skip, and the old verdict's digest (`green_proof.evidence`) is the same, so green comes back with no review of that output, against step 7 of `skills/lem/prompts/review.md`. The defender's position: on the same tip the review on record judged the same five parts of the evidence. The ladder takes it (step 5).
4. **Can one edit to `merge.due` cover the wait and keep the merge refusal?** A design choice. The repair (1c3c70e7f) put the front first in `merge.due` and admitted the merge verb beside its wait. The reviewer held it: the front first also replaces the `gap` step of a task behind the front, and `lem land gap` is not admitted beside the wait. The defender did not refute it. The ladder takes it (step 5).
5. **Which records govern a refusal after the fetch?** Settled by a repair (ce779e722): outside the lock `taken.checked` only fetches; under the claim lock the open tasks refuse first, then origin, then a local branch. Cite `src/lem/app/tasks/open.py`, `created`. Settled by the two, not checked by the review.
6. **Can an older run replace the failed run?** Settled by a refutation: `checks_red_places.ready` refuses a second run while one holds the lock, and `checks_criteria.red` writes right after the lock's release, so the later run would have to run both sides whole in that window. The reviewer accepted the cost for this plan. Settled by the two, not checked by the review.
7. **What identifies one persona in one family?** Settled by a repair (ed9ed53c7): the label split at its last comma, each part trimmed, with no regard to case. Cite `src/lem/model/decisions/log.py`, `checked`. Settled by the two, not checked by the review.
8. **When does a task hold a branch it has yet to create?** Settled by a repair (eb5212c1a): the record's branch, else `TYPE/SLUG` of its type, else every `TYPE/SLUG`. Cite `src/lem/app/tasks/where.py`, `named`. Settled by the two, not checked by the review.
9. **Does task 4's test prove the positive path?** Settled by a repair (94f987bdd): one case, both halves. Settled by the two, not checked by the review.
10. **Does test-first apply to the docstring?** Settled by a repair (8c50037e8): task 6 has no test. Settled by the two, not checked by the review.

Mechanisms a repair added:

- The cut's refusal of a local head that the record does not name (question 1). It sits on the decision "A branch is Lem's when a task's record names it", which rests on existing code (`worktree.made`, `opening.fresh`, `resume_claim`). The reviewer's word: at the cause, and then held as a design choice.
- No other repair added a guard, a lock, a flag or a retry: questions 3, 4, 5, 7 and 8 changed where an existing rule reads, which the reviewer called at the cause.

Questions raised after the first turn: none. Additions refused as unpriced: none (question 6's guard was not added, its input not realistic).

Decision 1 of the plan (the check of a taken branch) was named by questions 1 and 5.

What changed in the plan, by question and by task:

- Task 1: what an open task holds (8); origin's refusal under the claim lock after the open tasks (5); the cut's refusal and the decision "A branch is Lem's when a task's record names it" (1).
- Task 2: the gate moved from `green_proof` to `checks.holds` (3).
- Task 3: the identity of a vote (7).
- Task 4: one case for both halves (9).
- Task 5: the front first in `merge.due`, the merge verb admitted beside it (4).
- Task 6 and the Tasks' first line: no test for the docstring (10).
