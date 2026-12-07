# The line of an open task's new round names what started it

careful: yes, because the line is a state line of the task's record, which the board and the journal show, and the topic "A task's record is lost or wrong: its state, its decisions and its approved criteria" is in reach: a wrong cause there leaves the record wrong.

## Acceptance criteria

Size: full, because a careful topic is in reach: the line is a state line of the task's record.

1. When a builder's commit closes a gap that the merge agent named, the new round's line says "the builder closed the gap the merge agent named with a new commit: the checks run again", even if the base also moved; only a conflict on GitHub or the owner's "be careful" comes first, and a commit after the gap's builder ended with no commit takes the line of criterion 2.
   1. The pull request of task export-notes is open at tip A.
   2. The merge agent reads A, calls the owner and names a gap a builder can close.
   3. The builder closes the gap with commit B.
   4. The new round's state line says "the builder closed the gap the merge agent named with a new commit: the checks run again".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_start.py::test_the_close_of_a_gap_names_the_gap_also_on_a_moved_base` in `tests/unit/landing/test_start.py`
2. A new round after any other new commit on the branch (a repair by the session, a teammate's push) says "the branch has a new commit since the checks last ran: the checks run again".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_start.py::test_any_other_new_commit_names_the_commit` in `tests/unit/landing/test_start.py`
   - test: `.venv/bin/python -I -B tests --level journeys tests/journeys/landing/test_base.py::test_a_conflict_wake_github_no_longer_backs_starts_the_round_the_new_commit_names` in `tests/journeys/landing/test_base.py`
3. A new round on the same tip says "the tests of the criteria changed since the checks ran: the checks run again" when a criterion's test changed, and "the check definitions changed since the checks ran: the checks run again" when the commands, the serial commands, the setup, their source or the plan's path changed.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_start.py::test_a_changed_test_of_the_criteria_or_definition_of_the_checks_names_it` in `tests/unit/landing/test_start.py`
4. When only the base moved, the tip is the same and GitHub calls no conflict, for example when the merge agent asks for the checks again on the new base, the line still says "the base moved: the checks run again".
   - test: `.venv/bin/python -I -B tests --level journeys tests/journeys/landing/test_base.py::test_a_conflict_wake_on_a_base_that_moved_alone_says_the_base_moved` in `tests/journeys/landing/test_base.py`
5. The owner's "be careful" and a merge conflict on GitHub keep their own lines: after his "be careful" on an open task, the line says "the owner called the request careful: the full review runs", and after a conflict it keeps the conflict line it has today.
   - no test: the change keeps this behavior (the base gives the careful line and the conflict line already), so no test can fail on the base for it; the suite holds it, and `tests/unit/landing/test_start.py::test_the_owners_careful_word_and_a_conflict_come_before_a_gap` keeps it as a regression case.

## How it works

The line follows the order in which Lem finds that an open task needs a new round.

```mermaid
flowchart TD
  A["An open task starts a new round"] --> B{"GitHub calls a conflict?"}
  B -->|"yes"| C["the conflict line of today"]
  B -->|"no"| D{"The owner said be careful after the pull request?"}
  D -->|"yes"| E["the owner called the request careful"]
  D -->|"no"| F{"The branch has a new commit since the checks last ran?"}
  F -->|"yes"| G{"The gap's builder still works on the tip the merge agent read?"}
  G -->|"yes"| H["the builder closed the gap the merge agent named"]
  G -->|"no"| I["the branch has a new commit since the checks last ran"]
  F -->|"no"| J{"A test of the criteria changed?"}
  J -->|"yes"| K["the tests of the criteria changed"]
  J -->|"no"| M{"The check definitions changed?"}
  M -->|"yes"| N["the check definitions changed"]
  M -->|"no"| L["the base moved"]
```

## Tasks

1. `begin.line_of` names the cause of an open task's new round from the record and the world the start already has. The start passes its `World` to `begin.begun` (`src/lem/app/landing/start.py`, `partial(begin.begun, started=started, world=world)`), and `line_of` takes it. In the `open` phase, after the conflict and the owner's careful word, which keep their lines: when `landing.proposed` is None, the line is "no proposal is on record: the checks run again" (decision 10); when `world.tip` is not `landing.proposed.tip`, the line is the gap's when `landing.gap_round` is set, its `tip` is the proposed tip and the span of the gap's builder is open (`spans.open_at(record.task.spans, "builder", merge_gap.BUILDER)`, as `merge_gap.closing` reads it: the session runs `lem land start` before it ends that span), else the new commit's; when the tip is the proposed tip and `checks.holds(record, world)` gives a `Due`, the line is criterion 3's, in the order of the approved chart: first the criteria's line when `landing.checked.criteria_digest` is not `record.task.criteria.digest`, then the check definitions' line when `landing.checked.inputs` is not `checks.inputs(world.rules, plan path)`, each with its own words in `begin.py`, and for any other `Due` its `why` followed by ": the checks run again". `line_of` reads the two facts itself and never takes the first `why` of `checks.holds`, which tests the definitions before the criteria: when both changed, the due step's why names the definitions and the line names the criteria, and both are true of that round; else it stays "the base moved: the checks run again". A landing in `preparing` keeps "the checks start". Unit tests in `tests/unit/landing/test_start.py`, each a call of `begin.begun` on a record and a world: the gap's round with the builder's span open, also with a moved base (criterion 1, the test the backlog item asks for), a new commit with no gap round, with a gap round on an older tip, and after the gap's builder ended with no commit (criterion 2), a changed criteria digest, a changed setup, and both together, which takes the criteria's line, on the same tip (criterion 3), the read that asks another round on a moved base, and a conflict on the same tip, which keeps the conflict line (criterion 4), and the careful word and the conflict (criterion 5), and an open landing with no proposal (decision 10). Every other caller of `begin.begun` passes a world too: `tests/unit/landing/test_behind.py`, `tests/unit/landing/test_moved_base.py`, and the two that already hold the world their `start.decide` read, `tests/model/test_start.py` (`world`) and `tests/histories/story.py` (`Story.start`, `self.world`); a search for `begin.begun` in `src` and `tests` lists these and `src/lem/app/landing/start.py`. The conflict line follows GitHub's state, as the chart's first node and criteria 1 and 5 say (decision 9): `start.woken`, the start of `lem land start SLUG --conflicting`, passes `conflicting=True` to `act` only when `called(context)` held, and otherwise `conflicting=False` for an open task (a task that is not open keeps the flag, and `start.decide` refuses it with `start_said.not_open`), so that a session that answers the server's conflict wake after GitHub stopped calling a conflict starts the round the due step names, whose flag and line follow it (a refusal of the merge agent's merge for a conflict still makes the round a conflict round through `start.decide`, `conflict_kept.asks_round`); the module docstring of `start.py` and `woken`'s docstring say so. A journey case in `tests/journeys/landing/test_base.py`, beside the conflicting round there: the fake forge calls the pull request mergeable, a new commit is on the tip, and `lem land start SLUG --conflicting` records `started.conflicting` false and a state line that is not the conflict line. The task removes the backlog item `docs/backlog/a-new-round-of-an-open-task-says-the-base-moved-when-a-gap-or-a-repair-started-it.md`. Serves criteria 1 to 5. Files: `src/lem/model/landing/begin.py`, `src/lem/app/landing/start.py`, `tests/unit/landing/test_start.py`, `tests/journeys/landing/test_base.py`, `tests/unit/landing/test_behind.py`, `tests/unit/landing/test_moved_base.py`, `tests/model/test_start.py`, `tests/histories/story.py`, the backlog item.

## Decisions

- The line reads the record and the world that `lem land start` gathers already, and adds no key to a record: no reader parses the line (searched `src`, `skills`, `docs` and `tests` for "the checks run again" and "the checks start"), so the form of the record does not change and the rule of two releases does not apply.
- A new commit outranks a moved base in the line: when both hold, the commit needs new checks whatever the base did, and the round's rebase takes the base in. This follows `phases.opened`, which names a tip that moved before a read that asks another round.
- A start over is no new round of an open task: `ending.started_over` moves the landing to `preparing` and writes its own line, "the landing starts over: WHY", so the round after it keeps "the checks start".
- The gap line needs the span of the gap's builder open, not only the gap round on the proposed tip: the round stays on the record for the life of the task (`merge_gap.py`), so a commit after its builder ended with no commit is no fix of the gap. The open span is the proof because of where the tip comes from: `world.tip` is the HEAD of the task's worktree (`app/landing/world.py:in_worktree`), not origin's branch, so a teammate's push to origin does not move it, and while the span is open the worktree is the gap builder's: the session waits for it (`merge_gap.session_step`, the `wait` step) and starts no other builder there. A session that finds the span open and no builder at work (`stages/land-again.md`, step 7) and a moved tip finds the commit that builder made before it stopped, and that is a fix of the gap too. The one other way is a person who commits into the task's worktree by hand while the builder works; the record cannot tell that commit apart, and the line then names the gap.
- A round is a conflict round only while GitHub calls the pull request conflicting at its start, or while GitHub's refusal of a merge for a conflict is kept (decision 9, the gate's pick of the plan talk's question 2). A wake for a conflict that GitHub no longer shows starts the round the due step names; such a round still puts a tip whose merge onto origin's base conflicts onto it (`model/landing/base.py`, `holds`, `world.base_conflict`), and the board's server sends no more conflict wakes once the task is `landing`.
- An open landing with no proposal on record gets "no proposal is on record: the checks run again" (decision 10, the point the plan talk raised and did not argue): with no proposed tip, neither a new commit nor a moved base is known.
- The gap line does not quote the gap's sentence: the merge agent's review holds it, and a state line stays one short line on the board.

## What it will not verify

- The journals of tasks that ended keep their old lines: no test reads them, and the change writes no old record.
- No journey runs a real gap round: the line is a rule of facts, held by unit cases of `begin.begun`. The journey cases are the conflict wakes that GitHub no longer backs, one after a new commit and one after a base that moved alone, and a conflict wake on a task that is not open, which is refused, since only the fake forge and git show them.

## Plan talk

Who argued the plan:

- The reviewer: Codex, GPT 6.2 Sol at high, as its pane's status line showed it; the seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`. Another family than the defender.
- The defender: Claude Code, Opus 5.5 at high, as its pane's status line showed it.

The talk had 7 turns (bound 18), 4 questions on the reviewer's list, and 1 question raised later.

The list, as the reviewer numbered it:

1. **What proves that the gap builder made the commit?** The plan took the open span of the gap's builder and a moved tip as that proof; the reviewer named a teammate's commit B in that window, which criterion 2 gives the branch line. The defender repaired the Decisions line (f9aca4670): `world.tip` is the worktree's HEAD (`app/landing/world.py:in_worktree`), so a push to origin does not move it, and while the span is open the worktree is the gap builder's. The reviewer held: a fast-forward of a teammate's commit into the worktree (`tests/journeys/landing/test_propose.py:new_round`) and a stop before the fix. The defender refuted: that fast-forward is the base step's teammate path (`app/landing/base_facts.py:teammates`), and the gap builder's job (`prompts/landing.md`, "The close of a gap") takes nothing from origin. It held a second time: **a design choice**, open, taken up the ladder after the talk (`stages/plan.md`, step 5). Positions: the plan, the open span is enough proof, with the limit written in Decisions; the reviewer, a commit made outside the gap builder's brief gets the gap line against criterion 2. The ladder: decision 8, by the gate (`cheap`): the plan's decision stays.
2. **Which line does a stale conflict wake get?** `app/landing/start.py:woken` passes `conflicting=True` also when `called` is false and the gap's commit made `start` due, so the line says the forge calls a conflict that GitHub no longer shows. The defender refuted twice: criterion 5 keeps the conflict line for a conflict round, `Started.conflicting` drives the round (`model/landing/moved_base.py:strict`), and this task changes the line, not which round `woken` starts. It held a second time: **a design choice**, open, taken up the ladder after the talk. Positions: the plan, the round's own flag controls the line; the reviewer, once GitHub cleared the conflict, the gap's commit should control it under criterion 1. The ladder: decision 9, by the gate (`checkable`: the approved chart and criteria 1 and 5 name GitHub's state): the reversed decision, written into Task 1 and Decisions; `woken` starts a conflict round only while `called` holds, so the round's flag and its line both follow GitHub.
3. **How do the remaining callers get the required `World`?** `tests/model/test_start.py` and `tests/histories/story.py` call `begin.begun` too. Repaired (382305534): Task 1 names both. Settled, closed by the reviewer; settled by the two, not checked by the review.
4. **Which line comes first when a criterion's test and the check definitions both change on one tip?** `checks.holds` names the definitions first, the approved chart the criteria first. Repaired (871f3d14b): `line_of` reads the two facts itself in the chart's order, with a unit case for both. The reviewer held on the repair's text (no `checked` on record); the defender refuted: `Landing.checked` is `Checked | None` (`records/landing/record.py`), so pyrefly refuses an unguarded access, and the plan's last branch gives "no run of the checks covers this tip on its base: the checks run again". Settled; settled by the two, not checked by the review.

Raised, not argued:

- Task 1 reads `landing.proposed.tip` directly, and an open landing may have no proposal (`tests/model/landings.py:landings`), which `model/landing/phases.py:opened` handles as a start. Place: Task 1, `begin.line_of`.

Mechanisms that a repair added: none. Additions refused as unpriced: none.

What changed in the plan, by question and by task:

- Question 1, Decisions: the line on the gap's open span says why the span proves the commit (the worktree's HEAD, the session's wait) and names a commit by hand in the worktree as the record's limit; it no longer says a teammate's push gets the gap line.
- Question 3, Task 1: `tests/model/test_start.py` and `tests/histories/story.py` pass a world, in the text and in Files.
- Question 4, Task 1: the criteria's line comes before the definitions' line, each read from `landing.checked` by `line_of`, and a unit case changes both.
