# Recover the mockup question after a restart

careful: yes, because the change rewrites how Lem records the owner's answer on a mockup card, and a defect there reaches "A task's record is lost or wrong: its state, its decisions and its approved criteria" (task 1).

## Acceptance criteria

Size: full, because the change touches the take of the owner's answer, the list a new session reads, and the stage text that acts on it.

1. When the owner picks "Change it" with no note on a mockup card and the session stops right after Lem records that answer, the next session waits on no card he already closed, and Lem tells it to show him the same version again on one new card that says "Change it" needs a note.
   1. The version `mockup-2.html` of the task refund-confirm waits on its card in the owner's Inbox.
   2. The owner picks "Change it" and writes no note, and the Inbox closes the card.
   3. Lem records that his answer counts for nothing, and the session stops before its next step.
   4. A new session starts: nothing waits on the closed card, and Lem tells the session to show `mockup-2.html` again.
   5. The new card on `mockup-2.html` says that "Change it" needs a note of what to change.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_mockup_end.py` in `tests/unit/asks/test_mockup_end.py`
2. When the session stops after Lem dropped the unanswered question on a mockup version and before it shows that version again, the next session is told to show that version again, and after that the owner's Inbox holds exactly one open card on it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_mockup_end.py` in `tests/unit/asks/test_mockup_end.py`
3. When the session restarts again after `mockup-2.html` was shown again, the owner still has only that one open card on it, Lem tells the session to show nothing again, and the session waits for his answer on that card.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_mockup_end.py` in `tests/unit/asks/test_mockup_end.py`
4. A valid answer keeps its note and the rules of the base: "Change it" with the note "name the customer" on `mockup-2.html` is recorded with that note and the next version may be put; "It is right" and "Cancel the task", with or without a note, are recorded as on the base; and after none of them is the session told to put `mockup-2.html` again.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_mockup_end.py` in `tests/unit/asks/test_mockup_end.py`
5. This branch deletes the two backlog items it fixes, `docs/backlog/a-restart-after-withdrawal-can-leave-the-owner-without-a-mockup-card.md` and `docs/backlog/a-restart-before-withdrawal-can-wait-on-a-closed-mockup-card.md`.
   - no test: loud: the pull request's diff shows the two files deleted

## How it works

The take and the withdrawal become one write, and the list a new session reads names the version to put again until a newer ask of that version exists.

```mermaid
flowchart TD
  A["The owner picks Change it with no note"] --> B["The Inbox closes the card"]
  B --> C["lem ask took: the question is withdrawn in the same write"]
  C --> D{"Does a newer ask of the same version exist?"}
  D -->|"no"| E["lem ask show names the version to put again"]
  E --> F["The session puts the version again"]
  F --> G["One open card on the version"]
  D -->|"yes"| H["lem ask show names nothing to put again"]
```

## Rules and their places

Search: `unanswered`, `closed_fault`, "no answer on the card"; `mockup-waits`, `read_first`, `is_version`; `withdrawn`, `late`, `idempotency_key`, `put_again`; then one layer up and down: the callers of the take (`took_inbox.questions_of`), the readers of its `recorded` (`stages/mockup.md` step 4), the callers of `show` (every session start, `stages/mockup.md` step 1), and the write of a put (`recorded.ask_of`, `made.made`, `send.message_of`). Searched by the defender and the reviewer in the plan talk.

- **A card answer on a version that answers nothing is withdrawn in the take's own write, with the mark `put_again` on its ask, and is no answer of the owner.** Places, all task 1:
  - `src/lem/app/asks/took_version.py` `unanswered`, `stepped`, `then`: the withdrawal (`owed.settled`, as `close.closing` writes it) and the mark in the same write that keeps the reply as read;
  - `took_version.closed_fault`: its line names no `lem ask close` any more;
  - `src/lem/app/asks/took_inbox.py` `questions_of`: its `recorded` stays empty for this case, since `answering.recorded_of` would list the withdrawn question and `stages/mockup.md` step 4 reads `recorded` as his answer;
  - `src/lem/records/asks.py` `Ask.put_again`, a bool left out of the JSON when false, and `src/lem/store/forms.py` `NEEDS` (`"task.asks[].put_again": 3`, above the form 2 that 0.4.37 writes, `NEWEST` stays 3);
  - `skills/lem/stages/mockup.md` step 4 and `skills/lem/harness/claude-code/ask-owner.md` ("A version of the mockup"): the take withdrew the card already.
- **`lem ask show` names a version to put again while its newest ask carries `put_again` and no later ask of that version exists.** Places, all task 1:
  - `src/lem/app/asks/show.py` `show`: the one place that sees `record.task.asks` whole, so it decides, for each version's ask with `put_again`, whether a later ask of the same version exists, and hands that to `listed`;
  - `show.Listed` (a new field `again`, the version's name) and `show.listed`, with one line in `say`;
  - `src/lem/app/asks/mockup_checks.py` `read_first`: no change; it lets the put pass, since the withdrawn ask does not wait;
  - `recorded.ask_of` and `made.made`: no change; the new put is a new ask id and so a new idempotency key (`lem-SLUG-ID`), which `send.message_of` sends, so the Inbox makes a new card;
  - `skills/lem/stages/mockup.md` step 1: the case, and step 3 puts that version with its ask file and makes no new version.
- **Every version's card says that "Change it" needs a note, within the 120 words of a question (`words_read.QUESTION`, checked by `checked.within`).** Places, all task 1:
  - `skills/lem/stages/mockup.md` step 3: the line `Only your reply on this card counts. Pick one answer.` becomes `Only your reply on this card counts. “Change it” needs a note.`; the step 3 example with that line passes `checked.within` (run by the defender in the plan talk; the example with the line added beside the old words had 125 words and was refused);
  - the line of the take (`took_version.closed_fault`) and the line of `show` (`show.listed`, its `say`): put the ask file again with that line in place of the old one when the file lacks it, and on an `ask-words` refusal cut other words of the ask, as its fix says, and put it again;
  - the limit, no change: `words_read.QUESTION`, read by `checked.within`, which `recorded.stored_of` runs on the stored text before the put writes anything.

## Tasks

1. **The take withdraws, and the list names the version to put again** (criteria 1 to 5; tests first for criteria 1 and 2, because the shape is set here (`Ask.put_again`, `Listed.again`, the take's empty `recorded` and its line) and each has a check that fails on the base; tests after for criteria 3 and 4, by the break first of rule 2 of "The rules of a test", because each holds on the base and its break is in this task's new code). Files: `src/lem/app/asks/took_version.py`, `src/lem/app/asks/took_inbox.py`, `src/lem/app/asks/show.py`, `src/lem/records/asks.py`, `src/lem/store/forms.py`, the model they read (`src/lem/model/asks/mockup_end.py` or a module beside it), `skills/lem/stages/mockup.md` (steps 1, 3 and 4), `skills/lem/harness/claude-code/ask-owner.md` ("A version of the mockup"), the tests below, and the two backlog items, which the task removes. Each place of `## Rules and their places` is this task's.
   - When `lem ask took` reads a card answer that answers nothing on a version's ask (`took_version.unanswered`: "Change it" with no note, a skip, or words with no pick, each of which the Inbox closed the card at), it withdraws that question and sets `put_again` on its ask in the same write that keeps the reply as read. Its `recorded` stays empty. Its line to the session then says only to put the version again, with the note line, and to tell the owner where he answers.
   - `lem ask show` gives, for a version whose newest ask carries `put_again` and with no later ask of the same version, the version to put again (`again`) and one line that says so. A version withdrawn for another reason (the task was dropped or parked, a breaker, a move, an explainer) carries no mark and is not named. After the version is put again, `show` names nothing.
   - The new put of the same version makes a new card in the Inbox: a new ask id and so a new idempotency key, and `mockup-waits` passes since the withdrawn ask does not wait.
   - The card of every version says that "Change it" needs a note: the line of step 3 above, inside the one `:::question` block, which `mockup_end.form_fault` already lets through.
   - `stages/mockup.md` step 1 gets the case: `lem ask show` names a version to show again, so step 3 puts it with its ask file, with the note line, and makes no new version. Step 4 and `ask-owner.md` say the take withdrew the card already.
   - The tests run at the unit level with the fake Inbox of `tests/unit/asks/test_mockup_end.py`, never the owner's Inbox. In run 1 the tester rewrites `test_a_sent_answer_that_answers_nothing_records_nothing_and_the_version_is_put_again`, whose rule this task changes (it asserts the open state and the `lem ask close` line, and closes the ask itself), to the new rule, with a check of its own for each criterion that fails on the base: criterion 1, the take and then `lem ask show` as a new session runs it (`world.show_asks`), with no open key on the closed card and `again` named (the base lists the open key); criterion 2, the take, then `lem ask close` as the base's session ran it, then `show`, which names `again` (the base names nothing). Its three rows ("Change it" with no note, words with no pick, a skip) stay.
   - Criterion 3, in run 2, by the break first: the break deletes the condition of `show.show` on a later ask of the same version, so that `show` names `again` after the put of the same version. The case: the put of the same version, one new card in the fake's states, then `show`, which names no `again` and waits on the new card. The tester writes it only as rule 1 allows, else the line `- no test: REASON`.
   - Criterion 4, in run 2, by the break first: the break sets `put_again` on a valid answer, or drops its note. The cases are the rows of `test_his_pick_on_the_card_is_his_answer_with_his_notes_in_the_same_reply` as one table: "Change it" with a note, "It is right" with and without a note, "Cancel the task" with and without a note, each a `pytest.param(..., id=...)`, each asserting the answer and note as on the base and that `show` then names no `again`. A row "without a note" sends no `FEEDBACK` body, which `mockup_end.answer` counts as a note. A row that a test of the base already catches on the break is `- no test: caught by NAME`, as rule 2 says.
   - The release pair test (`tests/unit/store/test_release_pair.py`) finds `put_again` in `NEEDS`.
   - Keep the output of the runs of these cases in the task directory, `recovery-runs.md`.

## Decisions

- The take withdraws the question itself, so the window of criterion 1 (an open ask whose card the Inbox closed) is no longer a state that Lem writes. Rests on: `took_version.unanswered` already decides there that the answer answers nothing and the card is closed, and `close.closing` is the withdrawal a later `lem ask close` would write.
- A record that the release before wrote inside that window (an open version's ask whose closing reply a take already handled) is not repaired. Such a record needs a session that stopped between the take and `lem ask close`, two commands of one turn, on 0.4.37 or older; the upgrade may come any time before the session reopens (`skills/lem/prompts/session.md`, `dead`). Its repair is new code: `show` lists no handled reply, and `lem ask took` refuses a call with no reply id (`src/lem/cli/ask/took.py` `run`). The gate's check settled it (decision 11): no task record on this Mac holds a version of a mockup (2026-12-20, 359 records in the two task folders under `~/Projects`, 0 version asks), so no record is in that state. Rests on that scan, and on the base, which has the same wait.
- A new key, `Ask.put_again`, marks the closed card. No fact on the base survives the withdrawal and names its cause: the reason lives only in the `Due` of the withdrawal, which `due.ran` clears once it runs; `Question.withdrawn` is a time; `late` with `handled` matches an explainer's request too. It goes into `NEEDS` at form 3, not into `MAY_DROP`, since a write of the release before that dropped it would bring back the case of criterion 2 with no sign; the release before then refuses the write with `record-form`. Rests on: the two-release rule of `AGENTS.md` and `src/lem/store/forms.py`.

## What it will not verify

- The real Plannotator Inbox: the ask forbids a question to the owner, so the runs use the fake Inbox of the test levels.

## Plan talk

Who argued the plan:

- the reviewer: Codex, GPT 6.3 Astra, high (its pane's status line); the seat `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml`, this machine's choice; not the same family as the defender;
- the defender: Claude Code, Opus 5.5, high (its pane's status line).

The reviewer's say-back agreed with the criteria and with the code (`took_version.closed_fault`, `stages/mockup.md` step 1): no question 1. Five turns, six questions, all repaired once in b3cbf5f70.

The questions, as the reviewer numbered them:

2. **Which fact survives the withdrawal and names its cause?** Settled: no fact on the base does (the reason lives only in the `Due` that `due.ran` clears; `Question.withdrawn` is a time; `late` with `handled` matches an explainer's request), so the repair adds `Ask.put_again`, in `NEEDS` at form 3 (0.4.37 writes form 2). Settled by the two, not checked by the review.
3. **How does the card with the note line pass the word limit?** Settled: the step 3 example with the line added had 125 words and `checked.within` refused it (120 at most, `words_read.QUESTION`); the line now replaces "Pick one answer.", and the example passes at 118. Settled by the two, not checked by the review.
4. **What requires a fresh Inbox read on every show?** A design choice. The plan's position after its repair: keep the exclusion of a record of the release before inside the window, since it needs a new write in `show` for a rare record, and the base has the same wait (`show.show` already reads the thread, `replies.unhandled`). The reviewer's position: the window is not one turn, since a dead session reopens after any upgrade (`skills/lem/prompts/session.md`, `dead`), and a take can redo the write (`inbox_thread.read` returns every sent ask, `took_version.step_of` reads the sent pick again). The defender's last answer cited `took_inbox.took` with no reply id; the command refuses that call (`src/lem/cli/ask/took.py` `run`, `page_refused`), so the reviewer's route needs new code too. Plan step 5 took it: the gate's check kept the exclusion, since no record on this Mac is in that state (decision 11).
5. **Which wrong result proves criterion 3 on its own?** A design choice. The plan's position: tests first, criteria 1 to 3 in one sequence. The reviewer's position: on the base that sequence fails before criterion 3's check, and with the base's explicit close and put the base already shows one card, so criterion 3 has no check of its own that fails on the base (`agents/lem-tester.md`, rules 1 and 2). Plan step 5 took it: criteria 1 and 2 tests first, each with its own check; criterion 3 tests after, by the break first (decision 8).
6. **Which places keep each rule?** A design choice. The plan's position: the places of `## Rules and their places` after its repair. The reviewer's position: the second rule's place is `show.show`, which alone sees `record.task.asks`, not `listed`, and the note rule lacks `took_version.closed_fault`, `show.listed`, `show.show`, `recorded.stored_of`, `checked.within` and `words_read.QUESTION` (`stages/plan.md`, step 1). Plan step 5 took it: `show.show` decides the later ask, and the note rule names its places by symbol (decision 9).
7. **What checks the rest of criterion 4?** A design choice. The plan's position: a tests-first table of each pick with and without a note. The reviewer's position: on the base the table passes, so it proves no wrong result (rule 1), and `FEEDBACK` in each reply of the existing test counts as a note (`mockup_end.answer`). Plan step 5 took it: criterion 4 by the break first in run 2, with no `FEEDBACK` on a no-note row (decision 10).

The mechanism a repair added: `Ask.put_again` (question 2), closed by the reviewer as a layer over decision 1, the take's withdrawal, whose cite is existing code (`took_version.unanswered`, `close.closing`).

No question was raised after the first turn. No addition was refused as unpriced.

What changed in the plan, by question and by task (task 1, the one task):

- 2: the decision on a new key, the take's mark, `src/lem/records/asks.py` and `src/lem/store/forms.py` in task 1's files.
- 3: the note line of `stages/mockup.md` step 3, and the retry on `ask-words`.
- 4: the premise of the decision on the record of the release before.
- 5: task 1 tests first, and the rewrite of the old take test.
- 6: `## Rules and their places`.
- 7: criterion 4 as a table of each pick.
