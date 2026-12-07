# The line of an open task's new round names what started it

careful: yes, because the line is a state line of the task's record, which the board and the journal show, and the topic "A task's record is lost or wrong: its state, its decisions and its approved criteria" is in reach: a wrong cause there leaves the record wrong.

## Acceptance criteria

Size: full, because a careful topic is in reach: the line is a state line of the task's record.

1. When a builder's commit closes a gap that the merge agent named, the new round's line says "the builder closed the gap the merge agent named with a new commit: the checks run again", even if the base also moved; only a conflict on GitHub or the owner's "be careful" comes first, and a commit after the gap's builder ended with no commit takes the line of criterion 2.
   1. The pull request of task export-notes is open at tip A.
   2. The merge agent reads A, calls the owner and names a gap a builder can close.
   3. The builder closes the gap with commit B.
   4. The new round's state line says "the builder closed the gap the merge agent named with a new commit: the checks run again".
2. A new round after any other new commit on the branch (a repair by the session, a teammate's push) says "the branch has a new commit since the checks last ran: the checks run again".
3. A new round on the same tip says "the tests of the criteria changed since the checks ran: the checks run again" when a criterion's test changed, and "the check definitions changed since the checks ran: the checks run again" when the commands, the serial commands, the setup, their source or the plan's path changed.
4. When only the base moved, the tip is the same and GitHub calls no conflict, for example when the merge agent asks for the checks again on the new base, the line still says "the base moved: the checks run again".
5. The owner's "be careful" and a merge conflict on GitHub keep their own lines: after his "be careful" on an open task, the line says "the owner called the request careful: the full review runs", and after a conflict it keeps the conflict line it has today.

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

1. `begin.line_of` names the cause of an open task's new round from the record and the world the start already has. The start passes its `World` to `begin.begun` (`src/lem/app/landing/start.py`, `partial(begin.begun, started=started, world=world)`), and `line_of` takes it. In the `open` phase, after the conflict and the owner's careful word, which keep their lines: when `world.tip` is not `landing.proposed.tip`, the line is the gap's when `landing.gap_round` is set, its `tip` is the proposed tip and the span of the gap's builder is open (`spans.open_at(record.task.spans, "builder", merge_gap.BUILDER)`, as `merge_gap.closing` reads it: the session runs `lem land start` before it ends that span), else the new commit's; when the tip is the proposed tip and `checks.holds(record, world)` gives a `Due`, the line is criterion 3's, in the order of the approved chart: first the criteria's line when `landing.checked.criteria_digest` is not `record.task.criteria.digest`, then the check definitions' line when `landing.checked.inputs` is not `checks.inputs(world.rules, plan path)`, each with its own words in `begin.py`, and for any other `Due` its `why` followed by ": the checks run again". `line_of` reads the two facts itself and never takes the first `why` of `checks.holds`, which tests the definitions before the criteria: when both changed, the due step's why names the definitions and the line names the criteria, and both are true of that round; else it stays "the base moved: the checks run again". A landing in `preparing` keeps "the checks start". Unit tests in `tests/unit/landing/test_start.py`, each a call of `begin.begun` on a record and a world: the gap's round with the builder's span open, also with a moved base (criterion 1, the test the backlog item asks for), a new commit with no gap round, with a gap round on an older tip, and after the gap's builder ended with no commit (criterion 2), a changed criteria digest, a changed setup, and both together, which takes the criteria's line, on the same tip (criterion 3), the read that asks another round on a moved base, and a conflict on the same tip, which keeps the conflict line (criterion 4), and the careful word and the conflict (criterion 5). Every other caller of `begin.begun` passes a world too: `tests/unit/landing/test_behind.py`, `tests/unit/landing/test_moved_base.py`, and the two that already hold the world their `start.decide` read, `tests/model/test_start.py` (`world`) and `tests/histories/story.py` (`Story.start`, `self.world`); a search for `begin.begun` in `src` and `tests` lists these and `src/lem/app/landing/start.py`. The task removes the backlog item `docs/backlog/a-new-round-of-an-open-task-says-the-base-moved-when-a-gap-or-a-repair-started-it.md`. Serves criteria 1 to 5. Files: `src/lem/model/landing/begin.py`, `src/lem/app/landing/start.py`, `tests/unit/landing/test_start.py`, `tests/unit/landing/test_behind.py`, `tests/unit/landing/test_moved_base.py`, `tests/model/test_start.py`, `tests/histories/story.py`, the backlog item.

## Decisions

- The line reads the record and the world that `lem land start` gathers already, and adds no key to a record: no reader parses the line (searched `src`, `skills`, `docs` and `tests` for "the checks run again" and "the checks start"), so the form of the record does not change and the rule of two releases does not apply.
- A new commit outranks a moved base in the line: when both hold, the commit needs new checks whatever the base did, and the round's rebase takes the base in. This follows `phases.opened`, which names a tip that moved before a read that asks another round.
- A start over is no new round of an open task: `ending.started_over` moves the landing to `preparing` and writes its own line, "the landing starts over: WHY", so the round after it keeps "the checks start".
- The gap line needs the span of the gap's builder open, not only the gap round on the proposed tip: the round stays on the record for the life of the task (`merge_gap.py`), so a commit after its builder ended with no commit is no fix of the gap. The open span is the proof because of where the tip comes from: `world.tip` is the HEAD of the task's worktree (`app/landing/world.py:in_worktree`), not origin's branch, so a teammate's push to origin does not move it, and while the span is open the worktree is the gap builder's: the session waits for it (`merge_gap.session_step`, the `wait` step) and starts no other builder there. A session that finds the span open and no builder at work (`stages/land-again.md`, step 7) and a moved tip finds the commit that builder made before it stopped, and that is a fix of the gap too. The one other way is a person who commits into the task's worktree by hand while the builder works; the record cannot tell that commit apart, and the line then names the gap.
- The gap line does not quote the gap's sentence: the merge agent's review holds it, and a state line stays one short line on the board.

## What it will not verify

- The journals of tasks that ended keep their old lines: no test reads them, and the change writes no old record.
- No journey runs a real gap round: the line is a rule of facts, held by unit cases of `begin.begun`.
