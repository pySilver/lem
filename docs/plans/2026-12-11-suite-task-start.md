# The start of a task has its tests

careful: yes, because the topic "A pull request says green when it should not: ... the bar went
lower" reaches every task of this part (a new test of a start rule that cannot fail lowers Lem's
own bar while the landing says green), and task 1 changes what `lem task open` refuses, the rule
behind the topics "Lem changes a developer's repository without his word: ... a protected branch
touched" and "A builder or a lead works outside its brief: it edits ... a branch it does not own".

## Acceptance criteria

Size: full, because it writes the tests of thirteen areas and the browser set of the merged list (`.claude/reviews/2026-12-08/minimal-suite/merged-list.md` of the main checkout), in fourteen parts.

1. Each kept row of area 4 (C063 to C072, without C068, and X020) has one test that fails when its rule breaks, or a kept test that holds it, named in the part's report: a task whose branch would be `main` is refused at its open and leaves no record, and that test goes red when the open skips the check of the base.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_open.py::test_a_branch_that_is_the_base_or_protected_is_refused_at_the_open_with_no_record` in `tests/unit/task/test_open.py`

## How it works

Each row of area 4 ends in one of two places, and each rule of it has one run that shows its
test fail when that rule breaks.

```mermaid
flowchart TD
  R["A row of area 4"] --> K{"Does a kept test fail when this rule breaks?"}
  K -->|"yes, for the whole row"| N["The report names the kept test"]
  K -->|"no, or only for a part"| W["The tester writes a test for the row or its missing part"]
  N --> M["One mutation run for each source line of the rule: break it, the test goes red, put it back"]
  W --> M
  M --> L["The report has the row's lines: the test and each red run"]
```

A mutation run is a temporary edit of the source line that holds the rule (a condition made
false, a call removed, a word added), one run of the one case that holds the row, by its node id
(`FILE::TEST`, and a table test's row by its id, `FILE::TEST[ROW]`), and `git -C WORKTREE checkout
-- FILE` after it. No mutation is committed. The report gives, for each run, the source line it
broke, the node id, pytest's `FAILED` line for that node and the assertion line it names (the `E`
line). A run of a whole file is no proof: the same edit can turn another case red.

The story of criterion 1's example:

1. A workspace on `main` with the settings `base = "main"` and `protected = ["release"]`, and no
   origin that answers.
2. The owner's ask opens the task `gift-note` with `--branch main`.
3. Today: the open checks only whether origin has the branch. With no origin it cannot tell, says
   so in one line, and writes the record of `gift-note` with the branch `main`. Its worktree is
   refused later, but the record stays and holds the base as its branch.
4. After: the open refuses with the code `protected` before origin's check and before any record, and the folder
   `.lem/state/tasks/gift-note` does not exist. `--branch release` is refused the same way.
5. The mutation run: the call of the base check in `open.recorded` removed, and the case goes red,
   since the task opens.

## Tasks

The level of each row is the cheapest one that shows its failure (AGENTS.md, "Checks"); the merged
list gives unit for every row but C072, a journey. Rows with the same key in the list's "One test"
column (`task-branch`: C063 to C067) go into one file and, where the inputs share a call, one
table test.

**A candidate to start from.** A Codex session wrote code for this part outside Lem, on the local
tag `archive/portable-lem` of this Mac (not on origin): 10605facb. A read-only check of 2026-12-10
(`.claude/reviews/2026-12-10/codex-extraction/verdicts-suite-and-building.md` of the main
checkout, "suite-task-start") found that its `open.py` and `where.py` repair the defect of
criterion 1, that six mutations each fail their case, and two gaps: C069 is not held whole (with
the `ENDED` check removed from `claim.item_holder`, every level stays green), and its plan file
names a test that does not exist here. Its source hunks go to the builder, its test cases to the
tester, each a start that the agent owns line by line: `git -C WORKTREE show
10605facb:PATH`. Nothing of its plan file is taken. Its hunk of `tests/journeys/test_skeleton.py`
was written against a journey without the owner's branch and worktree that
`docs/plans/2026-12-11-suite-git-acts-and-cleanup.md` (task 5) added since: the tester takes its
checks, not its lines.

The rows that kept tests may hold, each to be proven by its mutation run:

| Row | Kept test that may hold it | What may still be missing |
| --- | --- | --- |
| C064 | `tests/unit/task/test_open.py::test_a_branch_origin_has_is_refused_before_the_task_is_written` | for `--branch`, the refusal's code and the absence of the record of `other` |
| C069 | `tests/unit/task/test_open.py`: `test_an_open_task_holds_its_ticket`, `test_a_ticket_given_back_goes_to_the_new_task`, `test_a_landed_task_keeps_its_ticket_and_the_refusal_names_it`, `test_an_ended_task_that_still_owes_holds_the_ticket_and_the_refusal_names_the_step`, `test_a_backlog_item_is_claimed_by_an_open_task_and_a_gone_one_is_refused` | an ended task that held a backlog item frees it |
| C071 | `tests/unit/task/test_queue.py`: `test_a_task_queued_behind_another_waits_for_its_end_or_his_word`, `test_a_task_queued_behind_two_waits_for_each_and_a_dropped_one_for_his_word`, `test_a_task_behind_one_that_landed_may_start_and_names_the_running_ones`, `test_a_need_that_went_is_read_again_and_his_order_is_lifted_by_his_word_only` | each input its mutation run leaves green |
| X020 | `tests/contract/test_harness.py::test_the_launch_line_names_the_task_the_compaction_the_seat_the_plugin_and_the_brief` | nothing named; it compares the whole word list |

1. **The open refuses the base and a protected branch** (criterion 1, C063). Tests after, because
   two of the source lines the mutation runs break (the call in `open.recorded` and the checks of
   `where.own_branch`) exist only once the builder made them, and the plan gives the builder its
   change line by line: the tester's run 2 writes the case of criterion 1's story after the
   builder, and shows it red on the base commit.
   `src/lem/app/tasks/where.py`: the check of `named` (the chosen branch is the base or in
   `branch.protected`, refused with the code `protected`) becomes a function of its own,
   `own_branch(chosen, rules)`, which `named` calls. `src/lem/app/tasks/open.py: recorded`
   calls it for `asked.branch` when the open names one, after the retry check and before
   `published`, so that the refusal comes before origin's check and before any record, with the
   team's settings it reads already (`settings_of(found.checkout).settings.branch`). An open with
   no `--branch` checks nothing new: its branch is TYPE/SLUG, which the worktree checks. The
   candidate's two hunks are this change. It goes in a `fix(task)` commit of its own (decision 2).
   Files: `src/lem/app/tasks/where.py`, `src/lem/app/tasks/open.py`.

   The tester's run 2 writes every test of criterion 1, the rows of the kept tests above
   included, since criterion 1 holds them all:
   - **C063**, at the open: one table test in `tests/unit/task/test_open.py`, beside
     `test_a_branch_origin_has_is_refused_before_the_task_is_written`, with the rows `main` (the
     base) and `release` (protected), each refused with the code `protected` and no folder
     `tasks/gift-note` after it. The workspace has no origin, so that origin's check cannot
     refuse it first. Red on the base commit: the first run takes `open.py` and `where.py`
     back from the commit before the builder's `fix(task)` commit (`git -C WORKTREE checkout
     BASE -- src/lem/app/tasks/open.py src/lem/app/tasks/where.py`), both rows go red, and
     `git -C WORKTREE checkout HEAD -- FILE` puts each back. Two mutation runs on the builder's
     code: the call in `open.recorded` removed (the `main` row goes red), and the protected part
     of `own_branch` removed (the `release` row goes red). The worktree's own refusal of the base (`where.named`) is the row
     `main` of C065 below.
   - **C065, C066, C067**, the worktree, in a new file `tests/unit/task/test_worktree.py` over
     `lem.app.tasks.worktree.worktree` on a real repository (`tests/fakes/repo.py: RealRepo`),
     each refusal by its code with the refs (`git show-ref`), the files at the path and the task's
     record as they were before it:
     - C065, one table test over a path `.lem/worktrees/gift-note` that is there already: on a
       detached HEAD, on the branch another task of the workspace records (`fix/other`, so the
       row is the row's "another task's branch"), and on `main`; each refused with
       `worktree-branch`. One more row asks `--branch main` for a fresh task and is refused with
       `protected` (`where.named`). Mutation runs: `heads.on_branch` returns at once (the three
       path rows), and the base part of `where.own_branch` removed (the `--branch main` row).
     - C066: `--checkout` naming another repository (the teammate's clone of `RealRepo`) is
       refused with `checkout`; the task's record, the worktree's path and the teammate's
       `git status` and branches are as they were. Mutation run: `where.checkout_refusal` returns at once.
     - C067: origin's `main` is one commit ahead of the main checkout's `main` first (the
       teammate's `RealRepo.outside_commit("main", ...)`), so a cut from the local base and a
       fetch each leave a mark. A fresh task's worktree is `.lem/worktrees/gift-note` on the
       branch the record names, its `HEAD` at origin's new tip, and the main checkout stays on
       `main` at its own commit; a path that is there as a plain folder is refused with
       `worktree-branch` and git makes no worktree, no branch and no fetch (`git worktree list`
       and `git show-ref`, `refs/remotes/origin/main` too, as they were). Mutation runs: the path
       of `where.worktree` changed, `worktree.start_of` gives the local base (`bases.chosen(...)`
       with no `origin/`), and `worktree.made` cuts a worktree although the path is there
       (`fresh` read as true).
   - **C069**: one more case in `tests/unit/task/test_open.py`, or rows of the existing item case:
     a backlog item that a `landed`, a `dropped` or an `answered` task started from is claimed by
     the new task, which opens `shaping`. The rest of the row is the kept cases of the table
     above. Mutation runs, one for each source line of the claims, each with the case it turns red:
     - the `ENDED` condition of `claim.item_holder` removed: the new case;
     - the `item-held` refusal of `claim.claimed` skipped:
       `test_a_backlog_item_is_claimed_by_an_open_task_and_a_gone_one_is_refused`;
     - the refusal of `claim.ticket_claim` skipped: `test_an_open_task_holds_its_ticket`;
     - `not tickets.owed(task, None)` dropped from `claim.released`:
       `test_an_ended_task_that_still_owes_holds_the_ticket_and_the_refusal_names_the_step`;
     - `task.status in RETURNED` in `claim.released` read as false:
       `test_a_ticket_given_back_goes_to_the_new_task`;
     - `claim.released` gives true for a `landed` task:
       `test_a_landed_task_keeps_its_ticket_and_the_refusal_names_it`.
   - **C070**: one table test of the git runner, `lem.adapters.git_cli_shell.Shell`, over two
     real repositories, `a` and `b`. Each row puts one variable in the runner's `environ`, naming
     `b`, and runs in `a` the one read whose answer that variable changes (each checked by hand,
     git 2.55.0, 2026-12-11): `GIT_DIR` with `rev-parse --absolute-git-dir`, `GIT_WORK_TREE` with
     `rev-parse --show-toplevel`, `GIT_COMMON_DIR` with `rev-parse --git-common-dir`, and
     `GIT_INDEX_FILE` with `rev-parse --git-path index`; each answer names `a`. Each row runs
     through both paths of the runner, `Shell.said` (over `Shell.tried`) and `Shell.output` (over
     `Shell.raw`), so eight rows. Real git, no `Mock` of `subprocess` (decision 4). File: a new
     `tests/unit/task/test_git_environment.py`. Mutation runs: each name taken out of `AIMED`
     alone (four runs, each turns red the two rows of its variable), and `own(...)` in
     `Shell.raw` replaced by the environment as it came (the four rows of `Shell.output` go red).
   - **C071**: the kept cases of the table above. At the start the owner's order and a need wait
     the same way: both are names in `Task.after`, and `src/lem/model/task/behind.py` reads only
     their statuses. A read again is where they part: it lifts a need, and only his word lifts his
     order (`src/lem/model/task/read.py: removal_refusal`). Mutation runs, one for each source
     line of the two rules: `STARTED` takes `open` too (a task behind an open one starts),
     `STARTED` takes `dropped` too (a task behind a dropped one starts with no word of his), the
     dropped branch of `behind` removed (a dropped dependency reads as `queued`, not
     `after-dropped`), `waited` gives no wait for a name no record has, and the `order` refusal
     of `removal_refusal` removed (a read again with no `--after` lifts his order while `first`
     builds; `test_a_need_that_went_is_read_again_and_his_order_is_lifted_by_his_word_only` goes
     red). An input that a run leaves green gets a row of the existing table, never a new file.
   - **X020**: the kept case. Two mutation runs in `src/lem/adapters/claude_launch.py`: the
     `LEM_TASK=` word dropped, and the word `--dangerously-skip-permissions` added after
     `claude`.
   - **C064**: an edit of the kept case. Its open with `--branch fix/gift-note` checks the code
     `branch-taken`, as the open by its slug does, and one assertion after both opens checks that
     neither `tasks/gift-note` nor `tasks/other` is there. Mutation runs: `taken.checked` returns
     None before its refusal (both opens go through); `taken.names` gives the TYPE/SLUG names
     although `--branch` names one (the `--branch` open goes through); and in `open.published`
     the check of origin moves after the record's write (both opens still refuse, and the
     folder assertion goes red).
   - **C072**, the journey `tests/journeys/test_skeleton.py::test_a_fast_track_task_lands_and_each_step_is_the_due_one`:
     the owner's own session is a pane of the fake terminal, selected, and the session's caller;
     after the open the journey runs `lem session open SLUG --why new`, and one session opens.
     At the proposal it asserts: the main checkout's `HEAD` and its `git status --porcelain` are
     as they were before the open; origin's branches are `main` and the task's branch only; the
     owner's pane is still the selected one, and the terminal got no select call. The existing
     checks of the owner's branch and worktree stay as they are. Four mutation runs, each a call
     added beside the code's own, and each a call git carries out: `lem session open` selects the
     session it opened; the proposal's push also sends the task's tip to a second branch of
     origin; the start of the landing runs `git checkout --detach` of the task's branch in the
     main checkout (a plain checkout of that branch fails there, since the task's worktree holds
     it, so the main checkout's `HEAD` moves only when detached); the start of the landing writes
     an untracked file at the main checkout's root, with `HEAD` as it was (`git status
     --porcelain` shows it). Each `E` line names one of the
     new assertions; a run that goes red elsewhere is no proof, and the tester changes the
     mutation or the case until it goes red there.

   The tester writes no file of the application: a mutation run is a temporary edit that `git
   checkout -- FILE` takes back before the next run, never a commit. The tester's run 2 starts
   after the builder of task 1 ended, so each mutation run breaks the code as it will land, and
   no run meets an edit in progress.

## Plan talk

Who argued the plan, 2026-12-11:

- the reviewer: Codex, model GPT 6.2 Sol, effort high, as its pane's status line showed them, on
  the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`. It sat alone, and it is another family
  than the defender's.
- the defender: Claude Code, model Opus 5.5, effort high, as its pane's status line showed them.

The talk had 7 turns and the reviewer's list 7 questions; all 7 ended settled, each by a repair of
this plan. Each position below is settled by the two, not checked by the review.

1. **The mutation runs of the new branch guard need the builder's code** (task 1, the order of
   tester and builder). Settled at the cause: the decision "tests first" of task 1, the planner's
   choice with no criterion or ruling behind it, became "tests after"; the case of C063 still
   shows red on the base by its first run, with `open.py` and `where.py` taken back from the commit
   before the builder's `fix(task)` commit. The reviewer: "closed, at the cause". Settled by the
   two, not checked by the review.
2. **C070 read one variable on one path** (decision 4, `git_cli_shell.Shell.tried`, `Shell.raw`,
   `own`). Settled: a table of the four variables, each with the read git changes for it (checked
   by hand on git 2.55.0), through `Shell.said` and `Shell.output`, and a mutation run for each
   name of `AIMED` and for `own` in `Shell.raw`. Settled by the two, not checked by the review.
3. **C071 had no run on a read again that lifts his order** (`read.removal_refusal`). Settled: the
   kept case `test_a_need_that_went_is_read_again_and_his_order_is_lifted_by_his_word_only` joins
   C071, with a mutation run that removes the `order` refusal. Settled by the two, not checked by
   the review.
4. **C069 named no run for a live item claim or an owed ticket** (`claim.claimed`,
   `claim.released`). Settled: a mutation run and its case for each source line of the claims,
   and `test_an_ended_task_that_still_owes_holds_the_ticket_and_the_refusal_names_the_step` in
   the table. Settled by the two, not checked by the review.
5. **C072's checkout mutation could not reach its assertion** (a plain checkout of a branch that
   a linked worktree holds fails). Settled: a detached checkout moves the main checkout's `HEAD`,
   and a fourth run writes an untracked file for the status assertion. Settled by the two, not
   checked by the review.
6. **C067 could not tell origin's base from the local base, nor see a fetch**
   (`RealRepo.init`, `worktree.start_of`). Settled by a repair (origin's `main` one commit ahead,
   a run on `start_of`, `refs/remotes/origin/main` in the refs compared) and, on the reviewer's
   hold, a refutation: the case makes its record with `tests/unit/task/spaces.py: made`
   (`tasks.create`, no git) and runs no open, and the fresh row and the plain-folder row each run
   on their own `RealRepo`, so nothing fetches before the worktree call. Settled by the two, not
   checked by the review.
7. **C064 checked no code and no record for an open with `--branch`**
   (`test_a_branch_origin_has_is_refused_before_the_task_is_written`). Settled: an edit of the
   kept case checks `branch-taken` and the absence of both records, with runs on `taken.checked`,
   `taken.names` and the order in `open.published`. Settled by the two, not checked by the review.

No repair added a mechanism (a guard, a job, a cache, a flag, a retry): each added a case, a row
or a mutation run. No question was raised after the list, and no addition was refused.

What changed in the plan, all in task 1: its mark (tests after, question 1), and the cases and
mutation runs of C063 (1), C070 and decision 4 (2), C071 (3), C069 (4), C072 (5), C067 (6) and
C064 (7).

## How it holds the load

The approval's load is the whole feature's: about 159 new test functions, and the six fast levels
of a landing in about the time of main plus 1 to 2 minutes (the list's unmeasured estimates). This
part adds about 6 test functions (an unmeasured estimate): four unit files' cases on a real
repository in a temporary folder with no network (C063, C065 to C067, C069, C070) and no new
journey. The journey edit makes this landing run `tests/journeys/test_skeleton.py` once, since
the diff reaches it; after the merge it runs at night and before a release only.

## Decisions

1. **Criterion 1's test line is the case of its example, and the other rows are proven by their
   mutation runs.** The case of C063 at the open is red on the base commit, so `lem criteria red`
   can check it. The cases of the other rows check behavior the base has already, so they pass
   on the base too, and such a line would be refused there; the criterion names its own proof for
   each row ("a test that fails when its rule breaks"), which the mutation runs in the report give.
   Undo: test lines for the other rows, once Lem has a proof run for a change that adds tests only.
2. **A repair of Lem's behavior in a part of tests.** The shape says this part changes no
   behavior, but criterion 1's example fails on the base: an open with `--branch main` and no
   origin that answers writes its record. It goes in a `fix(task)` commit of its own. Undo: revert
   that commit, and the case of C063 goes red.
3. **C065's "another task's branch" is a branch another task of the workspace records.** The
   worktree's check (`heads.on_branch`) refuses every branch that is not the task's own, so a
   branch of another task is one input of it, and the case uses that input, as the row says.
   Undo: another row of the table.
4. **C070 runs real git through the runner.** A `Mock` of `subprocess.run` checks the words of the
   call, and goes green when the runner gives git the variables another way; a real git that
   answers from the first repository shows the effect the row is about. Each variable aims git
   at another place by its own read, so each gets its row, and the runner's two paths each build
   their own environment, so each gets its rows. Undo: the candidate's case.
5. **C068 is left out**, as criterion 1 says: the merged list holds it until the owner answers
   Opus Doubt 6 and Fable Doubt 4.

## Not verified

- An open with no `--branch` whose TYPE/SLUG is a protected name: the type comes after the open,
  and the worktree refuses that name (C065's `--branch main` row holds the same check).
- A branch of the protected list given as a pattern: `own_branch` matches names exactly, and no
  row asks for more.
