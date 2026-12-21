# Say where to add a note after the last answer

careful: no. The change alters only the words of the Inbox notice that says Lem took an answer; it
keeps every record, key, wake and send, so no topic of `flow.topics` is in reach: no pull request
turns green, no record is lost, no decision is taken for the owner and nothing leaves the machine
that did not leave before.

## Acceptance criteria

Size: full, because the words change on three paths that withdraw a question, and a partial answer needs other words than the last one.

1. When an answer closes the last question that waits in an Inbox message, the notice that says
   Lem took the answer ends with two more sentences: no question of this message waits now, and
   the owner types another instruction for the task in the task's session, which the notice names.
   1. Task export-notes asks two questions in one Inbox message.
   2. The owner answers both on the page at the Mac.
   3. The notice in the thread says "Taken from the page at the Mac:", lists the two answers, then
      says that no question of this message waits now and that he types another instruction for
      export-notes in the session of export-notes.
   4. Later he types "also sort the rows by date" in that session, and the task gets it.
   - no test: the words of a notice the owner reads in his Inbox; no topic of `flow.topics` and no compatibility rule is in reach
2. The same two sentences end every notice that takes an answer and leaves no question of its
   message waiting, wherever the answer came from: words he typed in the session, words of his
   Inbox reply that the session took, an answer from the session to a question that Lem had moved
   into the Inbox, and his yes or his No to the criteria. Example: he types "yes" in the session
   to the last question of export-notes, and the notice says "Taken from the terminal:" and ends
   with the same two sentences as criterion 1.
   - no test: the words of a notice the owner reads in his Inbox; no topic of `flow.topics` and no compatibility rule is in reach
3. When an answer leaves a question of the message waiting, the notice names each question that
   still waits in this message, and says nothing about another instruction.
   1. Task export-notes asks two questions in one Inbox message.
   2. The owner answers the first one on the page at the Mac.
   3. The notice lists that answer, names the second question as still waiting in this message,
      and says nothing about another instruction.
   - no test: the words of a notice the owner reads in his Inbox; no topic of `flow.topics` and no compatibility rule is in reach
4. Nothing but the words of the notice changes. Where Lem sends no notice today, as for an answer
   he picks on a question in the Inbox other than the criteria's, it sends none. A plain "thanks"
   reply after the last answer is listed, taken and wakes a session exactly when it does today. A
   late answer to a closed question, a pick or words Lem cannot read, is listed and taken as today.
   Each case sends the same number of notices as today, and a second send after a failure gives no
   second notice: in the case of criterion 1 the thread holds exactly one notice.
   - no test: the change keeps behavior; the suite holds it

## How it works

Each answer that takes a question of an Inbox message off it goes through one place of words,
`answer_owes.told`, so the rule lives there, and its three callers pass what it needs: the ask
after the answer, whose `thread` is the task's slug, and so whether a question of it still waits
and which.

```mermaid
flowchart TD
  A["The owner answers a question of an Inbox message"] --> B{"Does Lem send a notice for it today?"}
  B -->|"no: a pick in the Inbox that is not the criteria's"| C["No notice, as today"]
  B -->|"yes"| D{"Does a question of the message still wait?"}
  D -->|"no"| E["The notice lists the answers, says no question of this message waits now, and says to type another instruction in the session of the task"]
  D -->|"yes"| F["The notice lists the answers and names each question that still waits in this message"]
```

## Rules and their places

**The notice of a withdrawal that took an answer ends, once no question of its message waits,
with the sentence that no question of the message waits now and the sentence that another
instruction for the task goes into the session of that task, named by the task's slug; while a
question waits, it names each question that still waits in the message, and only that.**

The search: `told(`, `Taken from` and `withdrawal(` in `src/lem`, and one layer up, the callers
of `owed.withdrawal` and `owed.settled` that pass words of an answer (`"answered"`). Its places:

- `src/lem/model/asks/answer_owes.py`, `told` and `withdrawal_of`: the words, and the answers of
  the page, the terminal, an Inbox reply the session took and a hold's read (`page_end.answered_on`,
  `typed_reply.taken`, `moved_holds.answered_ask` reach it through `owes`). Task 1.
- `src/lem/model/asks/moved_receipt.py`, `taken_owed`: a moved question that the session answered.
  Task 1.
- `src/lem/model/asks/criteria_asks.py`, `answered_ask`: the answer to the criteria's wait, his
  yes or his No, from any source. Task 1.

The other words passed to `owed.settled` or `owed.withdrawal` take no answer and stay as they are:
"No longer asked: ..." (`app/asks/close.py`), `APPROVED_ALONE`, `REPLACED`, and the `CLOSED`,
`IN_SESSION` and `UNREAD` words of `moved_receipt.py`. `held.py` keeps the words `owed.settled`
gave it, so it needs no change.

## Tasks

1. The words of the notice that took an answer, in `src/lem/model/asks/answer_owes.py` (`told`,
   `withdrawal_of`), `src/lem/model/asks/moved_receipt.py` (`taken_owed`) and
   `src/lem/model/asks/criteria_asks.py` (`answered_ask`), by the rule above. Serves criteria 1 to
   4. The second part of the words tuple (`"answered"`), which names the answer in the
   idempotency key (`owed.py:59`), the `supersedes`, the count of `Due` items and every wake stay
   as they are. The builder checks each case of the ask with a reproduction it does not commit, on
   disposable records and the suite's fake Inbox: the page's last answer, a partial answer, a
   typed answer, an answer in the Inbox, a "thanks" reply after the close and a real late pick,
   and compares the messages each sends and their keys with the base. It runs the unit files of
   these modules and of their direct callers, and names in its report each existing case that
   fails on the new words. Tests after: no criterion takes a new test (below), and the existing
   cases that read the old words are known only once the words change; the tester's run 2 brings
   those cases to the new words.

## Decisions of the plan

- **The place for another instruction is the task's session.** A typed message there always
  reaches the task (`prompts/session.md`: "his words typed here also answer a question of his
  Inbox"). The notice makes no promise about a reply in the Inbox: Lem lists a reply by its place
  in the task's one thread, after any message whose question still waits
  (`src/lem/app/asks/replies.py:47-57`), so a reply to a closed message may still reach another
  question of the task (decision 5).
- **The notice names the task by its slug.** `Ask.thread` holds the slug
  (`src/lem/model/asks/made.py:54`), and each caller of `told` holds the ask, so the name needs no
  new parameter beyond the ask; the task's agterm session carries the same name.
- **The words for the criteria's answer keep their place words.** An answer to the criteria
  picked in the Inbox says "Taken from the Inbox:" today and still does.
- **No test.** Each criterion changes the words of a notice that the owner reads where it shows;
  no criterion reaches a topic of `flow.topics` or the two-release rule, since the record keeps
  the same keys and the body of a `Due` already on record is sent as it was written.

## What it will not verify

- The live Plannotator Inbox: the builder uses the suite's fake Inbox, as the ask says.
- A notice already due on a record from before the change: it keeps its old words, which the
  record holds, and goes out with them.
