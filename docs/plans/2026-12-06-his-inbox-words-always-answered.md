# His words in the Inbox are always read, and always answered

careful: yes, because "A decision that is the owner's is taken without him" is in reach: a "back" that Lem does not read keeps Lem taking his options, and a "busy" or a "go alone" that it does not read or carry out keeps a task waiting while he believes it goes on without him.

## Acceptance criteria

Size: full, because three paths of his Inbox words change: which threads are read, what a refused word sends back, and how a failed wake is tried again.

1. A "busy" or "back" that the owner replies in the thread of a task that ended acts on all tasks, as the same reply does in the thread of a task that runs.
   1. 07:50. gift-note-in-export lands. Its thread is at the top of his Inbox.
   2. export-notes-in-order is in its interview, and its question "Keep an empty cell for a missing note?" waits for him.
   3. 08:00. On his phone he replies "busy" in the thread of gift-note-in-export.
   4. At the next look of Lem's board server he is busy since 08:00, and export-notes-in-order takes "Yes", the recommended option.
   5. 12:00. He replies "back" in the same thread, and the next question of export-notes-in-order comes to him.
2. A word that the owner replies in a task's thread and that Lem refuses for good gets one message back in that thread, which says why the word changed nothing.
   1. 14:00. The merge of gift-note-in-export is on its way to GitHub.
   2. 14:00. On his phone he replies "go alone" in its thread.
   3. Lem refuses the word, because the merge is on its way.
   4. One message in the thread of gift-note-in-export says that "go alone" changed nothing, because the merge of the task is on its way.
   5. The next look sends no second message for the same reply.
3. A word from the owner's Inbox whose wake of the task's session failed wakes that session at a later look.
   1. The session of export-notes waits for his answer to a question.
   2. 09:00. He replies "go alone" in its thread. Lem records the word and withdraws the question.
   3. The message to the session fails, because agterm does not take it at that moment.
   4. At the next look, Lem sends `lem: export-notes owner` to the session again.
   5. The session takes the recommended option and goes on.

## How it works

```mermaid
flowchart TD
  A["He replies one of his words in a task's thread"] --> B["The server's look reads the thread, also of a task that ended"]
  B --> C{"Can Lem carry the word out?"}
  C -->|"yes"| D["The word runs, and the task's session is woken"]
  D --> E{"Did the wake reach the session?"}
  E -->|"yes"| F["Done"]
  E -->|"no"| G["The next look wakes it again"]
  G --> E
  C -->|"no, for good"| H["One message in the thread says why"]
  C -->|"not now"| I["The next look tries again, and the board shows why"]
  I --> C
```

## Tasks

1. **Read his words in the threads of every task, ended ones too** (criterion 1). The server's look (`src/lem/addons/inbox/words_taken.py`, `fresh_of`) takes the threads of each task record the workspace still holds, not only of tasks that did not end (`src/lem/app/asks/inbox_words.py`, `going`). The list asks for the most rows the Inbox gives (`MOST_ROWS`, 100, `src/lem/ports/plannotator_list.py`) at each call, and `limit_of` and `MARGIN` go: a count of the records cannot hold every thread once this Mac has more than 80 of them (101 task folders in this repository on 2026-12-06, `ls .lem/state/tasks | wc -l`). The list is newest activity first, and his reply is activity of its thread, so the reply brings its thread to the top: it is read at the next look unless more than 100 other threads get newer activity before it. A reply from before the release whose thread is not in the first 100 rows is not read; the count below names each such reply. A "go alone" or "with me" found in an ended task's thread is refused as `ended` (`src/lem/model/decisions/book.py`, `writable`) before any other check: `heard.on_task` reads the record and refuses a task that ended before it calls `alone.said`, whose first step, `release.checked`, would refuse a landed task of a release older than `BEFORE` with `release`, outside `FINAL`, and write a release hold on its ended record (question 6 of the plan talk). Task 2 answers the refusal. The take reads the words of every fresh thread before any word runs (`words_taken.py`, `ran`, which today runs each thread in turn), and of the "busy" and "back" it finds in all of them, only the newest by its moment runs: each older one is kept on its task's record (`Task.heard`) with the line "a newer WORD of the owner's, of HH:MM, came after it", and runs nothing. So a late "busy" that a late "back" follows takes no question of today's tasks. Before the change, count on this Mac, read only, the replies in ended tasks' threads that are one of his words and that no take took (`Task.heard`): the first look after the release runs each at its own moment, and the report names each one with its task, word and moment, and whether its thread is in the first 100 rows of the list. Tests: a unit case of `fresh_of` with a landed task whose thread holds a fresh "busy", a case that runs "busy" then "back" from a landed task's thread through the take to the busy file, each read at a look of its own; and a case where one look finds a "busy" and a later "back" (in one landed task's thread, and in the threads of two tasks), while another task has a question open: only "back" runs, the question stays open and takes no pick, and both replies are kept.
2. **A word refused for good gets one message in its thread** (criterion 2). Where a word is refused for good (`src/lem/app/owner/heard.py`, `one`, the codes of `FINAL`), one message goes to the thread of the reply, sent once for the reply. Its body is Lem's own fixed text for the refusal's code, with the word and the reply's moment (HH:MM), never the refusal's `why`, so two takes that make it for one code make one body. Its idempotency key is `lem-SLUG-heard-REPLY-CODE`. The send comes before the reply is kept in `Task.heard`: a take of the server's and one of a session's that read the reply at once, or a take after a stop between the send and the keep, send the same body under the same key, which the Inbox answers with the first message (`plannotator inbox --help`, `idempotency_key`). The code can differ between two such takes only when the task changed between them (its merge on its way, then merged), after a stop in that gap of one local write; then a second message under its own key says the newer refusal, and each message was true when it went (question 5 of the plan talk). This holds in both takes, the server's (`words_taken.py`, `in_thread`) and a session's (`src/lem/app/owner/heard_inbox.py`). A refusal of a part of a feature is never the word's refusal once the feature's write ran: `alone.part_went` takes a part that ended between the read of the parts and its write (`ended`) as it takes one whose merge went its way, and names it in the line, so the word on the feature stands and no message says it changed nothing (question 7 of the plan talk). Tests: a unit case for "go alone" on a task whose merge is on its way, which sends one message to that thread and none at a second take; one for "go alone" in a landed task's thread; and one for "go alone" in the thread of a landed task of a release older than `BEFORE`, which sends the `ended` message once, keeps the reply, and writes no hold on the record; and "go alone" on a feature one of whose parts ends before its write, which changes the feature, names the part, and sends no message.
3. **A failed wake is tried again** (criterion 3). Today a failed wake raises the port's fault (`Unanswered` from `src/lem/adapters/agterm_sessions.py`, `tell`), which neither `heard.one` nor `busy_task.one_swept` catches, so it stops the whole take of `words.looked` before the next word, and the retry finds the word on record and wakes nothing (questions 3 and 4 of the plan talk). The repair has three parts:
   1. The wake of a word (`src/lem/app/tasks/alone_acts.py`, `woken`, which "go alone", "with me" and the sweep of "busy" all call) catches the port's fault of `waking.wake`, writes the failed wake as a new act of the task's file of session acts, `Missed` (tag `missed`: its moment, the session, the why `owner`, and the fault's words; `src/lem/app/sessions/acts.py`), and returns `woke=False`. The take goes on to the next task and the next word, and the reply is kept once the word ran, as today.
   2. A duty of the board's server (a module of `src/lem/board/duties/`) wakes, at each tick, each task whose newest `Missed` act has no `Open` or `Wake` of the task at its moment or after it, while a live session carries the task, through `wakes.woken(duty, slug, "owner")`: a wake that fails again waits `memory.RETRY` (300 seconds) and goes to the server's log, as every wake of the server does. A task whose session was opened after the miss is not woken: the new session reads the task's files at its start.
   3. The proof that a wake is due is the miss on record, not the task's `mode_since`: so a wake of another word between the reply and its run (a typed "busy" at 09:01 before a "go alone" of 09:00 runs at 09:02) does not count as the wake of the word that failed after it, and a "busy", which keeps no `mode_since` (`alone_word.worded`), has its failed wakes tried again too.

   The file's old reader skips a line of a kind it does not know (`src/lem/app/sessions/log.py`, `read`: a `msgspec.ValidationError` is a `DecodeError`, which it suppresses), and the retention's reader takes only its `at` (`src/lem/store/retention/activity.py`, `acted`), so `BEFORE` reads the file the new code writes (AGENTS.md, two releases); a test decodes a file with a `missed` line by the acts of `BEFORE` and finds each other act. Tests: a unit case whose terminal port fails the wake of "go alone": the take keeps the reply, runs the next word of the look (a "back" in another thread), and writes one `Missed`; the duty's next tick with a port that takes the line sends `lem: SLUG owner` and writes the `Wake`, and a tick after that sends nothing; one where a sweep of "busy" fails the wake of one task and wakes the next; and one where the wake went the first time, so the duty sends nothing.

Each builder corrects the docstrings of the modules it changes, and checks the "When you go away" part of `docs/when-lem-needs-you.md` against its change: the text promises what the change makes true ("in the thread of any task", "Lem tells you so"), so no page is expected to change.

## Decisions

- **A word refused only for now gets no message in the thread.** A refusal that may pass (no Inbox, a write that came first) is tried again at each look and shown on the board, as today; a message at each look would repeat. The ask's "cannot carry out" is read as the refusals for good and the failed wake, which task 3 repairs. It rests on `heard.py` (`FINAL`) and the board's problem line of `words.py`.
- **A late word runs at its own moment, and of the "busy" and "back" that one look finds, only the newest runs.** The words in ended tasks' threads that no take read run at the next look with the moment the Inbox took them, as every Inbox word does: the order rules of "busy" and "back" (`busy.busied`, `busy.said`, a newer word only) keep an old word from undoing a newer one that the busy file holds. Those rules see only the file, so two words that wait in the Inbox at once would each run in turn, and a late "busy" would take today's questions before the late "back" after it runs (question 1 of the plan talk). "busy" and "back" set one state of the machine, so the newest of them is the state he left, and the older ones run nothing. Task 1 counts the words on this Mac first, so the report names what the first look will run.
- **A failed wake is a fact on record, and the board's server sends it again.** The task's record keeps its form; the file of session acts gets one new kind of line, `missed`, which the reader of `BEFORE` skips. The record and the wakes on record cannot show a failed wake: a wake of another word after the word's moment hides it, and "busy" keeps no moment on the task (questions 3 and 4 of the plan talk). The retry is the server's, with the wait and the log of its other wakes (`board/duties/wakes.py`, `aimed`), so no reply waits on it and no take of his words stops on it. It rests on criterion 3 and on that code.

## What it will not verify

A live failure of agterm's message: the tests fail the terminal port. The count of task 1 is this Mac's alone.
