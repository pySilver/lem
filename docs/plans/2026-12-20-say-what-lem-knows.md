# Lem says only what it knows: a landing on record, a numbered pick, a docstring with no plan

careful: yes, because criterion 2 decides which pick `lem experts record` puts into the experts'
record that a lead's decision on the ladder rests on, which reaches "A task's record is lost or
wrong: its state, its decisions and its approved criteria": a numbered line read as the wrong
option would put a wrong pick into that record with no error.

The request: task `say-what-lem-knows`, a maintainer request under the owner's backlog delegation,
over three items: `docs/backlog/a-kept-finding-the-owner-deleted-comes-back-as-work-that-landed.md`,
`docs/backlog/lem-experts-record-refuses-a-pick-copied-with-the-number-the-brief-gives-it.md` and
`docs/backlog/src-lem-app-tasks-issues-facts-py-still-names-the-old-plan-s-build-step-core.md`.

## Acceptance criteria

Size: full, because the change touches three places of Lem, one of them the read of an expert's pick that a lead's decision rests on.

1. When a finding the owner kept comes back and no landed task's record names its backlog item, whoever deleted the item's file, the line in his Inbox says that the finding came back and that he kept it, with its name and title, and says nothing of a landing; when a landed task's record names that item, the line also names that task.
   1. The owner keeps the finding "The board shows 0 waits", and his Keep writes `docs/backlog/proposal-retro-2026-12-14-1.md`.
   2. The file is deleted, by him or by anyone, and no task that took it landed.
   3. The next review finds the same defect and names the kept finding as the one it came back after.
   4. The line in his Inbox says that the finding came back and that he kept it as `retro of 2026-12-14 #1`, "The board shows 0 waits", and says nothing of a landing.
   5. When the task `board-waits-count` landed and its record names that item, the line says that it came back after the work from "The board shows 0 waits" (the task `board-waits-count`) landed.
   6. While the file is still there and names the finding, the review refutes the finding as kept, and no line comes.
   - no test: the line is text for the owner that reaches no topic of `flow.topics` and no form of a record; the builder's run of `line_of` on a deleted item and a landed task, and of the review's refusal of a kept item still there, is in its report
2. An expert's pick counts when it is one of the offered options word for word, or that option's numbered line exactly as the question showed it, and the record keeps only the option's own words; a pick with the wrong number or with changed words is refused, and that expert's answer is not recorded.
   1. The brief lists `1. Keep: the old line`, `2. Drop it` and `3. Cover: one test`.
   2. An expert answers `pick: 3. Cover: one test`: the record holds the pick `Cover: one test`.
   3. An expert answers `pick: Cover: one test`: the record holds the same pick.
   4. An expert answers `pick: 2. Cover: one test`, or `pick: 3. Cover: one more test`: `lem experts record` refuses it with `expert-pick`, and the record holds no answer of that expert.
   5. When an option is itself the words `1. Keep: the old line`, a pick of those words is that option, taken word for word before any number is read.
   - no test: loud: the bug was a refusal, `lem experts record` refused the pick with `expert-pick`, and a fix gets a test only when its bug was silent (`docs/rulings/rulings.md`, "A test only for a break worth catching"); the builder's run of `record.parsed` on each case is in its report
3. The comment at the top of `src/lem/app/tasks/issues/facts.py` still says what the file does and why, but it no longer mentions `core`, which was the name of a build step in an old plan, and nothing else in that file changes.
   - no test: a docstring; the review reads the diff of the file
4. The branch deletes the three backlog files that described these three defects, each named: `docs/backlog/a-kept-finding-the-owner-deleted-comes-back-as-work-that-landed.md`, `docs/backlog/lem-experts-record-refuses-a-pick-copied-with-the-number-the-brief-gives-it.md` and `docs/backlog/src-lem-app-tasks-issues-facts-py-still-names-the-old-plan-s-build-step-core.md`, and no other file of `docs/backlog/`.
   - no test: the review reads the branch's removed files

## How it works

```mermaid
flowchart TD
  A["An expert's pick"] --> B{"An option word for word?"}
  B -->|"yes"| C["The record holds that option"]
  B -->|"no"| D{"The brief's numbered line of an option, exactly?"}
  D -->|"yes"| E["The record holds that option's own words"]
  D -->|"no"| F["Refused with expert-pick"]
```

## Tasks

1. The line of a finding that came back names a landing only when `landed_of` gives a slug for
   the kept item (criterion 1). Files: `src/lem/addons/proposals/review_again.py` (`line_of`,
   `work_of` and the module docstring), and each docstring that says what the line says, where
   it says the line names a landing always: `told_text.py`, `review_due.py`,
   `src/lem/addons/scan/home_due.py`. A docstring keeps its length or gets shorter. The builder
   runs `line_of` on a deleted item and on a landed task, and shows that `judging.came_back`
   refuses an `again` whose kept item is still there and names the finding
   (`src/lem/addons/proposals/judging.py:76-104`, case 6), and puts the three results in its
   report. No test (criterion 1's line), so no mark of the tests.
2. `record.parsed` in `src/lem/addons/experts/record.py` takes a literal option first, then the
   brief's numbered line `N. OPTION` as `brief.options` prints it, and records the option's own
   words; any other pick keeps the refusal `expert-pick` (criterion 2). The numbered read is
   skipped when the pick equals any option with its surrounding whitespace trimmed: `PICK` trims
   a pick's trailing whitespace and `ask.inputs` keeps an option's, so with the options
   `("Keep", "1. Keep ")` the pick `1. Keep` is the second option copied word for word, never the
   numbered line of `Keep`, and it stays refused as today. The numbered form is read from what
   `brief.options` prints, one place, so the two cannot part. No test (criterion 2's line: the
   bug was loud), so no mark of the tests: the builder runs `record.parsed` on cases 2 to 5 of
   criterion 2 and on those options with that pick, and puts each result in its report. This
   reverses decision 9 (a table test for criterion 2); the lead logs the change.
3. The docstring of `src/lem/app/tasks/issues/facts.py` drops `core` (criterion 3: "they go into
   the port when it takes them."), and the three backlog items leave `docs/backlog/` (criterion
   4), after tasks 1 and 2. No test, so no mark of the tests.

## Decisions

- The no-landing line names no "no task landed" either: Lem's state keeps a task record a limited
  time (`state.keep_days`), so the absence of a landed record proves no absence of a landing; the
  line says only what the record shows.
- A pick is read as a numbered line only when the literal read fails, so an option whose own words
  start with a number keeps its meaning (criterion 2, case 5).
- The numbered read also steps aside for a pick that equals an option once that option's
  surrounding whitespace is trimmed. It prevents a wrong pick recorded with no error: the options
  `("Keep", "1. Keep ")` and the pick `1. Keep`, which `PICK` gives for the second option copied
  word for word, would read as the numbered line of `Keep`, and `answers.family_of` carries the
  pick into the lead's decision. The input is rare (a lead's `--option` with a trailing space
  whose words read as another option's numbered line; no case on record), but without the check
  the break is silent and reaches the careful topic. It sits on the decision above (literal
  first, from criterion 2, case 5) and reaches only the numbered read of `record.parsed`: such a
  pick stays refused, as today.
- The record's form does not change: `pick` stays a string that is one of the brief's options, so
  the release before reads each record this one writes.

## What it will not verify

- The line in the owner's real Inbox: no review sends a message from this task; the builder's run
  of `line_of` shows the text the Inbox message carries.
