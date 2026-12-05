# A late reply to an answered question is read once

careful: yes, because the change adds to a task's record a mark that a reply of the owner was read, and the topics "A task's record is lost or wrong" and "A decision that is the owner's is taken without him" are in reach: a mark on the wrong question, or on a whole reply, would drop his words for another question with no word.

## Acceptance criteria

Size: full, because two readers of the Inbox (his words and his pick), the typed take, a new mark in the task's record that the release before must still read, and the stage text.

1. The owner's words in a later Inbox reply to a question that already has an answer are said to him once, and then no read of his Inbox gives them again: the answer on record stays.
   1. The ask 2 of the task export-notes holds "Which export form?" (question 2/1) and "Keep the empty cell?" (question 2/2).
   2. The owner picks A for "Which export form?" on the page at the Mac. "Keep the empty cell?" still waits.
   3. Later, in his Inbox reply msg_3, he writes "a file per week" under Other for "Which export form?".
   4. `lem ask took export-notes --inbox msg_3` records nothing for it, and its `unread` names the line `lem ask took export-notes --typed "a file per week" --question 2/1 --reply msg_3`.
   5. The session runs that line. It records no answer, and its `before` says A, from the page at the Mac. The session says once in the thread that "Which export form?" was already answered with A on the page.
   6. Each later `lem ask took export-notes --inbox` gives no fault for msg_3, and `lem ask show export-notes` lists msg_3 no more, while "Keep the empty cell?" still waits.
   7. The answer of "Which export form?" on record is still A, from the page.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_late_reply.py` in `tests/unit/asks/test_late_reply.py`
2. The owner's pick in a later Inbox reply to a question that already has an answer is said to him once too: the owner picks A on the page, the Inbox still holds the question open because its withdrawal did not run yet, and he picks B there in reply msg_4; the next `lem ask took export-notes --inbox` says A from the page in `before`, every take after it says nothing of msg_4, `lem ask show` lists msg_4 no more, and the answer on record stays A.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_late_reply.py` in `tests/unit/asks/test_late_reply.py`
3. His words for another question in the same late reply still reach the session: in reply msg_5 he writes "a file per week" for "Which export form?", already answered with A, and "only on Mondays" for "Keep the empty cell?", which waits.
   1. `lem ask took export-notes --inbox msg_5` names both his words in `unread`, each with its own line.
   2. The session runs the line of "Which export form?". `before` says A, from the page.
   3. The next `lem ask took export-notes --inbox` still names "only on Mondays" for "Keep the empty cell?", and `lem ask show` still lists msg_5.
   4. The session runs the line of "Keep the empty cell?". Now msg_5 is listed no more, and no take gives a fault for it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_late_reply.py` in `tests/unit/asks/test_late_reply.py`
4. A task's record keeps reading across the release: Lem reads a task whose record Lem 0.4.20 wrote, with no mark of a read reply, and each key of the release before is still in the record Lem writes after a late reply is read.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_late_reply.py` in `tests/unit/asks/test_late_reply.py`

## How it works

Criteria 1 to 3 together: a later answer to an answered question changes no answer, and it is said once.

```mermaid
flowchart TD
  A["The owner answers a question that already has an answer, in an Inbox reply"] --> B{"A pick or his words?"}
  B -->|"his words"| C["The take names his words with the line that takes them"]
  C --> D["The session runs the line"]
  B -->|"a pick"| E["The take says the answer on record"]
  D --> E
  E --> F["Lem marks that reply read for that question only"]
  F --> G["The session says once in the thread which answer was taken and where"]
  F --> H{"Does the reply carry words for a question that still waits?"}
  H -->|"yes"| I["The reply stays listed, and those words still come"]
  H -->|"no"| J["The reply is handled, and no read gives it again"]
```

## Tasks

1. **A late reply is read once** (criteria 1 to 4). Today a later answer to a question that is not open records nothing and writes nothing: `model/asks/answering.applied` puts it in `before`, and `model/asks/answer_owes.owes` returns the ask as it was when nothing was recorded, so the reply never reaches `Ask.handled`. `app/asks/inbox_read.read_one` keeps the fault of his words unless the answer on record came from the same reply (`model/asks/unread.Unread.taken`), and `applied` says a pick again unless it is the answer on record itself (`model/asks/picked.Pick.repeats`); an answer from a page or the terminal has no reply, so neither ever holds. Add to the question's record the Inbox replies that answered it after its answer and that a take read: a new key with an empty default beside the old ones, which records of 0.4.20 read past (`records/base.py`, unknown keys). A typed take with `--reply` on a question that is not open (`app/asks/took_typed.py`, `model/asks/typed_reply.py`) records that mark on that question, but only when the Inbox's record of that question holds a sent answer of that reply (the read of `carried_of` gives its fault with that reply); for any other reply, a note of his that the session named by mistake too, it records nothing and handles nothing, as today, so the mark rests on what the Inbox holds and never on the flag alone (question 3 of the plan talk, with its case); an Inbox take that says a pick of another reply in `before` records it too. `Unread.taken` and `Pick.repeats` then also hold for a reply so marked, so `read_one` drops the fault and `applied` does not say the pick again. The write happens also when no answer is recorded. Such a write of an Inbox take hands to `Ask.handled` only the replies whose late picks it marked, and none that carried a fault; never the whole list `Taking.handled` gives, so a separate note of his in another reply stays listed (question 6 of the plan talk). A case puts the late pick of criterion 2 in msg_4 and a note in msg_5, and finds msg_5 still listed after the take. A write that records an answer keeps today's rule. The reply goes into `Ask.handled` only once no other question of the ask still holds a fault from it in the Inbox's record, open or answered with no mark of that reply (question 1 of the plan talk): `typed_reply.handled_of` counts each carried question but the named one, whatever its state, since a fault the mark took is no longer carried, and `took_typed.carried_of` reads the Inbox for a take with `--reply` when another question of the ask waits, as today, and also when the named question is not open. So the words of criterion 3, and his words for two answered questions in one reply, are never dropped when the session stops between two typed takes; a case takes his late words for two answered questions of one reply, stops after the first take, and finds the reply still listed and the second fault still given. The mark is per question, never per reply: one reply can carry words for an answered question and for one that waits. When an effect the write owes fails, the refusal of `taking.settled` names each answer on record that a late answer met (`before`), with where it came from, as it names the answers recorded and those Lem could not read: the mark is written before the effects run, so the next take, which the mark keeps quiet, never says it again, and the refused take is the one place the session reads it (question 2 of the plan talk). A case runs the pick of criterion 2 with the Inbox that refuses the withdrawal's send, and finds A from the page in the refusal's `why`. The fault of his words under Other names his words in its line (`model/asks/unread.py`, `unread_of` and `Unread.told`), as criterion 1, step 4 gives it: `--typed "a file per week"`, with each `"`, `\`, `$` and backquote in them escaped for the shell, in place of the `"WORDS"` the session fills today; `LABEL` stays for his words with no pick on an open question, where the session types the option they name (question 7 of the plan talk). The fault of a question that is not open says so in its `why` ("answered before"), and its line names his words also when he picked none, since no option of them is taken: the session runs that line as it is (question 8 of the plan talk). The test cases: the run of criterion 1 through the fake Inbox (`tests/fakes/plannotator.py`) and `world.py`; the pick of criterion 2, with the withdrawal of the page's answer left due; the two questions of criterion 3; a record of the old form, with no mark, that reads and gives the fault as today, and the record written after the take that still holds each key the old one had (criterion 4); a typed take with no `--reply` on an answered question, which still records nothing. Files: `src/lem/records/asks.py`, `src/lem/model/asks/unread.py`, `src/lem/model/asks/picked.py`, `src/lem/model/asks/answering.py`, `src/lem/model/asks/answer_owes.py`, `src/lem/model/asks/typed_reply.py`, `src/lem/app/asks/took_typed.py`, `src/lem/app/asks/took_inbox.py`, `src/lem/app/asks/inbox_read.py`, `src/lem/app/asks/taking.py`, and `tests/unit/asks/test_late_reply.py`.
2. **The documents** (criterion 1, step 5). `skills/lem/harness/claude-code/ask-owner.md` says "A question answered before records nothing": it now records that the reply was read, so a later take does not give it again, and the session says in the thread once which answer was taken and where. Its paragraph "His words that Lem could not read" opens with the fault that says "answered before": run its line as it is, read no option from his words, put no new ask and ask him nothing, and say the answer of `before` in the thread once; its line on `"WORDS"` under "Other" goes, since the line now names his words (questions 7 and 8 of the plan talk). Correct each docstring task 1 made false: `took_typed.py`, `inbox_read.py`, `took_inbox.py`, `answering.py`, `answer_owes.py`, `unread.py`. Look at `docs/when-lem-needs-you.md` for a sentence on a second answer, and correct it when the change made it false. Files: those named.

## Decisions of the plan

- The mark is per question, not a new entry of `Ask.handled`: `handled` is per ask, and a reply marked handled for an ask drops the words it carried for every question of that ask (criterion 3). It rests on `replies.py`, line 47, which lists a reply while an ask has not handled it.
- A later answer never replaces the first one: the first answer closes the question in every place (`skills/lem/prompts/session.md`, "While the owner is needed"), and the task's decision 1 left that out of this task.
- A reply that comes after the messages of two asks of one thread that both wait stays listed for the other ask until that ask handles it, as every reply does today: `app/asks/replies.py`, `answering`, lists a reply for each waiting ask before it that has not handled it, and `answer_owes.owes` hands no reply for an ask that recorded nothing. This task does not change that rule for every reply; its take of such a reply again gives no fault and no `before` for the marked question, so nothing is said to him twice. Criterion 1, step 6 is a run of one ask, and holds (question 4 of the plan talk).
- The late pick of criterion 2 is in this task, though the review named only his words: it is the same defect in the same two functions (`applied` and `owes`), and one mark fixes both.

## What it will not verify

- A real reply in the owner's Inbox: the cases use the Inbox's record as the fake port gives it, in the form of `read_thread`.
- That the session writes the line in the thread only once: that is the stage text's, and a real task shows it.
