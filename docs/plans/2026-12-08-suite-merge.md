# The merge's authority and evidence have their tests

careful: yes, because the topic "A pull request says green when it should not: ... the bar went
lower" reaches every task: a new test of the merge that cannot fail, or a kept test named for a row
it does not hold, lowers Lem's own bar while the landing says green; and the rows guard the topics
"The landing lets through a change that should not land" and "Lem changes a developer's repository
without his word".

## Acceptance criteria

Size: full, because it writes the tests of thirteen areas and the browser set of the merged list (`.claude/reviews/2026-12-08/minimal-suite/merged-list.md` of the main checkout), in fourteen parts.

1. Each kept row of area 2 (C027 to C046, with the input of C034, and X002) has one test that fails when its rule breaks, or a kept test that holds it, named in the part's report: with `branch.land = "owner"` in `.lem/settings.local.toml`, the merge agent's merge of task export-notes is refused and no call reaches GitHub, and that test goes red when the merge reads only the team's file.
   - no test: every test of this part checks behavior the base commit has already, so each passes on the base too (decision 1); the proof of each row is a mutation run of one node that goes red when the row's rule breaks, named in the five builders' reports and in the task's report, with the C028 control case `tests/unit/landing/test_merge_authority.py` in the suite

## How it works

Each row of area 2 ends in one of two places, and each test, new or kept, has one run that shows it
fail when its rule breaks.

```mermaid
flowchart TD
  R["A row of area 2"] --> K{"Does a kept test fail when this rule breaks?"}
  K -->|"yes, for the whole row"| N["The report names the kept test"]
  K -->|"no, or only for a part"| W["A builder writes a test for the row or its missing part"]
  N --> M["One mutation run: break the rule, the test goes red, put the rule back"]
  W --> M
  M --> L["The report has one line for the row: the test and its red run"]
```

A mutation run is a temporary edit of the source line that holds the rule (a condition made
false, a call removed, a file read left out), one run of the one case that holds the row, by its
node id (`FILE::TEST`, and a table test's row by its id, `FILE::TEST[ROW]`), and `git -C WORKTREE
checkout -- FILE` after it. No mutation is committed. The report gives, for each run, the source
line it broke, the node id, pytest's `FAILED` line for that node and the assertion line it names
(the `E` line). A run of a whole file is no proof: the same edit can turn another case red. One
such case: with `--match-head-commit` dropped from the adapter, the stand-in passes an empty head
to `LocalForge.merge`, which refuses it, so the stale-head case stays green and the case of a fresh
head goes red; that row's proof is the case that checks the flag and its head.

The story of the criterion's example, as the C028 test runs it:

1. Task export-notes is open and green (`export_notes(read, reasons=())`: the default
   `export_notes()` is not green, with the reason `COVER`), with a passed run and a read of the
   merge agent that says merge on the proposed tip and base.
2. `.lem/settings.toml` says `land = "agent"` and `history = "squash"`; `.lem/settings.local.toml`
   says `land = "owner"`.
3. The merge agent's merge of export-notes runs with the subject a squash needs (`lem land merge
   export-notes --by merger --message SUBJECT`, through the app with the fake forge): with no
   `--message`, `merge_asked.message_refusal` refuses it with `message` before any authority is
   read.
4. It is refused with the code `merger-rule` and the words of `merge.LAND_OWN`, and the fake forge
   counts no merge call.
5. The same test with the read of his own files cut off (`lem.settings.places.OWN` set to `()`)
   makes the merge call, one on the fake forge: this control case is in the suite, so the test
   cannot pass by a setup that never reaches the forge, or that another refusal stops first.
6. The team's file end to end: `.lem/settings.toml` says `land = "owner"` and there is no local
   file. The same merge is refused with `merger-rule` and the words of `merge.LAND_OWNER`, and no
   call goes. A table row with `Rules.land` set to `owner` does not hold this: it stays green when
   `settings.landing.landing_of` drops the team's value.

The mutation runs of C028: `landing_of` takes `team.branch.land` alone (step 4 goes red), and
`landing_of` takes "agent" in place of `team.branch.land` (step 6 goes red).

## Tasks

The level of each row is the cheapest one that shows its failure (AGENTS.md, "Checks"). Rows with
the same key in the list's "One test" column go into one table test, one row of it for each
input. The rows that kept tests hold (from the two read-only maps of 2026-12-08, each to be proven
by its mutation run):

| Row | Kept test that holds it | What is still missing |
| --- | --- | --- |
| C030 | `tests/model/test_merge.py::test_a_merge_goes_only_through_the_open_request_at_the_proposed_tip_lem_pushed`, `tests/histories/test_merge_calls.py::test_a_stale_tap_of_the_owner_merges_nothing` | his word on red checks or checks of another tip, by name |
| C031 | `tests/model/test_merge.py::test_a_merge_goes_only_through_the_open_request_at_the_proposed_tip_lem_pushed` (the URL, the head and the base) | another number at the same URL: the draws `pulls` and `facing_worlds` of `tests/model/landings.py` never change the number, so the kept test cannot see it |
| C032 | the same model test (`world.rules.base not in world.rules.protected`) | his word, by name |
| C033 | `tests/model/test_merge.py::test_a_merge_goes_only_onto_a_base_the_checks_or_a_safe_read_covered`, `tests/histories/test_moved.py::test_a_base_that_moved_again_after_the_safe_read_is_read_again` | nothing, if the mutation runs go red |
| C035 | `tests/unit/landing/test_carry.py::test_the_owners_merge_stands_while_the_change_and_its_reasons_stay` (a clean carry), `::test_an_approved_change_of_the_criteria_ends_his_approval_and_carries_no_read` (a changed criterion, through `proposal_carry.judged`), `tests/model/test_approval.py::test_other_criteria_hold_it_with_the_same_reasons` | a subset of the approved reasons keeps it, a new must-fix key ends it, and GitHub's refusal of the tip ends it, each only where its mutation run leaves the kept tests green |
| C037 | `tests/journeys/test_skeleton.py::test_a_lost_reply_before_the_call_keeps_the_intent_and_calls_no_more` (the app path, at night only); `tests/histories/test_cutoffs.py` and `test_merge_calls.py` write the intent in the story itself and hold no order | the order in `merge_called.called` and the refusal of the second attempt in `merge.locked`, on each change |
| C039 | `tests/histories/test_merge_calls.py::test_a_merge_github_refused_is_kept_for_its_tip_and_only_the_owner_s_word_merges` | the server's standing ask |
| C042 | `tests/histories/test_merge_calls.py::test_a_merge_the_forge_took_and_holds_in_its_queue_is_followed_to_its_merge` (the receipt, and `queued` on `lem land merged`) | the second merge refused as not due, the server names no merger while a receipt waits, and the forge's report ends the receipt and makes the cleanup due |

1. **The authority table and his own word on who merges** (C027, C028, X002, C029). A table test
   `merge-authority` over `lem.model.landing.merge.authority` and `merge.decide`: each reason of
   the table (a feature, his review word, not green, criteria moved, no careful call, `land =
   "owner"` in the team's file and in his own, an earlier call to him, a read that calls him, a gap)
   gives its own words and refuses the agent's merge with `merger-rule`, and with none the agent may
   merge. X002 as a row: a feature's merge is refused with `pulls-into-feature` while a pull
   request goes into its branch, also on his word. C028 as the criterion's story above, through the
   app with a real `.lem/settings.local.toml` in a temporary checkout and the fake forge, task
   export-notes (`tests/unit/landing/export_notes.py`, made green), with `--message`, its control
   case, and the case of the team's file (steps 1 to 6). C029: a home line
   `land = "owner"` written after the world was gathered under the lock still refuses the agent's
   merge, and no forge call goes. The test writes the line from inside the fake git's `tree` read
   that `merge_world.checks_tree` makes (the record has a checks' base, so that read runs): it
   comes after `merge.act` gathered the world again under the lock (`context.again`) and before
   `merge_now.decided` reads who merges (`world.land_now`). Its mutation run: `merge_now.decided`
   passes `context.world` in place of `land_now(...)`, and the case goes red; a line written
   before the lock's gather would stay green under that mutation, so it does not hold this row. Files: a new `tests/unit/landing/test_merge_authority.py`; helpers
   in `tests/unit/landing/merges.py`, `worlds.py`, `export_notes.py`, `tests/fakes/`.
2. **The evidence of a merge and his approval** (C030 to C035, the input of C034). A table test
   `merge-evidence` over `merge.decide` for the parts the kept tests leave out: his word on red
   checks, on checks of another tip, and into a base that is now protected (C030, C032); a pull
   request of another number at the same URL gets no merge (C031), with the mutation run that drops
   the number from `destination.same_pull`; rows for another URL, head or base only where their own
   mutation run (one part of the identity dropped at a time) leaves the kept property test green. A table test `approval`: an approved task on a moved base is
   refused with `base` until checks ran on the rebased task, a red recheck leaves the merge line,
   and his own merge on a moved base asks no read of the merge agent (the ruling of 2026-12-03),
   on an open task that waits for his first word: one of his reasons holds, no approval of his is
   on record, and origin's base moved to a tree no read covers (`tests/unit/landing/moved_owner.py:
   stays_his`). There `phases.due` gives his merge, not `merge-review`, since `merge.kept` keeps the
   old read. With his approval on record the case would prove nothing: `phases.pending` gives
   `start` (the recheck) before `phases.opened` reaches `merge.kept`. Its mutation run: `merge.kept`
   returns None, and the case goes red; for C035, only the parts the kept tests of the table leave
   (a subset of the approved reasons keeps his approval, a new must-fix key and GitHub's refusal of
   the tip end it); the clean carry and the changed criterion are held by the kept tests, each
   proven by its mutation run.
   Files: a new `tests/unit/landing/test_merge_evidence.py` and
   `tests/unit/landing/test_merge_approval.py`.
3. **The merge line and the server's merge duty** (C036, C044). The line: a recheck holds the front
   while it runs, then the order of the approvals; a red or stopped run gives the front up; each other
   merge is refused with `front` (`lem.model.landing.merge_front`). The duty:
   `lem.board.duties.merge.merger_of` names none for a hold, an intent, a queue receipt, a running
   step and a conflict, and none for an open task with one of his reasons and no approval of his
   that stands: that merge is his own act (`model/owner/merging.py: proposed_wait` gives it to
   him, so `merge_look.server_merges` is false). It names the owner only when his approval stands
   (the server's standing merge), and else the agent. Files: a new `tests/unit/landing/test_merge_line.py` and
   `tests/unit/board/duties/test_merge_duty.py`; helpers in `tests/unit/board/duties/world.py`.
4. **One merge call, and the forge's answers** (C037 to C043). C037: the test calls
   `lem.app.landing.merge.act` (the lock, the world read again, `merge.locked`) twice, over a
   real workspace that both calls read and write (`tests/unit/task/spaces.py: workspace`, with
   the task's record in its state) and `lem.app.wiring.bound` set to `fake_ports(ModelGit,
   LocalForge)`, as `tests/unit/board/acts/conftest.py: board_of` does; the context of
   `tests/unit/landing/test_base_rebuild.py` has no workspace, and `merge_lock.held` and
   `frame.Context.again` read `workspace.state` (decision 4 of the task, question 9): the forge's `at_call` reads the record and finds the intent there, a lost
   answer (`Unanswered`) keeps the intent, and the second `act` is refused with `intent` and makes
   no forge call. A second call of `merge_called.called` itself proves nothing, since the check
   that stops it is in `merge.locked`. The kept journey
   `tests/journeys/test_skeleton.py::test_a_lost_reply_before_the_call_keeps_the_intent_and_calls_no_more`
   holds the same path at night; with C038 in one test `merge-intent`: his explicit retry
   (`merge_word.explicit`) covers only the unanswered intent's stamp and commit, and `--checked`
   with no intent on record is refused. C039: the server's standing ask does not try a tip that
   GitHub refused. C040: `forge_gh_pulls.outcome` and `denied` map each answer, one table row each: a
   pull request the forge shows merged, with its merge commit, merged head and base parent, is
   `MergeDone` with those three (also when `gh` exits non-zero); one with no merge commit yet is
   `MergeTaken`; GitHub's words map to behind, head changed, conflict and branch rule; and an answer
   with no line of GitHub's own raises `Unanswered`, never a refusal. Without the merged row, an
   `outcome` that returns `MergeTaken` for a merge passes every other row. One test `reconcile`: a merge reported into another base keeps the task open
   with `target` and makes no cleanup due (C041); a queue receipt keeps the task open (C042):
   while it stands, the due step is `merged`, so a second `lem land merge` is refused as not due
   (`merge_step.allowed`, code `not-due`), the server names no merger (`merger_of`: `accepted` is
   on record), and `lem land merged` is refused with `queued` (`reconcile_queue.queued`); after the
   forge reports the merge, `lem land merged` records it, `landing.accepted` is gone and the due
   step is `clean`. The kept queue story does not hold this last part: it sees `merged` due before
   and after the forge's report. C043: the merge lock
   (`merge_lock.held`, `merge_mutex.holder_of`) admits one holder, a waiter waits and records whom
   it waits behind, and a holder whose process died reads as none. Files: new
   `tests/unit/landing/test_merge_calls.py`, `tests/unit/landing/test_merge_reconcile.py`,
   `tests/unit/landing/test_merge_lock.py` and `tests/unit/adapters/test_forge_merge_answers.py`
   (or the unit folder's place for an adapter, as the builder finds it).
5. **The head pin at the forge, and the merge line end to end** (C045, C046). C045: a contract test
   class that runs `ForgeContract` of `tests/contract/suites/forge.py` against the stand-in `gh`
   (`tests/contract/gh_standin.py`), so that `test_a_merge_with_a_head_that_moved_is_refused_and_merges_nothing`
   runs again, with one case that the merge passes `--match-head-commit` with the proposed head.
   C046: one journey, two approved tasks on a moved base, each rechecked on the rebased task, merge
   in the order of the approvals, and the owner's own word on the second, `lem land merge SECOND
   --by owner --tip TIP`, is refused with `front` while the first's run holds it, with nothing
   merged (`merge_word.behind`). The server's standing call on the same input is no proof of the
   line: it sees `wait` and is refused as not due (`merge_step.allowed`). Files: a new `tests/contract/test_forge_gh.py` and `tests/journeys/landing/test_merge_line.py`.

Each builder: one mutation run for each row it holds, new test or kept, with the source line it
broke, the node id it ran, and pytest's `FAILED` and `E` lines for that node, in its report; then
its tests green. It runs the
unit, model, histories, contract or journeys level of its own files only.

## Plan talk

Who argued the plan: the reviewer, Codex, model GPT 6.2 Sol, effort high (its pane's status line;
the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`, no stand-in; another family than the
defender's); the defender, Claude Code, model Opus 5.5, effort high (its pane's status line). Five
turns: the opening, the reviewer's list of 11, eleven repairs, the reviewer's answers, and the
close. Within the bound of 4 × 11 + 2 = 46 turns.

The list, numbered as the reviewer gave it (`talk-turns.md` in the task folder holds it word for
word):

1. **C028: the story cannot reach the forge.** With `history = "squash"` and no subject,
   `merge_asked.message_refusal` refuses first, and the default `export_notes()` is not green; no
   case read the team's file end to end. Settled: the story makes export-notes green, passes
   `--message`, and adds the team's-file case, with a mutation run for each path of
   `settings.landing.landing_of` (11062de78). Settled by the two, not checked by the review.
2. **C029: which read the late home line comes after.** Settled: the line is written from inside
   the fake git's `tree` read of `merge_world.checks_tree`, after `context.again` and before
   `world.land_now`; the mutation drops `land_now` from `merge_now.decided` (f00a61809). Settled by
   the two, not checked by the review.
3. **C031: no test sees another number at the same URL.** The model draws never change the number.
   Settled: a row for it, with a mutation of `destination.same_pull` (c8b199f87). Settled by the
   two, not checked by the review.
4. **C044: the duty with a reason of his and no standing approval.** `merger_of` names none there.
   Settled: task 3 says so, and the owner only for a standing approval (c0ff718fd). Settled by the
   two, not checked by the review.
5. **C042: which command gives `queued`, and what ends the receipt.** Settled: a second merge is
   `not-due`, `lem land merged` gives `queued`, and the forge's report makes `clean` due
   (546f996cf). Settled by the two, not checked by the review.
6. **The mutation evidence: a whole-file run can go red in another case.** Settled: each run takes
   one node id, and the report gives pytest's `FAILED` and `E` lines for it (53ec435a3). Settled
   by the two, not checked by the review.
7. **C034: the owner's input reached `start` before `merge.kept`.** Settled: the case starts before
   his approval (`moved_owner.stays_his`), and the mutation makes `merge.kept` return None
   (40d4a122d). Settled by the two, not checked by the review.
8. **C046: who asks the second merge.** Settled: the owner's own word, refused with `front` by
   `merge_word.behind` (7cc0fee56). Settled by the two, not checked by the review.
9. **C037: which entry point takes the second attempt.** The repair (2f4843e6a) moved the test to
   `merge.act`, called twice, and named the context of `tests/unit/landing/test_base_rebuild.py`.
   The reviewer held: that context has `workspace=None`, and `merge.act` takes its lock under
   `workspace.state`, which `frame.Context.again` reads too. The defender had no refutation. Open:
   the plan's text as it stands, against a context over a real workspace
   (`tests/unit/task/spaces.py: workspace`, with `wiring.bound` set to `fake_ports`, as
   `tests/unit/board/acts/conftest.py: board_of` does). `stages/plan.md`, step 5, took it: the
   gate judged it checkable (the code shows the first context stops at `workspace.state`), and
   decision 4 of the task, `--by gate`, took the real workspace, written into task 4.
10. **C040: no row for the merged result.** Settled: rows for `MergeDone` and `MergeTaken`
    (1910d2a71). Settled by the two, not checked by the review.
11. **C035: kept tests hold the clean carry and the changed criterion.** Settled: the table names
    them, and task 2 writes only the rest (5686fbc43). Settled by the two, not checked by the
    review.

No repair added a mechanism, and none changed a decision of "Decisions": each corrected the text of
a row or of the mutation run. No addition was refused. No question was raised after the list.

What changed, by task: "How it works" (questions 1 and 6); task 1 (1, 2); task 2 (3, 7, 11); task
3 (4); task 4 (5, 9, 10); task 5 (8); the table of kept tests (3, 5, 9, 11); the builders'
paragraph (6).

## How it holds the load

The approval's load is the whole feature's: about 159 new test functions, and the six fast levels
of a landing in about the time of main plus 1 to 2 minutes (the list's unmeasured estimates). This
part adds about 15 test functions (an unmeasured estimate: one table test for each key of the
"One test" column, one for each other row) at the unit level, each a call of a function or a run of
the app with fakes and no sleep, one contract class with the stand-in `gh`, and one journey. The
journey makes this landing run the journeys level once, since the diff reaches `tests/journeys/`;
after the merge it runs at night and before a release only.

## Decisions

- **The criterion's line is `- no test:` with the mutation runs as the proof.** Every test of this
  part checks behavior that the base commit has already, so each passes on the base too, and `lem
  criteria red` refuses it ("passes on the base commit too, so it does not test the change",
  `src/lem/model/landing/checks_red.py`), while `green_checks.shown` wants a red-on-base run for a
  criterion with a test line. The criterion names its own proof ("that test goes red when the merge
  reads only the team's file"): a red run when the rule breaks. Undo: test lines under the criterion,
  once Lem has a proof run for a change that adds tests only.
- **C045 runs against the stand-in `gh` on each change, not real GitHub at night.** No harness runs
  the contract level against GitHub (trial S3 of `docs/plans/2026-11-25-lem-built-again/trials/skeleton.md`
  was not run), and the stand-in reads `--match-head-commit` as GitHub does by its docs. Undo: a
  class over a scratch repository, when such a run exists.
- **C028's control case is in the suite.** The criterion asks that the test "goes red when the
  merge reads only the team's file"; a second case with that read cut off, which makes the call,
  keeps that true after the part lands.

## Not verified

- Real GitHub's answer to a stale head (C045): only the stand-in `gh`.
- Whether the hypothesis draws of the kept model tests reach each row on every run: the mutation
  runs show one run each.
