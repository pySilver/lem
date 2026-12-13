# A late Inbox answer delivers its note once

careful: yes, because the change decides which words of an Inbox reply reach the session as the owner's note on an ask (the topic "A decision that is the owner's is taken without him, or one taken for him is missing from the pull request he reads"), beside the take's checks of the criteria and of the reply's author.

## Acceptance criteria

Size: full, because the change touches the rule of which Inbox replies a take reads, which a topic of the project reaches.

1. The owner's own words in his late Inbox answer to an ask whose question the page answered reach the session once, as the take's note.
   1. Ask 2 of task export-notes holds one question, "Which export form?", with the options A and B, and the Inbox took it as message msg_1.
   2. The owner picks A on the page at the Mac; the withdrawal of the question in the Inbox stays due.
   3. In his Inbox reply msg_4 he picks B and writes "and drop the empty rows too".
   4. `lem ask took export-notes --inbox msg_4` says A from the page in `before`, records no new answer, and its `notes` hold "and drop the empty rows too" once, from msg_4.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_questions.py` in `tests/unit/asks/test_questions.py`
2. A second take after that gives his words no second time: `lem ask took export-notes --inbox msg_4` run again has empty `notes`, and `lem ask show export-notes` lists msg_4 no more.
   - no test: a second take, and lem ask show, give msg_4 no more on the base too, so no check of it can fail on the base (rule 1 of the tester's rules); the case of criterion 1 runs this retry on the branch as a check that proves no criterion
3. A plain note in another reply after that ask, which picks nothing, is not taken as a note of it: his reply msg_5 "thanks" after msg_4 gives no note in either take.
   - no test: on the base msg_5 "thanks" gives no note in any take, so no check of it can fail on the base (rule 1); the case of criterion 1 runs the take of "thanks" on the branch as a check that proves no criterion
4. The take keeps its two checks: a reply after the criteria's ask that no longer waits is never read for that ask, and a message in the thread that is not the owner's is never read as his reply.
   - no test: the two checks are base code the change does not touch (late_listed.owed for the criteria's ask, inbox_heard.answering for the author), so no new check of them can fail on the base (rule 1), and a tests-first task takes no break (rule 2); their tests on the base stay green

## How it works

The take reads the owner's replies in the task's threads. For an ask whose question still waits it reads every reply of his after the ask's message, as today. For an ask none of whose questions waits it now reads a reply too, but only when that reply is his late answer to it, the rule `late_listed.owed` already gives to `lem ask show`.

```mermaid
flowchart TD
  A["A reply of the owner after an ask's message"] --> B{"Does a question of the ask wait?"}
  B -->|"yes"| C["The take reads the reply and gives his words"]
  B -->|"no"| D{"Is it the criteria's ask?"}
  D -->|"yes"| E["The take does not read the reply for it"]
  D -->|"no"| F{"Does the reply pick an option that no take read?"}
  F -->|"yes"| C
  F -->|"no"| E
```

## Tasks

1. The take reads a late answer to an ask that no longer waits (criteria 1 to 4). Tests first: the tester writes the case of criterion 1 against the fake Inbox before the code, the one test of this task; it fails on the base because the take's `notes` are empty, and the red test tells the builder what to make. The same case must also run the second take of msg_4 (empty `notes`) and msg_5 "thanks" (no note) on the branch, since the ask says "Check a retry and an unrelated note": these are checks that prove no criterion. Criteria 2, 3 and 4 hold on the base already (the base gives msg_4's words in no take and msg_5's in none, and criterion 4's two filters, `late_listed.owed` for the criteria's ask and `inbox_heard.answering` for the author, are base code the change does not touch), so no check of theirs can fail on the base (rule 1 of "The rules of a test", `agents/lem-tester.md`), and a tests-first task takes no break (rule 2, "No break"): the tester gives each its `- no test: REASON` line by rule 2. The builder changes `inbox_thread.unhandled_of` in `src/lem/app/asks/inbox_thread.py` to give `replies.of_thread` every sent ask of the thread, so that `late_listed.owed` decides for an ask that no longer waits, as `lem ask show` already does through `replies.unhandled`; it brings the docstrings of `inbox_thread.py` and of `took_inbox.py` in line, and removes the backlog item `docs/backlog/a-note-in-a-late-answer-to-an-ask-with-no-question-that-waits-never-reaches-the-session.md`. Files: `src/lem/app/asks/inbox_thread.py`, `src/lem/app/asks/took_inbox.py`, the backlog item, and the test file in `tests/unit/asks/`.

## Plan talk

Who argued the plan: the reviewer, Codex, GPT 6.3 Astra at high effort (its pane's status line; the seat `codex/gpt-6.3-astra:high` of `.lem/settings.toml`, another family than the defender's), the one reviewer that sat; the defender, Claude Code, Opus 5.5 at high effort (its pane's status line). Four turns, under the bound of 14.

The reviewer's say-back agreed with the criteria and with the code, so there was no question 1. The list, and how each question ended:

2. Two takes of msg_4 that overlap both give the note, since each reads `read.notes` before `taking.wrote`. Settled: refuted. The server wakes one session of a task, its newest (`tests/unit/asks/test_inbox_wakes.py::reply_wakes_the_asks_task`, `src/lem/app/sessions/log.py:carrier`), and the session checks that it still carries the task (`skills/lem/prompts/session.md`, "A wake-up"); the same read-then-write order holds on the base for every ask that waits. Settled by the two, not checked by the review.
3. The third decision's "one note" does not hold across takes when another ask before the reply waits. A design choice. Repaired once (f6179cf0f: one note in a take; across takes the reply stays unhandled for the ask that waits "until that ask records an answer", as on the base). It held on the repair's text: `explain_asked.handled` (`src/lem/model/asks/explain_asked.py:157`) hands the reply with no answer recorded, so the exact condition is whether that ask has handled the reply (`replies.answering`, `reply not in ask.handled`). The positions: the repaired text, against the exact condition. The ladder decided it after the talk: the gate, checkable, took the exact condition (decision 8), which the third decision and "What it will not verify" now say.
4. Task 1 said the retry of criterion 2 fails on the base; it does not, since the base gives msg_4's words in no take. A design choice. Repaired once (f6179cf0f: only criterion 1's case fails on the base; criteria 2 and 3 get their lines by rule 2 of the tester; the case may run the retry and msg_5; the tester takes the break for criterion 4). It held: rule 2's "No break" exempts a tests-first task, so there is no break of criterion 4, and no new case of the base's two filters can fail on the base; and the ask in `task.md` says "Check a retry and an unrelated note", which "may" makes optional. The positions: Task 1 as repaired, against a Task 1 whose case must run the retry and msg_5 as checks that prove no criterion, with criteria 2 to 4 given their `- no test` lines by rule 2. The ladder decided it after the talk: the gate, checkable, took the reversed text (decision 9), which Task 1 now says.

No repair added a mechanism. No question was raised after the first turn, and no addition was refused as unpriced.

What changed in the plan: task 1 took repair 4 (its tests); "Decisions" took repair 3 (the third decision), and "What it will not verify" took a line for repair 3.

## Decisions

- **The rule is the one `lem ask show` uses, not a new one.** `replies.of_thread` already filters each ask by `late_listed.owed`: an ask that waits takes every reply, the criteria's ask never takes a late one, and another ask takes only a reply with a pick that no take read. `unhandled_of` only fed it the asks that wait. So the take and the list read the same replies. Rests on: `src/lem/app/asks/replies.py:answering` and `src/lem/app/asks/late_listed.py:owed`.
- **The retry is held by the mark that exists.** A take of the late answer keeps msg_4 as read on question 2/1 (`answer_owes.owes` hands only the replies in `Applied.marked`), and a later read finds the pick as one it read (`Pick.repeats`), so `late_listed.owed` is false and the reply is not read again. Rests on: `src/lem/model/asks/answer_owes.py:owes`, `src/lem/model/asks/picked.py:repeats`.
- **A late answer and a waiting ask in one reply give one note in a take.** When msg_4 also follows an ask that waits, it is one `Reply` with both asks, and `read` takes its notes once per reply. Across takes, the reply stays unhandled for the ask that waits until that ask has handled it (an answer recorded from it, or a request for an explainer in it, `explain_asked.handled`), so each take gives the note again until then, as on the base for every reply after an ask that waits: this task does not change that rule. Rests on: `src/lem/app/asks/replies.py:of_thread`, `src/lem/model/asks/answer_owes.py:owes`, and the decision on two waiting asks of `docs/plans/2026-12-04-answered-reply-clears.md` ("Decisions of the plan", question 4 of its talk).

## What it will not verify

- A reply that answers with words Lem cannot read (a fault) after an ask that no longer waits stays unhandled until the session takes his words with `--typed`, so each take gives its note again until then: the rule of `took_inbox.py` for a fault, for an ask that waits too. This task does not change it.
- Criterion 2 in a thread where another ask before msg_4 still waits: there msg_4's note comes again at each take until that ask has handled msg_4, on the base and after this task (the third decision). Criterion 2 is the run of one ask.
