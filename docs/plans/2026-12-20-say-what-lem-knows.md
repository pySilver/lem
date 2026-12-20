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

## Plan talk

Who argued the plan:

- the reviewer: Codex, seat `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml` (this
  machine's choice); its pane's status line showed `GPT 6.3 Astra high`. Another family than the
  defender.
- the defender: Claude Code; its pane's status line showed `Opus 5.5 high`.

The say-back's two paragraphs agreed with the criteria and the worktree's code: no question 1.
The talk had 6 turns (bound 10).

The list:

2. Task 2's numbered read after `PICK` trims a pick's trailing whitespace: with the options
   `("Keep", "1. Keep ")` (`ask.inputs` keeps an option's whitespace), the second option copied
   word for word reaches `parsed` as `1. Keep`, the numbered line of `Keep`, and the planned read
   would record `Keep` with no error; `answers.family_of` carries it into the lead's decision.
   **A design choice.** The repair (commit `e338773e6`) skips the numbered read when the pick
   equals an option with its whitespace trimmed, so that pick stays refused, as on the base. The
   reviewer held it twice, a layer over the decision "a pick is read as a numbered line only when
   the literal read fails" (cite: criterion 2, case 5): the guard also refuses `pick: 1. Keep`
   copied as the first option's exact numbered line, which criterion 2 and its chart take, and
   `found.string` in `parsed` still holds the trailing space that tells the two replies apart. The
   defender's position: `brief.options` prints the second option as `2. 1. Keep `, whose trailing
   space no reader sees, so `1. Keep` is either option as the expert saw it; the base refuses both
   replies (`record.parsed`, `pick.strip() not in options`), so the guard loses no pick the base
   takes; a refusal asks the expert once more and drops that expert's answer after a second one
   (`skills/lem-ask-expert/SKILL.md`, step 3), while a wrong pick gives no error. The reviewer's
   position: exact comparison on `found.string` keeps both distinct replies, at the risk of a
   wrong pick when an expert drops the final space. `stages/plan.md`, step 5, took it up the
   ladder: the gate judged it cheap (no ruling covers it, no such options on record, a reversal
   changes only `PICK` and `parsed` with no record migration), and the kept decision stands:
   the skip of the numbered read, as task 2 says. Decision 11.
3. Task 2 asked for a table test, but the bug was a refusal of `lem experts record`
   (`expert-pick`), which is loud, and the owner's ruling "A test only for a break worth catching"
   (`docs/rulings/rulings.md`) gives a fix a test only when its bug was silent. **Settled**: the
   defender first refuted it with tester rule 2's "read the change"; the reviewer held it with the
   ruling's words; the defender repaired it (commit `41b2ec4bf`): criterion 2 says `- no test:
   loud ...`, task 2 has no tests mark, and its builder reports a run of `record.parsed` on each
   case. This reverses the lead's decision 9, which the lead logs. Settled by the two, not checked
   by the review.

Each mechanism a repair added: the skip of the numbered read for a pick that equals a trimmed
option (question 2), on the decision "literal first" (criterion 2, case 5): the reviewer's word
is "layer over D", and the question closed as a design choice.

Raised, not argued: `src/lem/addons/proposals/verdicts.py`, module docstring line 6, also says a
pass "came back after the work of a finding the owner kept landed", and task 1's list of
docstrings does not name it (raised by the defender after the list).

No addition was refused as unpriced.

What changed in the plan: task 2 got the skip of the numbered read and its decision line
(question 2), and lost its table test and tests-first mark for a builder's report of the cases,
with criterion 2's `- no test` line (question 3). Tasks 1 and 3 did not change.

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
