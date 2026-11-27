# A dropped task cleans where GitHub does not know the repository

careful: yes, because the topic "Lem changes a developer's repository without his word: ... a
removed worktree or branch" is in reach: task 1 lets `lem land clean` remove an ended task's
worktree with no look at GitHub, where it looked before.

## Acceptance criteria

Size: full, because the fix has two rules in two layers (the cleanup and the GitHub adapter), and it changes when `lem land clean` removes a worktree.

1. The cleanup of a task that ended, dropped or answered, reads git alone and asks GitHub nothing, so a repository that GitHub does not know cleans like any other.
   1. The repository's origin names `git@github.com:pySilver/lem-two-mac-trial.git`, git reaches a local folder in its place, and GitHub has no such repository.
   2. The owner drops `two-mac-jump`; its worktree is there, its branch `docs/two-mac-jump` has one commit of its own, and it has no pull request.
   3. `lem land clean two-mac-jump` exits 0 and removes the worktree.
   4. The branch stays, and the result says how to delete it, as for a dropped task in a repository on GitHub.
   - test: `.venv/bin/python -I -B tests/__main__.py --level journeys tests/journeys/landing/test_no_github.py::test_a_dropped_task_is_cleaned_where_github_does_not_know_the_repository` in `tests/journeys/landing/test_no_github.py`
   - test: `.venv/bin/python -I -B tests/__main__.py --level journeys tests/journeys/landing/test_no_github.py::test_an_answered_task_is_cleaned_where_github_does_not_know_the_repository` in `tests/journeys/landing/test_no_github.py`
   - test: `.venv/bin/python -I -B tests/__main__.py --level journeys tests/journeys/landing/test_no_github.py::test_a_checkout_with_no_origin_base_cleans_the_worktree_and_keeps_the_branch` in `tests/journeys/landing/test_no_github.py`
2. A dropped task whose pull request is open on GitHub is cleaned the same way: the worktree goes, and the pull request stays on GitHub as it is, for the owner.
   - test: `.venv/bin/python -I -B tests/__main__.py --level journeys tests/journeys/landing/test_no_github.py::test_a_dropped_tasks_open_pull_request_stays_on_the_forge_and_its_cleanup_asks_nothing` in `tests/journeys/landing/test_no_github.py`
3. When GitHub answers that it does not know the repository, every command of Lem that asked it ends with exit 1 and a refusal that names the repository and the way on, never with exit 3 and a traceback: `lem land next two-mac-jump` before the drop says that GitHub does not know `pySilver/lem-two-mac-trial`, and to create it on GitHub or point origin at a repository GitHub knows.
   - test: `.venv/bin/python -I -B tests/__main__.py --level contract tests/contract/test_forge.py::test_a_repository_that_github_does_not_know_is_refused_not_a_fault tests/contract/test_forge.py::test_a_merge_that_github_answers_with_no_such_repository_keeps_that_answer` in `tests/contract/test_forge.py`, `tests/contract/gh_standin.py`
   - test: `.venv/bin/python -I -B tests/__main__.py --level contract tests/contract/test_tracker.py::test_a_repository_that_github_does_not_know_is_refused_not_a_fault` in `tests/contract/test_tracker.py`, `tests/contract/gh_issues_standin.py`
   - test: `.venv/bin/python -I -B tests/__main__.py --level journeys tests/journeys/landing/test_no_github.py::test_the_next_step_of_a_ready_task_where_github_does_not_know_the_repository_is_refused` in `tests/journeys/landing/test_no_github.py`
4. After the cleanup, "Waits for you" on the board has no row for the task: the row "No session cleans the dropped task" for `two-mac-jump` leaves once its worktree is gone.
   - test: `.venv/bin/python -I -B tests/__main__.py --level journeys tests/journeys/landing/test_no_github.py::test_the_owners_row_of_the_dropped_task_leaves_with_its_worktree` in `tests/journeys/landing/test_no_github.py`

## How it works

Today every `lem land clean` of a task with a branch reads the world through
`app/landing/world.py:gather`, whose last step asks GitHub for the task's pull request
(`pull_identity.in_world`). For a dropped or answered task nothing reads that answer:
`model/landing/clean.py:ended` decides from git alone, and `phases.settled` gives the due step
`clean` from the record alone. After the fix the cleanup of an ended task reads only what it
uses, from this machine's git, with no fetch: a fetch of an origin on GitHub asks GitHub too.

1. The owner drops `two-mac-jump` on the Mac mini.
2. `lem land clean two-mac-jump` reads the worktree, the branches and origin's base as this
   machine last fetched it, from git.
3. It fetches nothing and asks GitHub nothing.
4. `clean.ended` keeps the branch with its own commit and removes the worktree.
5. The board's row "No session cleans the dropped task" leaves, since for an ended task its rule
   (`model/owner/need.py:needs_agent`) holds only while the worktree is there; the row also needs
   a session gone past `GRACE` (`need.need`).

```mermaid
flowchart TD
  A["lem land clean SLUG"] --> B{"The task is dropped or answered?"}
  B -->|"yes"| C["Read git as last fetched, no fetch"]
  C --> D["The worktree goes, a branch with its own commits stays"]
  B -->|"no, it landed"| E["Fetch origin, read git, ask GitHub"]
  E --> F{"GitHub knows the repository?"}
  F -->|"yes"| G["The landed cleanup as today"]
  F -->|"no"| H["Exit 1: GitHub does not know OWNER/NAME, and the way on"]
```

## Tasks

1. **The cleanup of an ended task reads git alone.** Serves criteria 1, 2 and 4.
   - `src/lem/app/landing/cleanup_world.py`, beside `world.py` (whose members wemake caps at
     seven): a function beside `empty_cleanup`, which moves there, the world of an ended
     task's cleanup, with no fetch of origin (question 1 of the talk, "Decisions"), which reads
     only what that cleanup reads: `origin` (the settings' rules and
     origin's base), `in_worktree` (the tip and whether the worktree is clean) and `branches`
     (the local branch and whether origin's base holds it). It reads no branch checks
     (`branch_checks.gathered`), no carried items (`item_carry.gathered`), no review item
     (`review_item.gathered`) and no pull request (`pull_identity.in_world`): `clean.decide`,
     `clean.ended` and `clean.facts_of` read none of them, and `branch_checks.commands` can refuse
     a dropped task whose tip holds a `.lem/settings.toml` it cannot read (question 3 of the talk).
     `gather` stays as it is. Origin's base is read as this machine last fetched it, and a
     checkout with no `refs/remotes/origin/BASE` is no refusal there (decision 5): `origin`'s
     `no-base` stays for every other step, and this world takes the missing base as a fact,
     so "origin's base holds the tip" is not shown, the branch stays with its `git branch -D`
     line, and the worktree goes. `merge_world.branch_facts` still reads the local base branch.
   - `src/lem/app/landing/step.py:opened`: for the verb `clean` on a task whose status is in
     `phases.ENDS`, that world in place of `gather`. A landed task's cleanup keeps `gather` and
     its read of GitHub: `clean.landed` is not in this task. `empty_cleanup` may fold into the
     same branch when that reads simpler; its behavior stays.
   - Read the whole clean path to its end (`clean.run`, `merge_step.ran`, `step_reply`,
     `frame.Context.again`) and confirm that no other call reaches the forge for an ended task.
     `merge_step.ran` takes `phases.settled` after the act, so `step.looked` (a second `gather`)
     is not reached; check it, do not trust this line.
   - Tests in `tests/journeys/landing/test_no_github.py`: the investigator's two cases
     (commit `3d871bbe`) pass; one more for an answered task; one where git cannot reach
     origin at all (its `insteadOf` names a folder that is gone), so that a fetch would fail, and
     the clean still exits 0 (question 1); one where the checkout has no
     `refs/remotes/origin/BASE` (a task cut from the local base after a failed fetch,
     `app/tasks/heads.py:fetched`): the clean exits 0, the worktree is gone and the branch stays
     with its `git branch -D` line (decision 5); one for criterion 2, a dropped task
     whose record holds an open pull request (`landing.pull`), where the clean exits 0, the
     worktree is gone, and the forge stand-in shows the pull request open and got no call; one for
     criterion 4 that shows the row first and then its absence (question 5 of the talk): the
     row has preconditions beside the worktree (`model/owner/need.py:need`: a recorded session
     that is gone from the terminal, not parked, and more than `GRACE`, two minutes, after the
     drop or the session's start), so a read with no session or inside the grace has no row
     whether the worktree is there or not. The case records the task's session as gone, reads
     the list at a time past `GRACE` with the worktree there and finds "No session cleans the
     dropped task" for the task, then runs the clean and reads it again at that time and finds
     none. The rule of the row alone is
     `tests/unit/board/views/test_cases_owner.py::test_a_merged_or_closed_task_lacks_its_session_only_while_its_worktree_stays`;
     this case is the link from the clean to it, on the state folder the clean wrote
     (`app/owner/looking.py:look_of` reads `here.worktree(slug)`). The builder puts it at the
     lowest level that reads that state folder and controls the session and the clock. Where a lower level holds a case as well, put it
     there (`AGENTS.md`, "Checks": one journey for the path).
2. **GitHub's "does not know the repository" is a refusal.** Serves criterion 3.
   - `src/lem/adapters/forge_gh_shell.py:unanswered`: gh's words "Could not resolve to a
     Repository" become a refusal with the code `unknown-repo`, beside the one for no login. Its
     why names `OWNER/NAME` from `Gh.named()` and says that GitHub does not know it, or that gh's
     login cannot see it (untested: GitHub may give the same words for a private repository the
     login cannot read). Its fix: create it on GitHub, or point origin at a repository GitHub knows, with the
     `git -C CHECKOUT remote set-url origin ...` line of `forge_gh_origin.not_github`, then run the
     step again. Each text says "the owner" where it names a person.
   - `src/lem/adapters/forge_gh_pulls.py:Pulls.merge` gets a rule of its own (decision 6,
     question 2 of the talk). The merge step's reads before the call (`gather`'s
     `pull_identity.in_world` by `forge.pull`, and `commits` for a rebase merge) and the read
     after it (`viewed`) go through `Gh.said`, so the fix above covers them. The call itself goes
     through `tried`, and `Pulls.merge` reads `viewed` before `outcome` judges the call's words:
     when GitHub knew the repository for the read before the call and not for the call, the
     words hold `graphql:` and `denied` gives `rule`, or a lost connection on `viewed` gives
     `Unanswered`, exit 3. Criterion 3 binds that command too. So when the call's own words are
     gh's "Could not resolve to a Repository", `Pulls.merge` raises the same `unknown-repo`
     refusal before the read after the call. `merge_called.called` wrote the intent before the
     call, and it stays on the record as after any raise, for the reconcile. Every other word of
     the call keeps its path (`outcome`, `denied`).
   - Tests: the investigator's contract case in `tests/contract/test_forge.py` checks the code
     `unknown-repo` and that the why names `owner/gone`; a contract case where the merge call
     gets those words and the read after it would lose its connection, and the merge raises
     `unknown-repo`; one case in
     `tests/journeys/landing/test_no_github.py` where `lem land next SLUG` before the drop exits 1
     with that refusal, not 3.
   - `skills/lem/stages/land.md`: the sentence on `not-github` moves out of step 6 into the
     paragraph after the block of `lem land next SLUG` and `lem land STEP SLUG`, the one that says
     what a refusal is, and names both codes: a repository whose origin is not on GitHub
     (`not-github`) or that GitHub does not know (`unknown-repo`) is refused at the first command
     that asks GitHub, `lem land next SLUG` of a `ready` task among them (`app/landing/next.py:due_with`
     gathers the world with the forge), and the session tells the owner the refusal's fix once.
     Step 6 keeps no sentence of its own on it (question 4 of the talk).

## Plan talk

Who argued the plan:

- the reviewer: Codex, `codex/gpt-6.2-sol:high` from `.lem/settings.toml`; its pane's status line
  showed "GPT 6.2 Sol high". It sat alone, with no stand-in. Another family than the defender's.
- the defender: Claude Code; its pane's status line showed "Opus 5.5 high".

The talk had 7 turns: the first message, the list of five questions, the five repairs, two
holds, two refutations, two second holds, and the close.

The list, as the reviewer gave it, and how each question ended:

1. **The fetch of an ended task's cleanup asks GitHub too** (criterion 1, the decision to keep the
   fetch; `world.py:gather`, `git_cli_acts.py:fetch`): with origin on github.com and the
   repository deleted, or the machine offline, the fetch fails as `Unanswered`, exit 3, and the
   worktree and its row stay. Repaired in 2c643171, at the cause: the decision "the fetch stays"
   was reversed, and the cleanup reads origin's base as last fetched. The reviewer then found an
   issue in the changed decision: a checkout with no `origin/BASE` (a task cut from the local base
   after a failed fetch, `app/tasks/heads.py:fetched`) whose origin answers at the cleanup gets
   `no-base` from `world.origin`, and its worktree stays. Refuted with `destination.missing`,
   `step.opened` and `next.due_with`: in such a checkout every landing step refuses `no-base`
   already, the result is exit 1 with nothing removed, and the push of its fix writes
   `origin/BASE`. It held a second time and closed as a **design choice**: the cleanup with no
   fetch, against the cleanup with the fetch. The ladder took it (`stages/plan.md`, step 5):
   decision 5, by the gate (cheap), chose a third option, no fetch and a missing origin base no
   refusal for an ended task, which keeps the plan's decision and removes the reviewer's case.
2. **The merge call's own path** (criterion 3; `forge_gh_pulls.py:Pulls.merge`, `outcome`,
   `denied`, `reconcile.py:refused`): task 2's bullet asked the wrong question. Repaired in
   f0a8e573: the bullet now says that the reads before and after the call go through `Gh.said` and
   so give `unknown-repo`, and that the words reach `denied` (as `rule`) only in a window that is
   not guarded. The reviewer held it twice: a repository deleted after the locked read, then a lost
   connection on the read after the call, gives exit 3, while criterion 3 binds the command that got
   GitHub's answer; `merge_called.py:called` writes the intent before the call. Refuted with
   `denied`'s docstring and `test_a_lost_reply_before_the_merge_is_no_refusal`: a lost reply around
   the merge is `Unanswered` by design, and the next command gets `unknown-repo`. It closed as a
   **design choice**: the merge path as the repaired bullet leaves it, against a rule in
   `Pulls.merge` that keeps GitHub's answer to the call when the read after it fails. The ladder
   took it: decision 6, by the gate, chose the rule in `Pulls.merge`, since approved criterion 3
   binds every command that got GitHub's answer. The reviewer's position won; the defender's
   refutation did not hold.
3. **The cleanup keeps reads it does not use** (task 1; `branch_checks.gathered`, `commands`): a
   dropped task whose tip holds a `.lem/settings.toml` that does not parse is refused before
   `clean.ended` runs. Repaired in b31414e8: an ended task's cleanup reads a world of its own,
   `origin`, `in_worktree` and `branches` only. Closed, at the cause. Settled by the two, not
   checked by the review.
4. **The stage tells the owner at step 6, but the refusal comes at `lem land next`**
   (`skills/lem/stages/land.md`; `next.py:due_with`). Repaired in c58885e4: the sentence moves
   to the paragraph on refusals and names both codes. Closed. Settled by the two, not checked by
   the review.
5. **The test of criterion 4 could pass with no row at all** (`need.need`, `needs_agent`,
   `scope.scoped`): a read with no session, or inside `GRACE`, has no row with the worktree there.
   Repaired in 12efd174: the case shows the row before the clean and none after. Closed. Settled
   by the two, not checked by the review.

Mechanisms the repairs added: none. Repair 1 and repair 3 changed a decision of the plan (both
`root`); no layer stayed. After the talk, the ladder's decision 6 adds one rule, in
`Pulls.merge`, which sits on approved criterion 3; decision 5 adds one, a missing origin base as a
fact of the ended cleanup's world, which sits on the reversed fetch (question 1) and on
`clean.ended`, which keeps a branch no base is shown to hold.

Raised, not argued: none. Additions refused as unpriced: none.

What changed in the plan, by question and by task:

- Task 1: its own world for an ended task's cleanup, with no fetch and no read the cleanup does
  not use (questions 1 and 3); a test where git cannot reach origin (question 1); the test of
  criterion 4 shows the row before the clean (question 5).
- Task 2: the merge bullet says what the reads show, and asks for no contract case (question 2);
  the `land.md` sentence moves to the paragraph on refusals (question 4).
- After the talk, by the ladder: task 1's world takes a missing origin base as a fact, with its
  test (decision 5); task 2's merge bullet becomes a rule in `Pulls.merge`, with its contract case
  (decision 6).
- "How it works", its chart and "Decisions": the fetch is gone from an ended task's cleanup
  (question 1), and a decision names the cleanup's own world (question 3).

Agreement carries no authority: the review before the pull request reads each settled position as
a claim.

## Decisions

- An ended task's cleanup reads a world of its own, made only of what `clean.decide` and
  `clean.facts_of` read, and not `gather` with one read left out: each read the cleanup does not
  use is one more way for it to fail, as the pull request's read failed on the Mac mini and as
  `branch_checks.commands` refuses a tip whose settings do not parse. Rests on
  `model/landing/clean.py` and `app/landing/clean.py`, which read no other field of the world for
  a dropped or answered task (question 3 of the talk).
- The refusal gets its own code, `unknown-repo`, and does not share `not-github`: `not-github` says
  that origin names no repository on GitHub, and here origin names one that GitHub does not know or
  does not show; the two fixes differ. Rests on `forge_gh_origin.py` and the investigator's cause 2.
- An ended task's cleanup does not fetch: it reads origin's base as this machine last fetched
  it. A fetch of an origin on GitHub asks GitHub, and it fails (`Unanswered`, exit 3) when GitHub
  deleted the repository or the machine is offline, which criterion 1's "asks GitHub nothing"
  rules out (question 1 of the talk). A base as last fetched can only hold fewer commits than the
  base now, so `clean.ended` keeps a branch that a fresh base would let go, with its
  `git branch -D` line, and never deletes one that a fresh base would keep; the one exception is
  a base whose history was rewritten on origin since the last fetch, which this plan does not
  guard. The worktree goes either way. Rests on `model/landing/clean.py:ended` and
  `app/landing/merge_world.py:branch_facts`, which read the base only through `local_in_base` and
  the local base branch. A checkout with no `refs/remotes/origin/BASE` cleans too: the worktree
  goes and the branch stays (decision 5, taken by the gate after the talk; options: refuse
  `no-base` as every other step, fetch first, or this).
- The merge call keeps GitHub's answer to it: its own "Could not resolve to a Repository" is the
  `unknown-repo` refusal before the read after the call, since criterion 3 says "every command of
  Lem that asked it ends with exit 1" (decision 6, taken by the gate after the talk).
- The landed cleanup keeps its read of GitHub: no criterion names it, and a landed task has passed
  through GitHub by its pull request.

## What this plan does not verify

- A run on the Mac mini: the journeys stand in for it with `insteadOf` over a local bare
  repository, as the trial repository has it (`mac-mini-probe.txt` of the task).
- A private repository that gh's login cannot see: that GitHub gives it the same words is
  untested here and rests on reasoning alone, so the why names both causes.
