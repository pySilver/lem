# The acts on git and the cleanup have their tests

careful: yes, because the topic "A pull request says green when it should not: ... the bar went
lower" reaches every task: a new test of a git act that cannot fail lowers Lem's own bar while the
landing says green; and task 1 changes two acts of Lem on git, the push of a feature's sync and
split and the fast-forward of the owner's checkout, which the topics "Lem changes a developer's
repository without his word: a push, ... a protected branch touched" and "The landing lets
through a change ... aimed at a protected branch" name.

## Acceptance criteria

Size: full, because it writes the tests of thirteen areas and the browser set of the merged list (`.claude/reviews/2026-12-08/minimal-suite/merged-list.md` of the main checkout), in fourteen parts.

1. Each kept row of area 3 (C047 to C062, and X057) has one test that fails when its rule breaks, or a kept test that holds it, named in the part's report: a real push with a lease is refused when origin moved, and origin keeps the other commit, and that test goes red when the push drops its lease.
   - no test: most tests of this part check behavior the base commit has already, so they pass on the base too (decision 1); the proof of each row is a mutation run of one node that goes red when the row's rule breaks, named in the builders' reports and in the task's report
2. Every push of Lem, including the push of a feature sync and of a feature split, obeys the protected-branch list, and a push to a protected branch pushes nothing and says why.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_protected_feature_push.py::test_a_protected_branch_receives_no_push` in `tests/contract/test_protected_feature_push.py`

## How it works

Each row of area 3 ends in one of two places, and each rule of it has one run that shows its
test fail when that rule breaks. A row whose rule lives on more than one source line (a handler
for each tool, a check for each push) has one run for each of those lines.

```mermaid
flowchart TD
  R["A row of area 3"] --> K{"Does a kept test fail when this rule breaks?"}
  K -->|"yes, for the whole row"| N["The report names the kept test"]
  K -->|"no, or only for a part"| W["A builder writes a test for the row or its missing part"]
  N --> M["One mutation run for each source line of the rule: break it, the test goes red, put it back"]
  W --> M
  M --> L["The report has the row's lines: the test and each red run"]
```

A mutation run is a temporary edit of the source line that holds the rule (a condition made
false, a call removed, a flag dropped), one run of the one case that holds the row, by its node id
(`FILE::TEST`, and a table test's row by its id, `FILE::TEST[ROW]`), and `git -C WORKTREE checkout
-- FILE` after it. No mutation is committed. The report gives, for each run, the source line it
broke, the node id, pytest's `FAILED` line for that node and the assertion line it names (the `E`
line). A run of a whole file is no proof: the same edit can turn another case red.

The story of criterion 1's example, as the C052 case runs it:

1. A repository with a bare origin. The task branch `task` is on origin at commit A.
2. Lem's last push was A, so A is the lease of its next push.
3. A teammate pushes commit T onto origin's `task`, a fast-forward of A, after Lem read origin:
   the case makes the adapter's read of origin (`Rewrite.on_origin`) give A, as it was at the
   read, since a read after the teammate's push finds T and refuses before git runs.
4. Lem pushes its commit L with the lease A (`GitCli.push(worktree, "task", A, commit=L)`).
5. Git refuses the push: `GitRefused` with `lease` true, and origin's `task` is still at T.
6. The mutation run: the adapter's `--force-with-lease=refs/heads/task:A` becomes `--force`, and
   the case goes red, since origin's `task` is then at L.

The story of criterion 2, as its contract case runs it:

1. A repository with a bare origin and the feature report-notes, its branch
   `feature/report-notes`, its worktree and one part.
2. The feature's branch has a commit that origin lacks.
3. The owner commits `protected = ["feature/report-notes"]` into `.lem/settings.toml` of the main
   checkout.
4. The sync's push (`sync_push.pushed`), the split's push (`split_branch.pushed`) and the
   landing's push (`propose_push.sent`, with the world it read before step 3) each raise a
   refusal with the code `protected` whose words name `feature/report-notes` and
   `branch.protected`.
5. Origin's `feature/report-notes` is where it was before (for the split: origin has no such
   branch).

On the base commit step 4 does not happen: the three pushes go, and the case is red there.

## Tasks

The level of each row is the cheapest one that shows its failure (AGENTS.md, "Checks"). Rows with
the same key in the list's "One test" column go into one table test, one row of it for each
input.

**A candidate to start from.** A Codex session wrote code for this part outside Lem, on the local
tag `archive/portable-lem` of this Mac (not on origin): 1e36bea2b (the protected check before a
push) and 33be7d7d1 (the fast-forward repair and a test for each row). A read-only check of
2026-12-10 (`.claude/reviews/2026-12-10/codex-extraction/verdicts-suite-five.md` of the main
checkout) reproduced both defects of the base. A builder takes a file of it with `git -C WORKTREE
checkout SHA -- PATH` or a hunk by hand, and owns each line it takes: the candidate's tests carry
the doubts each task below names, and no mutation run of it is on record. Nothing of the
candidate's plan file, of `src/lem/app/landing/clean.py`, of its second case in
`tests/contract/test_protected_feature_push.py` but the proposal row, or of the Herdr row
(`herdr_commands`) is taken (decision 3); its one line in `src/lem/app/landing/propose_push.py`
is written by hand, since its commit conflicts in that file (decision 2).

The rows that kept tests may hold, each to be proven by its mutation run:

| Row | Kept test that may hold it | What may still be missing |
| --- | --- | --- |
| C047 | `tests/unit/landing/test_start.py::test_a_protected_task_branch_or_the_base_starts_no_landing` (a guard of `docs/rulings/history.md`) | the delete and the merge, and a branch of the list that is not the task's |
| C053 | `tests/model/test_clean.py::test_nothing_goes_from_a_protected_branch_or_a_worktree_with_changes` | detached, in progress (rebase, merge, pick) and in use by another checkout |
| C054, C055 | `tests/model/test_clean.py::test_a_branch_goes_only_when_its_commits_are_landed_or_held_by_a_base` | each input its mutation run leaves green |

`tests/contract/suites/git.py` holds cases for C051, C052, C056 and C060, but no test file runs
it since the deletion of 2026-12-08 (`tests/contract/test_git.py` at 2b0b24b0c was its runner), so
none of them is a kept test (decision 4).

1. **The two repairs, and criterion 2** (criterion 2, C058). The push of a feature's sync
   (`src/lem/app/tasks/sync_push.py: pushed`), of a feature's split
   (`src/lem/app/tasks/split_branch.py: pushed`) and of a landing
   (`src/lem/app/landing/propose_push.py: sent`, which `lem land propose` and the stop answer's
   merge, `stop_merge.pushed`, both call; decision 2) check the protected list just before git
   runs:
   one function reads `branch.protected` and the base from the main checkout's team settings
   (`lem.settings.load.team_of`, `base_of`) and raises the refusal of
   `lem.model.landing.invariants.protected(branch, rules, "pushes")`; nothing is pushed then. The
   candidate's `src/lem/app/branch_writes.py` is that function. The fast-forward
   (`src/lem/adapters/git_cli_acts.py: Branches.fast_forward`) reads the commit of the ref first,
   fast-forwards to that commit, and refuses with `GitRefused` when the checkout's head is not that
   commit after git's `merge --ff-only`: on the base, a checkout one commit ahead of origin gets
   git's "Already up to date", and Lem returns its local head as if it had followed. Its one caller
   on that path, `src/lem/app/landing/merged.py: followed`, then writes its "did not follow" line
   for that checkout, as for every other refusal; `src/lem/app/tasks/sync_tip.py: brought` returns
   before the fast-forward when the worktree holds origin's tip, so the sync does not change. Tests:
   `tests/contract/test_protected_feature_push.py` with the case of criterion 2, one table test
   `test_a_protected_branch_receives_no_push` of three rows: the split and the sync (the
   candidate's first case) and the landing's push (the proposal row of the candidate's second
   case, its delete row left out by decision 3), so that criterion 2's test line selects all
   three; the candidate's line in `propose_push.sent` is taken by hand, since its commit
   conflicts in that file), and
   a contract table test of C058 over the real adapter: another branch, a detached head, a local
   commit, and a diverged history are each refused, with the head and the files as they were. Both
   are red on the base commit; a builder shows that once, then the mutation runs. Files: the
   four source files and the new `src/lem/app/branch_writes.py`, the two contract files
   (`tests/contract/test_git_acts.py` for C058, which task 2 extends).
2. **The real git acts** (C051, C052, C056, C057, C060). Contract cases over the real adapter
   (`lem.adapters.git_cli.bind`) on a repository with a bare origin (`tests/fakes/repo.py:
   RealRepo`), in `tests/contract/test_git_acts.py`: a table test `git-push` (C051: the push sends
   the named commit, not the branch's later head; C052: criterion 1's story above), a table test
   `git-delete` (C056: a local branch and origin's branch, each deleted only at the expected
   commit, through `git_cli_acts` and `forge_gh_pulls.Refs.delete_ref`; C057: the removal of a
   dirty worktree fails and its files stay), and C060: the reset refuses a dirty worktree, a moved
   head and an ignored path that the reset would write, and keeps the bytes of each. The moved
   head moves after the reset's first read of it, never before the call: the case
   `test_a_reset_preserves_a_commit_made_after_its_tip_check` of `tests/contract/suites/git.py`,
   with the hook of its old runner (`after_reset_tip_check` of `tests/contract/test_git.py` at
   2b0b24b0c, which wraps `git_cli_acts.clean` to make the commit), asserts that HEAD is the new
   commit and its bytes and the earlier ones are there. Its mutation run drops the expected value
   from the ref transaction of `git_cli_ref.reset_prepared` (`update HEAD {target} {expect}`
   without `{expect}`), the check a commit made after the first read meets. A moved head before
   the call (the candidate's form) stops at the first check of `Branches.reset` and may be a
   second row. The
   candidate's `tests/contract/test_git_actions.py` has these cases; its C052 case patches
   `git_cli_acts.Rewrite.on_origin`, which the builder checks still names the read of the lease on
   this base. Files: `tests/contract/test_git_acts.py`.
3. **The rules of the acts, at the unit level** (C047, C048, C049, C050, C053, C054, C055, C059).
   A table test `invariants` over `lem.model.landing.invariants.protected`: each branch of the
   protected list is refused for a push, a delete and a merge; the base is refused for a push and
   a delete and takes a merge (decision 5); a base that the protected list names too is refused
   for a merge as well (a part's base is its feature's branch, `bases.chosen`, which the owner
   may protect, and `settings/checked.py: branch` refuses that overlap only for the project's
   base): `feature/report-notes` as both; a task's branch is refused for none. C048, through
   the step itself, not the model alone: `lem.app.landing.propose.act` on the ports of
   `tests/fakes/ports.py` (`ModelGit`, `LocalForge`), with the picture its first check
   (`propose_picture.picture_ready`) reads made ready, for a task whose branch the rules protect
   and for one on the base, refuses with the code `protected`; after it origin's branch is where
   it was, and the fake forge has no pull request opened or edited and no comment. The forge's
   read in `world.gather` (`pull_identity.in_world`, `find_pulls`) is no failure of the row: its
   failure is "a push to a shared branch", and a read writes nothing; the row's "forge call" is
   read as a forge write. Its mutation run removes the `protected` line of
   `propose_gates.gates`. C049: `propose.adopted` adopts only the pull request whose head
   is Lem's recorded push. C050: `propose_push.sent` refuses with the code `tip` when the branch
   moved after the step read it, and calls no push. A table test `clean` over
   `lem.model.landing.clean.decide` for the inputs the kept tests leave (C053: a dirty, detached,
   rebasing, merging, picking or elsewhere-registered worktree; C054: a dropped task's branch with
   commits no base holds; C055: a branch with work past the merged head), each by the result the
   code gives for it: C053's inputs and C055's are refusals, each by its code (C055's is
   `unmerged`); C054's is no refusal but the `Sweep` of `clean.ended`, with `worktree` true,
   `branch` false and its `branch_left` line that names the branch: the worktree goes, and the
   branch stays.
   C059: `lem.app.landing.merge_world.base_checkout` picks the main checkout on the base, or the
   owner's linked worktree on the base, and none otherwise. The candidate's
   `tests/unit/landing/test_git_actions.py` has these cases; its C050 case matches the word
   "moved", which becomes the refusal's code. Files: `tests/unit/landing/test_git_acts.py`, helpers
   in `tests/unit/landing/worlds.py`.
4. **The feature's sync and split, and the tools that do not answer** (C061, X057). C061: a sync
   refuses a dirty worktree (`sync_tip.ready`), by its refusal's code. Which builder commit is
   refused is the code's rule in `sync_tip.brought`, and the cases call `brought` itself with
   origin's branch at A, on the model git of `tests/fakes/git.py` (`ModelGit`: `commits`,
   `merge_tree`, `tree` and `reset` are there), never with a commit list or a merge handed in:
   - a builder's commit B on top of A: `brought` returns B, and nothing is reset (the
     docstring's "taken as it is, while it holds origin's branch");
   - origin moved to A2 on another line, and the head is a builder's commit: refused with the
     code of `sync_stops.diverged`, and the head is still the builder's commit;
   - origin moved to A2, and the head is a merge with the sync's subject whose tree is the one
     git makes of its parents (the sync's own merge that never reached origin): that merge is
     reset to its first parent, and the worktree is fast-forwarded to A2;
   - origin moved to A2, and the head is a merge with the sync's subject whose tree differs (a
     builder's resolution): refused as diverged, and the head and its files are as they were.
     This is the case that goes red when the sync starts to drop a builder's resolution; its
     mutation run removes the tree comparison of `own_merge`.
   `sync_tip.undone` with no merge resets nothing. A split pushes nothing when origin has the
   feature's branch (`split_branch.pushed`). The fake git where it holds those facts; a `Mock`
   only where no fake reaches the call. The case
   `test_a_sync_cut_before_its_push_drops_its_own_merge_once_a_part_merged` of
   `tests/journeys/test_feature_sync.py` at 2b0b24b0c is the source of the last two inputs. X057: each runner of a
   tool (`git_cli_shell`, `forge_gh_shell`, `tracker_gh_shell`, `agterm_ctl`, `plannotator_run`),
   with its program absent and with a program that sleeps past the runner's time limit set to 0.1
   seconds, raises `Unanswered` or a refusal that names the tool, never an empty answer; the test
   asserts no time. Files: `tests/unit/task/test_feature_git_acts.py` and
   `tests/unit/landing/test_tool_answers.py`.
5. **One journey of the landing's end** (C062). The kept journey
   `tests/journeys/test_skeleton.py::test_a_fast_track_task_lands_and_each_step_is_the_due_one`
   runs the merge, `lem land merged` and the cleanup on real git; it gets, made before the
   landing, the owner's own branch `owner-notes` at the task's tip with no worktree (so that git
   deletes it when a delete names it with the cleanup's expected commit, and
   `Branches.branch_delete` does not refuse it for a worktree), and the owner's own linked
   worktree on a branch of its own, `owner-wip`, at another commit. After the cleanup it asserts
   that the task's worktree, its branch and origin's branch are gone, `owner-notes` and
   `owner-wip` and that worktree are at their commits, and the main checkout is at origin's
   `main`. Three mutation runs, each a call added beside the code's own, never one that replaces
   it, so that the steps before the owner's checks still pass: the follow step skipped
   (`merged.followed` returns at once); a second `branch_delete` in `clean.swept` that names
   `owner-notes` with the task's expected commit; a second `worktree_remove` in `clean.swept`
   that names the owner's worktree. The `E` line of each run names an assertion about what the
   owner keeps (the main checkout, `owner-notes`, the owner's worktree); a run that goes red at a
   check of the cleanup's answer or of the task's own branches is no proof, and the builder
   changes the journey until it goes red there. Files: `tests/journeys/test_skeleton.py`.

Each builder: the red run on the base commit where its task says so; one mutation run for each
source line that holds a rule of a row it holds, new test or kept: X057 has two for each of the
five runners (the handler of the absent program and the handler of the time limit, ten runs),
criterion 2 one for each check before a push (the sync's, the split's, the landing's), and a
table test one for each input whose result comes from a line of its own. Each run in its report
names the source line it broke, the node id it ran, and pytest's `FAILED` and `E` lines for that
node; then its tests green and the gates clean. It runs the unit, model, contract or journeys level of its own files only. The five tasks run one
after another, never two at one moment: a mutation run edits a source file in the shared worktree,
and a test another builder runs at that moment imports the edit (task 3 breaks
`merge_world.base_checkout`, which task 5's journey runs through `lem land merged`), so its red or
green says nothing. Task 2 also writes `tests/contract/test_git_acts.py`, which task 1 makes.

## Plan talk

Who argued the plan:

- the reviewer: Codex, `gpt-6.2-sol` at `high` (its pane's status line: "GPT 6.2 Sol high"),
  the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`; one reviewer sat, no stand-in;
- the defender: Claude Code, Opus 5.5 at `high` (its pane's status line: "Opus 5.5 high").

Six turns, nine questions in the reviewer's first list, none raised after it, no addition
refused. The bound of the rules is 4 × 9 + 2 = 38 turns.

The list, numbered as the reviewer gave it:

1. **A branch protected after the step read the rules still takes the landing's push** (criterion
   2, Decision 2; `world.gather`, `propose_push.sent`, `stop_merge.pushed`). Open, a design
   choice. The defender first refuted it (the gates of `propose_gates.gates` and
   `stop_files.refusals` read the list in the same step; `world.land_now` reads a settings edit at
   the next merge); the reviewer held it, since `land_now` gives that cutoff for `branch.land`
   only and a commit hook of the stop answer can run for minutes after the read. The repair,
   c1d342f7d, changed Decision 2: the check goes before each of Lem's three pushes, the landing's
   `propose_push.sent` too. The reviewer held it a second time: the new read still runs before
   `Rewrite.push` asks origin (`Rewrite.on_origin`, `src/lem/adapters/git_cli_acts.py`), and the
   owner can protect the branch during that wait; and criterion 2's test line still selects only
   the feature case, while task 1 puts the landing's check in a second case. The two positions:
   - the plan as the talk left it: a check of the list just before each of the three pushes,
     in the app, with the short wait of the adapter's read of origin after it (cite: Decision 2,
     `propose_push.sent`, `sync_push.pushed`, `split_branch.pushed`);
   - the reviewer's: a check that leaves no edit of `branch.protected` without a cutoff, and a
     criterion 2 test line that selects the landing's case too (cite: `Rewrite.push`,
     `Rewrite.on_origin`, the test line of criterion 2).
   `stages/plan.md`, step 5, took it: the gate's judge answered "cheap" (no ruling says when Lem
   reads the list; the options differ only when the owner protects a running task's branch
   during one step; a move of one check and one test row reverses it), so the kept option stands,
   logged as decision 7 `--by gate`: a check just before each of the three pushes, with the
   cutoff written into Decision 2, and criterion 2's test line on one table test of the three
   pushes.
2. **Two builders' mutation runs share one worktree** (tasks 3 and 5, "Tasks"). Settled: the five
   tasks run one after another (c58e01f04). Settled by the two, not checked by the review.
3. **C061's cases did not reach the rule of `sync_tip.brought`** (task 4). Settled: four inputs
   through `brought` on the model git, one of them the merge with a builder's resolution, whose
   mutation removes the tree comparison of `own_merge` (ace86d18b). Settled by the two, not
   checked by the review.
4. **C048 at the model level could not show no push and no forge write** (task 3). Settled: the
   step `propose.act` on fake ports, with no push and no forge write after the refusal; a forge
   read is no failure of the row (52ebfa9db). Settled by the two, not checked by the review.
5. **One red node for rules with separate handlers** (X057, criterion 2; "Each builder"). Settled:
   one mutation run for each source line that holds a rule (930a329a8). Settled by the two, not
   checked by the review.
6. **C060's moved head moved before the reset's first read** (task 2). Settled: the head moves
   after that read, with the old runner's hook, and the mutation drops the expected value of
   `reset_prepared` (2b25738f3). Settled by the two, not checked by the review.
7. **C062's wrong-branch mutation went red at the cleanup's answer** (task 5). Settled: the
   owner's branch has no worktree, each mutation adds a call beside the code's own, and each red
   must name an assertion about what the owner keeps (35e298882). Settled by the two, not checked
   by the review.
8. **C054 is no refusal** (task 3). Settled: the `Sweep` of `clean.ended` that keeps the branch
   (84fb81f3d). Settled by the two, not checked by the review.
9. **A base the protected list also names** (task 3, Decision 5). Settled: a row with
   `feature/report-notes` as both, refused for a merge (125879faf). Settled by the two, not
   checked by the review.

Mechanisms a repair added: the check of the protected list before the landing's push
(`propose_push.sent`, question 1). It sits on Decision 2, which rested only on the planner's
choice and which the repair reversed; the reviewer's word: "holds, at the cause". No layer
stayed.

What changed in the plan, by question and by task: task 1 (question 1: the landing's push
checks the list, the story of criterion 2 has a third push); task 2 (question 6); task 3
(questions 4, 8, 9); task 4 (question 3); task 5 (question 7); "How it works" and "Each builder"
(question 5); the order of the tasks (question 2); Decisions 2 (question 1) and 5 (question 9).

## How it holds the load

The approval's load is the whole feature's: about 159 new test functions, and the six fast levels
of a landing in about the time of main plus 1 to 2 minutes (the list's unmeasured estimates). This
part adds about 12 test functions (an unmeasured estimate: one table test for each key of the "One
test" column, one for each other row): seven at the unit level, each a call of a function with no
sleep, and five contract cases on real git in a temporary folder, with no network. The journey
edit makes this landing run `tests/journeys/test_skeleton.py` once, since the diff reaches it;
after the merge it runs at night and before a release only.

## Decisions

1. **Criterion 1's line is `- no test:` with the mutation runs as the proof.** Most tests of this
   part check behavior that the base commit has already, so they pass on the base too, and `lem
   criteria red` refuses such a line ("passes on the base commit too, so it does not test the
   change", `src/lem/model/landing/checks_red.py`). The criterion names its own proof ("that test
   goes red when the push drops its lease"): a red run when the rule breaks. The same form as the
   part suite-merge (`docs/plans/2026-12-08-suite-merge.md`, decision 1). Criterion 2 has a test
   line, since its case is red on the base. Undo: test lines under criterion 1, once Lem has a
   proof run for a change that adds tests only.
2. **The check before a push goes before each of Lem's three pushes**: the feature's sync, its
   split, and `propose_push.sent`, the one push of a landing, which `lem land propose` and the
   stop answer's merge (`stop_merge.pushed`) call. The gates of those two steps read the rules at
   the step's start (`propose_gates.gates`, `stop_files.refusals`), and a commit hook of the stop
   answer (`stop_files.committed`) can run for minutes after that read; Lem names no cutoff for
   `branch.protected` as `world.land_now` does for `branch.land`, and criterion 2 says every push.
   The read is the main checkout's team file (`settings/base.py`), so a settings file that does
   not read at that moment refuses the push with its fault, and nothing is pushed. An edit of
   `branch.protected` that comes after that read, while the adapter reads origin and git pushes
   (`Rewrite.push`), counts from the next push. Changed in the plan talk (question 1): the plan
   first left the landing's push out; the gate settled the rest (decision 7 of the log). Undo:
   the call in `propose_push.sent`.
3. **The cleanup gets no new check.** The candidate also reads the settings again before the
   cleanup's deletes; criterion 2 is about pushes, `clean.decide` already refuses a protected
   branch (`src/lem/model/landing/clean.py`), and the review of 2026-12-10 found the cost: settings
   that do not read stop a cleanup. Undo: the call in `clean.swept`.
4. **The cases of C051, C052, C056, C057, C058 and C060 are a file of this part, not a runner of
   `tests/contract/suites/git.py`.** That suite holds about 35 cases, most of them rows of other
   areas or of no row of the list, and the list counts these rows as five test functions. A
   builder may copy a case's body from the suite. The suite stays as it is, with no runner, for the
   lead of the feature's end. Undo: a runner class of the suite, and the file of this part goes.
5. **C047: the base takes Lem's merge through its pull request.** The row says the base is refused
   "for each act"; `invariants.protected` refuses the base for a push and a delete and lets the
   merge through its pull request, the one way a task lands (ruling "GitHub pull requests are the
   one way to land"; `invariants.py`, H 2 and H 4). The test holds the code's rule, with its
   limit: a base the protected list also names takes no merge. Undo: none without a new ruling.
6. **Two repairs of Lem's behavior in a part of tests.** The shape says this part changes no
   behavior; its approved criteria need two changes: criterion 2 names the sync's and the split's
   push, and C058's rule ("refuses ... a local commit") breaks on the base. Each goes in a
   `fix(git)` commit of its own. Undo: revert that commit, and the case of it goes red.

## Not verified

- A protected list that names a branch with a pattern: `invariants.protected` matches names
  exactly, and no row asks for more.
- GitHub's own answer to a lease: the cases run against a bare origin on disk.
