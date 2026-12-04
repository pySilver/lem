# Questions on Plannotator

careful: yes, because the owner's yes to the criteria and his answers move onto Plannotator pages and Inbox replies, which reaches "A decision that is the owner's is taken without him" and "A task's record is lost or wrong: ... its approved criteria", and the step replaces how Lem asks him, which his rulings of 2026-12-03 set ("A change bends a ruling of the owner").

Step 3 of `docs/plans/2026-12-03-lem-on-plannotator.md` (its part 3 and part 7, step 3). The task's
outcome, its Today and After, is in the task's `task.md`; the owner's directions are in its
`directions.md`; the design points the maintaining session settled before his yes are in its
`interview-notes.md`. This plan follows all three.

## Acceptance criteria

Size: full, because every question Lem asks the owner moves from Lem's own page and the board's cards onto Plannotator's pages and Inbox, and the skill `lem-ask`, the board's card pages and the pick by time go.

1. An interview's questions reach the task's Inbox thread with their own words and options, never as a note with an empty answer box: the interview of `export-notes-in-order` with three ready questions gives one message in the thread "export-notes-in-order" with three `:::question` blocks, each with its text and its options and the session's guess first, and no message "export-notes-in-order waits for the owner.".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_put.py tests/unit/asks/test_markdown.py` in `tests/unit/asks/test_put.py`, `tests/unit/asks/test_markdown.py`, `tests/unit/asks/world.py`, `tests/unit/asks/conftest.py`, `tests/fakes/plannotator.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_inbox_asks.py tests/unit/addons/outside/test_inbox.py` in `tests/unit/addons/outside/test_inbox_asks.py`, `tests/unit/addons/outside/test_inbox.py`, `tests/fakes/plannotator.py`
2. The criteria that wait for the owner's yes reach the Inbox as Markdown, whole, as `criteria-read-well-in-inbox` makes them, with one question under them: criteria of 65 lines with a `mermaid` chart show all 65 lines and the chart drawn, then one question with Yes, No and a box for his note.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_criteria_answer.py tests/unit/asks/test_criteria_parts.py` in `tests/unit/asks/test_criteria_answer.py`, `tests/unit/asks/test_criteria_parts.py`, `tests/unit/asks/world.py`, `tests/unit/asks/conftest.py`, `tests/fakes/plannotator.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_inbox_criteria.py` in `tests/unit/addons/outside/test_inbox_criteria.py`, `tests/fakes/plannotator.py`
3. At the Mac, a question with options, a picture, a chart, the criteria of the standard track or several questions at once opens as one `plannotator annotate` page over the task's session, with every ready question on that page and no focus taken; a yes to the session's guess, a value he types, or the one criterion of the fast track is one line in the terminal with the link to the task's Inbox thread, and no page.
   1. The interview of `export-notes-in-order` has three ready questions, one with a chart.
   2. One page opens over its session with the three questions and the chart.
   3. Later the session asks "Keep the empty cell for a missing note? (y/n)".
   4. That question is one line in the terminal with the thread's link, and no page opens.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_kind.py tests/unit/asks/test_put.py` in `tests/unit/asks/test_kind.py`, `tests/unit/asks/test_put.py`, `tests/unit/asks/world.py`, `tests/unit/asks/conftest.py`, `tests/fakes/plannotator.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_page.py tests/unit/asks/test_page_adapters.py` in `tests/unit/asks/test_page.py`, `tests/unit/asks/test_page_adapters.py`, `tests/unit/asks/world.py`, `tests/unit/asks/conftest.py`, `tests/fakes/plannotator.py`, `tests/fakes/terminal.py`
4. The owner's answer closes in the other places exactly the questions it answers, binds to the text it answered, and a second answer to the same question changes nothing:
   1. A page with the questions "Which export form, A or B?" and "Keep the empty cell? (y/n)" is open, and the same two questions are in the Inbox.
   2. He picks A on the page, leaves the second question with no answer, and sends it.
   3. The first question is withdrawn in the Inbox, and the session goes on with A; the second question stays open in the Inbox and on a page.
   4. His reply "B" to the first question in the Inbox an hour later changes nothing, and the session says in the thread that A was taken from the page.
   5. After the criteria changed, his Yes or No on the page or the message of the old text records nothing, and the session says in the thread that it answered an older text; two Yes answers to the same text record one approval.
   The same holds when he answers in the Inbox first (the page closes or keeps only the questions left) or types the answer in the terminal first (the page closes and the Inbox question is withdrawn).
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_took.py tests/unit/asks/test_criteria_answer.py` in `tests/unit/asks/test_took.py`, `tests/unit/asks/test_criteria_answer.py`, `tests/unit/asks/world.py`, `tests/unit/asks/conftest.py`, `tests/fakes/plannotator.py`
5. On the criteria page and in the Inbox one rule reads the owner's answer: Approve or Yes with no note is his yes; a note that names a criterion or the set's scope is his No, also in doubt; a note that only gives a direction is his yes and goes into `directions.md`; a closed page is neither, and the session says in one line how it read each note:
   1. Approve with no notes approves the criteria.
   2. Approve or Send Feedback with the note "criterion 2 must also cover empty rows" approves nothing: the criteria change and are asked again.
   3. Approve on the page, or Yes in the Inbox, with the note "use tomlkit for this" approves the criteria, and the note goes into `directions.md`.
   4. A closed page approves nothing, and the criteria still wait in the Inbox.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_criteria_answer.py` in `tests/unit/asks/test_criteria_answer.py`, `tests/unit/asks/world.py`, `tests/unit/asks/conftest.py`, `tests/fakes/plannotator.py`
6. A page the owner closes with no answer sends the agent back to the chat, and the agent does not open it again by itself: he closes the page of "Which export form, A or B?", the session says in the terminal that the page was closed with no answer, the question stays open in the Inbox, and no new page opens until he asks for it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_page.py` in `tests/unit/asks/test_page.py`, `tests/unit/asks/world.py`, `tests/unit/asks/conftest.py`, `tests/fakes/plannotator.py`, `tests/fakes/terminal.py`
7. The task's live session sends its own question to the Inbox, and his reply comes back into that session; Lem's server sends only for a task with no live session, and never a second copy:
   1. The live session of `export-notes-in-order` sends "Which export form, A or B?" as itself.
   2. The thread holds that one message, with no copy from the server.
   3. His reply "A" in the Inbox arrives in that session as his message.
   4. When the task has no live session, the server sends the question, and his reply wakes the task's next session.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_put.py tests/unit/asks/test_show.py tests/unit/plannotator/test_inbox.py` in `tests/unit/asks/test_put.py`, `tests/unit/asks/test_show.py`, `tests/unit/plannotator/test_inbox.py`, `tests/unit/asks/world.py`, `tests/unit/asks/conftest.py`, `tests/fakes/plannotator.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_inbox_asks.py` in `tests/unit/addons/outside/test_inbox_asks.py`, `tests/fakes/plannotator.py`
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_plannotator.py` in `tests/contract/test_plannotator.py`, `tests/contract/suites/plannotator.py`, `tests/contract/plannotator_program.py`
   - no test: step 3, his reply arriving in the live session, is Plannotator's wake through its Claude Code plugin, which no test of this repository can start; the contract case holds that the message is filed under the session that sent it.
8. A page of a task session on the Mac mini opens at the MacBook through its tailnet address, with no focus taken: the session of `export-notes-in-order` runs on `silvers-mac-mini`, its criteria page opens with `--tailscale` in an agterm overlay on the MacBook, and the session he works in on the MacBook stays selected.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_page_adapters.py tests/unit/asks/test_page.py` in `tests/unit/asks/test_page_adapters.py`, `tests/unit/asks/test_page.py`, `tests/unit/asks/world.py`, `tests/unit/asks/conftest.py`, `tests/fakes/plannotator.py`, `tests/fakes/terminal.py`
   - no test: the page from the Mac mini on the MacBook was checked once by hand on 2026-12-04 (`reports/05-the-page-at-the-mac.md` and its screenshot in the task directory); no level reaches a second machine.
9. Lem reads the owner's picks from a page of questions strictly, and an answer it cannot read is no answer: when that page's output has no "Answers to your questions" part, or names an option the question does not have, the question still waits, and the session says in the terminal what it could not read. The criteria page is read as approved, annotated or closed.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_page_read.py tests/unit/asks/test_took.py` in `tests/unit/asks/test_page_read.py`, `tests/unit/asks/test_took.py`, `tests/unit/asks/world.py`, `tests/unit/asks/conftest.py`, `tests/fakes/plannotator.py`
10. A question goes to the Inbox of this Mac whenever the Inbox runs, and stops loudly only when it does not: with the Inbox running and no tailnet address, the question goes to the Inbox and `lem doctor` warns that the phone cannot reach it; with the Inbox stopped, the session's ask exits with code 1, says that the Inbox does not run, and gives the fix of `lem doctor`; nothing falls back to another channel.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_put.py tests/unit/asks/test_show.py` in `tests/unit/asks/test_put.py`, `tests/unit/asks/test_show.py`, `tests/unit/asks/world.py`, `tests/unit/asks/conftest.py`, `tests/fakes/plannotator.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/doctor/test_plannotator.py tests/unit/addons/outside/test_inbox.py` in `tests/unit/settings/doctor/test_plannotator.py`, `tests/unit/addons/outside/test_inbox.py`, `tests/fakes/plannotator.py`
11. Lem's own question page and the board's card pages are gone, and every page Lem opens is an `annotate` page: `skills/lem-ask`, the board's card pages and the port's `setup-goal` interview and facts methods are removed with their tests, no file of Lem's skills, stages, prompts or harness names them, and the report gives the lines removed.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/cli/test_tree.py tests/unit/plannotator/test_pages.py` in `tests/unit/cli/test_tree.py`, `tests/unit/plannotator/test_pages.py`, `tests/unit/plannotator/stand_in.py`, `tests/fakes/plannotator.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_routes.py tests/unit/board/test_slice.py tests/unit/board/inputs/test_shapes.py` in `tests/unit/board/pages/test_routes.py`, `tests/unit/board/test_slice.py`, `tests/unit/board/inputs/test_shapes.py`
   - no test: no file of Lem's skills, stages, prompts or harness names them, shown by the searches of `reports/07-the-texts-say-the-new-way.md` in the task directory; the lines removed are in the report.
12. The sidebar shows a task's session as waiting while one of its pages is open: the page of `export-notes-in-order` is open, and its session's mark in agterm's sidebar says it waits until he answers or closes the page.
   - test: `.venv/bin/python -I -B tests --level hooks tests/hooks/test_stop.py` in `tests/hooks/test_stop.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_page.py` in `tests/unit/asks/test_page.py`, `tests/unit/asks/world.py`, `tests/unit/asks/conftest.py`, `tests/fakes/plannotator.py`, `tests/fakes/terminal.py`
13. The pick by time is removed in this step, and an old setting of it still loads with a word: the pick by time's code and the `heard` stamp are gone; a settings file with an `[auto_pick]` table still loads for one release, and when it sets `on = true`, `lem doctor` says that the pick by time is parked.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/test_auto_pick.py` in `tests/unit/settings/test_auto_pick.py`
   - test: `.venv/bin/python -I -B tests --level hooks tests/hooks/test_corrections.py` in `tests/hooks/test_corrections.py`

## How it works

```mermaid
flowchart TD
  A["The task's session has a question"] --> B["Lem checks its parts and writes it once as Markdown with question blocks"]
  B --> C["The task's thread in the Inbox gets it, sent as the session"]
  B --> D{"What kind of question"}
  D -->|"a yes to a guess, a typed value or the fast track's criterion"| E["One line in the terminal with the thread's link"]
  D -->|"options, a chart, the criteria or several questions"| F["One annotate page over the session, with no focus"]
  C --> G["He answers some or all questions in one place"]
  E --> G
  F --> G
  G --> H["The questions he answered close in the other places"]
  F -->|"he closes the page with no answer"| I["The agent goes on in the chat, the Inbox question stays"]
```

## The design

### One question, one record

A question of a task is an **ask**: one Markdown file with a first heading of its own and one or
more `:::question` blocks (`:::question`, `:::question-multi`, `:::question-text`), in
Plannotator's own form (`plannotator inbox --help`, "Asking the reviewer questions", 0.29.17). The
session writes the file; `lem ask put SLUG --file FILE` checks it, copies it to
`ask/QID/question.md` in the task directory, records the ask in the task's record, sends it to the
task's Inbox thread as the session, and prints the ask's id, the thread's link and its kind
(`page` or `line`). Each local picture of the file (`![alt](PATH)`, relative to the file's own
folder, as `cli/ask/images.py::attach` resolves it today, or absolute) is copied into
`ask/QID/media/`, and the stored copy names it there by its absolute path, so the Inbox message,
every page opened from the copy (`adapters/plannotator_pages.py::PageOpens.annotate` copies the
text again into a page folder of its own) and a session that comes later show the same picture
after the source is gone. A picture that is not there refuses the put with its path; the task
directory is in the project, so the Inbox shows it (`plannotator inbox --help`: a hidden folder
inside the project shows). A contract case of task 5 opens a page from a copy with an absolute
picture and finds it drawn.

The record gets a new key `asks`, beside the old ones (the two-release rule of `AGENTS.md`): each
ask holds its id, its kind, its file and the digest of its text, its questions (each with its key
in the Inbox message, its prompt, its option labels, and its state: `open`, `answered` with the
answer and where it came from, or `withdrawn`), the Inbox message id and thread id once it is
sent and who sent it (`session` with the sender's Claude Code id, from `CLAUDE_CODE_SESSION_ID`
of the shell that runs `lem ask put`, or `server`; decision 3 of the ladder), with its idempotency
key, each page it opened (its number, the keys of the questions it shows in their order, its pid,
address and file, and how it ended), the effects an answer owes while they are due, the ids of his
replies the server woke a session for and of the replies Lem handled, `dismissed` once the owner
closed a page with no answer, and, for the criteria,
the id of the wait's question and the mark of the bytes it shows (its answer is that question's,
"The criteria answer"). The old `questions` record of the `lem-ask` cards stays
readable and is no longer written.

```mermaid
stateDiagram-v2
  state "Open: in the Inbox, on a page or as a line" as O
  state "Answered, with where the answer came from" as A
  state "Withdrawn: the wait left another way" as W
  [*] --> O: "lem ask put"
  O --> A: "the first answer, on the page, in the Inbox or typed"
  O --> W: "lem ask close"
  A --> A: "a second answer changes nothing"
```

### The kind: a page or a line

Lem tells the kind from parts it checks, not from the session's word. In a file that `lem ask put
--file` takes, **a line** is a file with one block and nothing else that draws: a `:::question`
whose choices are exactly `Yes` and `No`, each a bare label with no description, the session's
guess as `Recommended:`, or one `:::question-text`; and no picture, no `mermaid` or other drawn
fence, no table. **A page** is every other file: more than one block, a choice with a description
or a picture, any choice other than a bare `Yes` and `No`, a picture or a chart. So a yes or no
with what each would cause is a page, and the session that wants a line writes the bare form
(`skills/lem/stages/interview.md`, step 2, says which of the two a question is). The criteria ask
is built by `lem ask put --criteria` ("The criteria answer"), which takes its kind from the
criteria's `Size:` line: `small`, the fast track's one criterion, is a line; `full` is a page. A
line is said in the terminal with the thread's link; a page opens with `lem ask page`.

### The page at the Mac

`lem ask page SLUG QID`, which the session runs with `run-in-background`, opens the ask's file with
the port's `annotate` (`plannotator annotate FILE --gate --json`, `PLANNOTATOR_SHARE=disabled`) in
an agterm overlay over the task's session, with no focus, marks the session as waiting, and waits
for the page's end. On a Mac that is not the owner's MacBook (a joined machine) the page starts
with `--tailscale` and the overlay opens its https address. At the end it reads the page:

- a page of questions: the part "Answers to your questions" of the feedback, by one strict reader,
  against that page's own list of keys ("One answer"); each answer names a question of that page,
  by its number and its prompt, and an option it has, or the whole page is unread and every
  question still waits, with what Lem could not read;
- the criteria page: `approved` with no feedback, `approved` or `annotated` with notes, or
  `dismissed`;
- `dismissed` on any page: the ask is marked `dismissed`, the command says that the owner closed
  the page with no answer, and `lem ask page` refuses that ask again unless the owner asks for it
  (`--again`, which the session passes only on his word).

A page ends in one of three ways, and `lem ask page` tells them apart from the record and the
tree, never from a guess:

- **Plannotator's own end**: the owner answers, approves, sends his notes or closes it inside the
  page, and the process prints its decision line (`adapters/plannotator_process.py::decision`).
- **Lem's stop after an answer elsewhere**: `lem ask took` writes the page's end as `stopped`
  into the ask before it stops the process (`adapters/plannotator_stop.py::stop`, a term to the
  group, which prints no decision). `lem ask page` reads the ask when the process ends, and a page
  marked `stopped` ends with no read of a decision, so no fault.
- **His close of agterm's overlay**: agterm's toolbar closes its own slot and leaves the process
  running. While the page runs, `lem ask page` reads the session's tree every few seconds (an
  unmeasured estimate), as the removed `app/asking/overlay_tree.py` read it, for the overlay it
  opened; when that overlay is gone, the process still runs and the ask is open, it first asks
  `adapters/plannotator_process.py::decided`: a whole decision line on disk is read as the page's
  end, his answer, as by Plannotator's own end; only with none does it write the page's end as
  `dismissed`, stop the process and end as for `dismissed` above (decision 5 of the ladder; a unit
  case: the line on disk, then the overlay gone, gives his answer). On a joined
  Mac the overlay is in the agterm of the MacBook that shows it, and the tree is read where the
  overlay was opened; task 5's hand check on the Mac mini shows where that is, and its report
  says it. When the tree cannot be read, `lem ask page` says so in the terminal and waits for the
  page's own end, with no guess of a close.

### One answer, wherever it comes from

Every answer goes through `lem ask took SLUG`, and each source names its questions by a key Lem
recorded, never by a number the caller gives:

- **From a page** (`lem ask page` calls it itself, `--page N`): each page the ask opens is
  recorded with its own number and the keys of the questions it shows, in the order its file
  shows them. Its end is read against that page's own list: `### Q1. PROMPT (line L)` is the
  first key of that page (`tests/browser/test_plannotator_page.py::PICKED_B`), and its `PROMPT`
  must be that question's prompt, or the whole page is unread (criterion 9). A page opened again
  with only the open questions is a new page with its own list, so a pick on its Q1 binds to the
  question it shows, and a late end of the first page still reads by the first page's list.
- **From the Inbox** (`--inbox REPLY_ID`, the reply's id from the wake or from `lem ask show`):
  Lem reads the thread (`read_thread`, `format: "full"`) and takes, for each message of an ask of
  this task, the state and the answer of each of its questions by `MESSAGE/KEY`, as the Inbox
  records them (`questions[]` with `key`, `state`, `answer`), not by the reply's text. So a reply
  with answers to two messages, each with a Q1, binds each answer to its own message's key. A
  question that the Inbox holds with no pick stays open. Before it records any answer, `took
  --inbox` reads the notes of every reply of his in the thread after the ask's message that Lem has
  not handled, in their order, and prints them for the session's read, which records a note that
  is a No (criterion 5) first; the ask keeps the ids of the replies it handled. So a scope note in
  reply R1 is read before a Yes in reply R2 can approve (decision 4 of the ladder).
- **Typed** (`--typed "HIS WORDS" --question KEY`): his words in the terminal, or his words in an
  Inbox reply with no pick, which the session reads as the answer to `KEY`. A reply in words to a
  question answered before (criterion 4, step 4) goes this way: it records nothing and prints the
  answer on record and where it came from, and the session says it in the thread.

`took` records the first answer of each question, with the effects that answer owes in the same
write: the withdrawal of each answered question in the Inbox by its `MESSAGE/KEY` in
`supersedes`, with an idempotency key of the ask and the answer, and the stop of a page that runs.
Then it runs each effect and marks it done. An effect that fails (the Inbox stopped between the
two) stays due in the ask, and the command exits 1 with the refusal and the answer on record. The
next `lem ask took`, also one that records nothing, `lem ask show`, and the server's look of a
task with no live session run each due effect again; the key makes a second withdrawal change
nothing (`plannotator inbox --help`, `idempotency_key`), as the server's failed withdrawal is kept
for a retry today (`addons/inbox/delivery.py`, `Delivery.withdraw`). The questions left open
stay in the Inbox, and the session opens a page with only those when it still needs them at the
Mac. A second answer to an answered question records nothing and prints the answer on record and
where it came from, so the session says it in the thread. An answer to the criteria ask is the wait's question's, not the ask's: it is recorded by
`lem criteria approve` or `lem criteria change --typed` with `--question ID` ("The criteria
answer"), and an answer to a wait that no longer stands records nothing and says that it answered
an older text.

```mermaid
flowchart TD
  A["An answer comes: page, Inbox reply or typed"] --> B{"Can Lem read it?"}
  B -->|"no"| C["Nothing is recorded, the session says what it could not read"]
  B -->|"yes"| D{"Is the question still open, and the text the one asked?"}
  D -->|"no"| E["Nothing is recorded, the session says what was taken before, and where"]
  D -->|"yes"| F["The answer is recorded with where it came from"]
  F --> G["Lem withdraws that question in the Inbox and stops the page"]
  G --> H{"Questions left?"}
  H -->|"yes"| I["They stay open in the Inbox, and on a new page when the session needs them"]
  H -->|"no"| J["The ask ends"]
```

### The criteria answer

The criteria ask is built by Lem, not from a session's file: `lem ask put SLUG --criteria` makes
the criteria Markdown that `criteria-read-well-in-inbox` makes for the Inbox, with one
`:::question` under it (Yes, No, and the box for his note). Above the criteria it carries what his
page carried before (decision 26 of the task's record): his note when they are asked again, the
one line of the personas' read or its skip, the session's part (`--above FILE`: the personas'
result and the answers that flagged a criterion, required while a read of this text doubts one),
a change's pairs and loads, and `directions.md`. It is bound to the wait's own
question, the `criterion` question of `model/criteria/waits.py` (`waits.question_of`), by that
question's id, and the ask keeps the id and the mark of the bytes it shows (`digest.shown`, the
mark that `--shown` checks). The wait's question stays the one record of his answer to the
criteria, as it is today: the ask keeps no answer of its own for it, and `lem ask show` reads the
answer there. So the first answer, its exact wait and the change of the criteria record are one
write of the task's record, by one of two commands, each with `--question ID`:

- `lem criteria approve SLUG --shown MARK --question ID`: his yes on the question and the approval
  in one write (`approve.approved`, as `yes.answered_yes` does today);
- `lem criteria change SLUG --typed --words NOTE --question ID`: his No on the question
  (`change.typed`).

Each refuses an `ID` that is not the question of the wait that stands, and prints the answer on
record for `ID` and where it came from; the session then says in the thread that he answered an
older text. An approve whose `ID` is answered Yes already prints the approval that ended that wait
and records none: the second Yes of criterion 4, step 5. The record is the guarantee; the printed
receipt says that the question was answered Yes, when and from where, and names an approval only
when the record names it exactly (`Waited.ended_by`, which the first wait of an interview does not
set), never one found by its second (decision 1 of the ladder). A new wait
(`waits.asked`, also from `--unchanged` on the same bytes) has a new question id
(`question_keys.fresh`), so a retry of the old yes repeats its receipt, and the new wait waits for
his own answer. The digest of an approval (`digest.of_texts`, with no chart and no load) is no
identity of an answer here. `lem ask took` on a criteria ask writes nothing itself: Approve or Yes
with no note runs the approve above; a note is printed for the session's read, and the session runs
one of the two commands.

Each of the two commands, when the criteria ask is open, writes in the same write as his answer
the effects that answer owes: the withdrawal of the criteria ask's Inbox question by its
`MESSAGE/KEY`, with an idempotency key of the ask and the answer, and the stop of its page while
one runs. They are due effects as in "One answer": run at once, marked done, and run again by the
next `lem ask took`, `lem ask show` and the server's look of a task with no live session while
one fails. So his answer to the criteria, given anywhere, takes the criteria's question out of the
other places (criterion 4; decision 7 of the ladder).

One rule reads both places, and the session says in one line how it read each note:

- Approve or Yes with no note is his yes.
- A note that names a criterion or the set's scope is his No, also in doubt, with Approve, Yes,
  Send Feedback, No or no pick: `--typed` with his note, then the changed criteria.
- A note that only gives a direction, with Approve or Yes (or Send Feedback, as criterion 5 reads
  it), is his yes, and the note goes into `directions.md`.
- An explicit No is never his yes: with a note that only gives a direction, his No is recorded
  with that note, the note goes into `directions.md`, and the same text waits again
  (`--unchanged`, as `change.unchanged` does today); with no note, his No is recorded with the
  words "No, with no note" and the session asks in the thread, as a `:::question-text`, what
  should change.
- A note on the attached copy of the criteria with no pick in the Inbox is read as a note: one
  that names a criterion is his No; one that only gives a direction goes into `directions.md`,
  and the question stays open, since no pick of his said Yes. The session's one line in the
  thread says that the note was kept as a direction and that the criteria still wait for his Yes
  (decision 9 of the ladder, by the experts).
- A closed page is neither.
- The fast track's one criterion is a line, and its answer takes the path of `stages/new.md`,
  "The fast track", as today (`change.changeable` refuses the fast track): his Yes approves it;
  his words of a change go into `criteria.md` and the one criterion is asked again as a new ask;
  a No with no words asks him in the thread what it should say.

### Who sends

The task's live session sends its own ask (`lem ask put`), as itself: `lem ask put` runs
`plannotator inbox call send_message -` with no `--session`, so the Inbox files it under the
session that the shell names, the Claude Code session whose Bash tool runs the command
(`plannotator inbox call --help`: "Otherwise the session this shell names"). The caller is the
sender by construction, and no id is read from `sessions.jsonl` (`addons/inbox/live.py::claude_of`
can find none for a live session). The contract case of task 3 sends from a shell that names a
session, by the variable Plannotator reads for it (its source at `v0.29.17`, which the builder
reads), and finds the message under that session (`read_thread`). His reply wakes that session
only through Plannotator's plugin of Claude Code (`plannotator inbox --help`, "Claude Code with the
Plannotator plugin"), so `lem doctor` gets a required row: the plugin `plannotator@plannotator`
enabled in Claude Code. A live session that still hears no wake reads his replies at its next
`lem ask show` (below).

`lem ask put` writes the ask, its message and its idempotency key (`lem-SLUG-QID`) into the
record before the send, as the server saves a payload before its call today
(`addons/inbox/delivery.py`, `Delivery.new`), and writes the receipt after it. The server sends
an ask only when the task has no live session and the ask has no receipt, from the ask's stored
message with the same key, so a send the Inbox took just before the session stopped is returned,
not posted twice (`plannotator inbox --help`, `idempotency_key`: "Sending again with the same key
returns the first message"); the receipt it gets goes into the ask. Whether the Inbox returns the
first message when the second send comes from another sender is checked by a contract case of
task 6. The server no longer makes a message for the hold of the
interview or of the criteria: the ask is that message, so the note "SLUG waits for the owner."
with an empty box cannot go out for them. The server's other rows (a breaker, a plan, a merge, a
blocked task, an order) keep their messages until steps 4 and 5 of the plan of 2026-12-03.

### His reply when the session that asked is gone

The asks are in the task's record, not in the server's delivery entries, so the server's look
reads them there: for each open ask of a task whose sender is not the live session (a session that
is gone, or the server), told by the sender's Claude Code id that the ask keeps against the live
session's id (`addons/inbox/live.py::claude_of`), as `addons/inbox/replies.py::gone` compares two
ids today, it reads the ask's thread after the ask's message (`read_thread`) and
wakes the live session once for each reply of his that it did not wake for (`lem: SLUG inbox`),
with the ids of those replies kept in the ask, as `Entry.woke` keeps them for the server's own
questions today (`addons/inbox/replies.py`). The woken session, and every session of the task at
its start, runs `lem ask show SLUG`: for each open ask it reads the thread after the ask's message
and prints each reply of his that no `took` recorded, by its id; the session takes each with `lem
ask took SLUG --inbox REPLY_ID` (or `--typed` for his words) before it does anything else with that
ask. `lem ask show` also runs the due effects ("One answer"), and sends each ask that has no
receipt as the session that runs it, with the ask's stored idempotency key, and records that
session as its sender: an ask a session wrote and never sent reaches the Inbox from the next live
session, and his reply comes back to it (decision 2 of the ladder; the server still sends only for
a task with no live session, criterion 7). A session at its start closes no ask
before that read: `lem ask close` is only for an ask whose wait left another way (the task was
dropped, a breaker replaced the question).

### A wait from the release before

A task can carry into this release a wait that the release before began: an open card question in
`Task.questions` (topic `card`, no answer), or a wait of the interview or the criteria with the
server's old note in the Inbox. The record keeps every old key as `BEFORE` wrote it: the
`Question` record and its fields stay, and a write of the task writes them back unchanged (the
two-release rule). `lem ask show` lists such a wait: the criteria's wait with no ask, and each open
card question with its text and options. The session asks each again as an ask (`lem ask put
--criteria`, or `lem ask put --file FILE --replaces QUESTION_ID`, which the ask keeps); the old
card question stays as `BEFORE` wrote it and is read as replaced by that ask. The server makes no
new question for the interview's or the criteria's hold, but it keeps each old one of those kinds
that is already in the Inbox until a session of the task read it, as the release before promised
(`skills/lem/harness/claude-code/ask-owner.md`, "The wake": "the server keeps that question open
and wakes the next session of the task"), and wakes the live session for a reply to it as
`addons/inbox/replies.py` does today. `lem ask show` lists each such old question with his replies
to it; the session reads his words there first and takes them as his answer to the wait they name
(the old criteria message names its wait's question by the folder of its attached copy,
`inbox/QID/criteria.md`, `model/owner/hold_question.py::asked_id`): a typed "Yes" is `lem criteria
approve --question ID`, by the same read as a typed answer. Only then does the server withdraw the
old question, and the session asks nothing again that he answered there (decision 8 of the
ladder). The server decides nothing: only the session records an answer. A test reads a record of
`BEFORE`'s form with an open card question and a criteria wait, finds each old key in the record
the new code writes, and finds both in `lem ask show`; a unit case keeps an old criteria entry of
the server until a session read it, and takes a typed "Yes" from it.

### No Inbox

`lem ask put` with no Inbox that runs exits with code 1 (`plannotator-no-inbox`, whose fix names
`lem doctor`), and nothing falls back to a page or a line alone. With the Inbox running and no
tailnet address, the ask is sent all the same, the server's own sends go too, and `lem doctor`
warns that the phone cannot reach the Inbox.

### The waiting mark

`lem ask page` marks the session as waiting (`blocked`) when the page opens, and writes a small
file of the page, under the session's agterm id, which the Stop hook reads with the standard
library alone: while that page's process runs, the hook marks the session `blocked` again after
the other hooks set it `active`. The marker goes when the page ends.

## How it holds the load

Up to 5 tasks on one Mac, each with at most one page: 5 `plannotator annotate` processes and 5
background waits, each a process that sleeps on its page's end; the server's look adds no call
for an ask a live session sent. An interview page of about 10 questions is one Markdown file of
about 10 blocks and one Inbox message; the strict reader reads one feedback text, and the
withdrawal of answered questions is one `send_message` with a `supersedes` list, not one call
for each question.

## Tasks

The first two tasks remove the old ways, so that the rest is built on clean ground and no task
keeps two ways of asking alive. A builder of a later task reads the commits of the earlier ones.
They run one after the other: tasks 1, 2, 5 and 6 all touch `src/lem/cli/ask/` or the hooks.

1. **The `lem-ask` page and the board's card pages go.** Remove `skills/lem-ask/`, the verbs of
   `src/lem/cli/ask/` (`ask`, `q`, `wait`, `close`, `demo`, `templates`, `render`) with every
   module they alone use, `src/lem/app/asking/` but what task 2 removes with the pick by time,
   `src/lem/board/ask/` and its routes in `board/app.py`, the board's card step and its links
   (`views/panel/card.py`, `views/panel/asked.py`, the `card/{page}` route, the card rows of "Waits
   for you" in `views/waits/`, the card template and its style), the card rows that
   `model/owner/open_cards.py` makes and their readers (`app/owner/cards.py`, the Inbox's
   `addons/inbox/cards.py`, `picture.py`, `card_lines.py`, the `card` field of `source.py`), and
   their tests. Move what is general and still read: `temp_pages.folder()` for `lem board --page`
   and `lem uninstall` (their own small module, or the uninstall keeps removing the old folder
   once). `board/views/ask.py` (the board's page request) and `board/views/cards.py` (the Tasks
   column's card) are no card pages and stay. The Stop hook's `stop_cards.py` goes with the pages;
   `stop_agterm.py` keeps its plain mark until task 5. The old `questions` record stays readable.
   Count the lines removed (`git diff --stat` of the task's commits).
   Criteria: 11. Files: `skills/lem-ask/`, `src/lem/cli/ask/`, `src/lem/app/asking/`,
   `src/lem/board/`, `src/lem/model/owner/`, `src/lem/app/owner/`, `src/lem/addons/inbox/`,
   `src/lem/hooks/`, `src/lem/cli/board/`, `src/lem/cli/uninstall/`, `tests/`.

2. **The pick by time, the `heard` stamp and the `setup-goal` pages go.** Remove
   `app/owner/auto_pick.py`, what is left of the pick by time in `app/asking/` (`by_time.py`,
   `watch.py`, `event_text.py`) and its callers (`app/owner/looking.py`, `app/landing/pr_events.py`'s
   rewrite of a pick's document, the `takes` lines of `model/owner/`, `addons/inbox/taken.py` and
   the `undo` or `irreversible` line of a card), `src/lem/hooks/heard.py` and its touches
   (`hooks/corrections.py`, `addons/inbox/replies.py`), and the port's `interview` and `facts`
   methods (`ports/plannotator_interview.py`, `ports/plannotator_facts.py`, their adapter parts,
   the fakes, the stand-in and the contract cases), so `PageKind` is `annotate` alone. Keep each
   record key the old release reads (`waited` of a decision, `undo` and `irreversible` of an old
   question): the two-release rule. The `[auto_pick]` table and the `[ask]` table still load for
   one release and do nothing; `lem doctor` says "the pick by time is parked" when `[auto_pick]`
   sets `on = true`. A test loads a settings file with each table.
   Criteria: 11, 13. Files: `src/lem/app/`, `src/lem/model/owner/`, `src/lem/model/landing/`,
   `src/lem/hooks/`, `src/lem/addons/inbox/`, `src/lem/ports/`, `src/lem/adapters/plannotator*`,
   `src/lem/settings/`, `src/lem/cli/doctor/`, `tests/`.

3. **An ask is written once, recorded and sent as the session.** The record's `asks` key (old
   records with no such key load; a test reads a record of `BEFORE`'s form and finds each old key
   in one the new code writes), the check of an ask's Markdown (a first heading; each block with a
   prompt; each choice question with its options and one `Recommended:`; past his yes, the parts
   of one page with all he needs to decide: the agreed outcome, a numbered case, a chart where the
   logic branches, each option with what he would see, and one of `Holds up:` or `Stopped:`), the
   kind rule (a page or a line), and `lem ask put` and `lem ask show` (with the open asks' replies
   that no `took` recorded, and the waits of the release before: "A wait from the release
   before"). The port's `Message` gets `supersedes`, `attachments` and the idempotency key; `put`
   writes the ask, its message and its key before the send and the receipt after it, and its send
   passes no `--session`, so the Inbox files it under the session the shell names ("Who sends").
   `lem doctor` gets the required row of the plugin `plannotator@plannotator` in Claude Code. With
   no Inbox that runs, `put` exits 1 with the fix of `lem doctor`; with no tailnet address it
   sends, and `lem doctor` warns. A contract case checks against the installed Plannotator that a
   message sent through the CLI from a shell that names a session is filed under that session
   (`read_thread`), the claim the interview left untested.
   Criteria: 1, 3 (the kind), 7 (steps 1 to 3), 10. Files: `src/lem/records/`, `src/lem/model/`
   (a new `asks` module), `src/lem/app/` (a new `asks` package), `src/lem/cli/ask/`,
   `src/lem/ports/plannotator_inbox.py`, `src/lem/adapters/plannotator_inbox.py`,
   `src/lem/cli/doctor/`, `tests/fakes/plannotator.py`, `tests/`.

4. **One answer, read strictly, closes exactly what it answers.** The strict reader of a page's
   "Answers to your questions" against that page's own list of keys, the read of an Inbox reply
   by `MESSAGE/KEY` from `read_thread`, `lem ask took` (`--page N`, `--inbox REPLY_ID`,
   `--typed --question KEY`), the withdrawal of answered questions by `supersedes` as an effect
   written with the answer and run again while it is due, the second answer that changes nothing and
   says where the first came from, `lem ask close` for a wait that left another way, and the
   criteria ask (`lem ask put --criteria`): its Markdown from `criteria-read-well-in-inbox`'s
   renderer with one Yes or No question, its binding to the wait's question by its id, and
   `--question ID` on `lem criteria approve` and `lem criteria change --typed`, each refused for a
   wait that no longer stands, and an approve of a question answered Yes already that prints the
   approval that ended its wait and records none. A unit case for each step of criteria 4 and 5,
   each input of the read's rule ("The criteria answer"), and one for each refusal of criterion 9.
   Criteria: 2, 4, 5, 9. Files: `src/lem/model/` (the reader, the answer rules),
   `src/lem/app/asks/`, `src/lem/cli/ask/`, `src/lem/app/criteria/approve.py`,
   `src/lem/app/criteria/typed.py`, `src/lem/cli/criteria/`, `src/lem/model/criteria/`, `tests/`.

5. **The page at the Mac.** `lem ask page`: the port's `annotate`, the overlay over the task's
   session with no focus (the overlay calls of the removed `cli/ask/overlay.py`, from git, moved
   into the agterm adapter), the waiting mark and its file, the Stop hook that reads that file
   (standard library only), the three ends of a page told apart ("The page at the Mac": the
   decision line, Lem's `stopped`, and the close of agterm's overlay read from the tree), the end
   read through `lem ask took --page N`, `dismissed` and the refusal to open it again without
   `--again`, and `--tailscale` on a joined Mac. A unit case for each of the three ends, with the
   tree and the process as fakes. The builder shows a page
   from the Mac mini on the MacBook once by hand (`ssh silvers-mac-mini`; Plannotator 0.29.17 is
   there) and says in its report what it saw, with a screenshot; a unit case holds that a joined
   Mac's page starts with `--tailscale` and that no call selects a session. A contract case opens a
   real `annotate` page, answers it through its own endpoint, and reads the end.
   Criteria: 3 (the page), 6, 8, 12. Files: `src/lem/cli/ask/`, `src/lem/app/asks/`,
   `src/lem/adapters/agterm*`, `src/lem/adapters/plannotator_page*.py`, `src/lem/hooks/stop*.py`,
   `tests/hooks/`, `tests/contract/`, `tests/`.

6. **The server sends only what no live session carries.** In `src/lem/addons/inbox/`: the waits of
   the interview's and the criteria's holds make no new message of their own (no `common()` note
   for them), and an old one of those kinds already in the Inbox is kept until a session of the
   task read it ("A wait from the release before"); an ask with no receipt and no live session goes from its stored message with its own
   idempotency key, as the server, and its receipt goes into the ask; an ask with a receipt is
   never sent again; the look reads the open asks in the tasks' records, and a reply in the thread
   of an ask whose sender is not the live session (a session that is gone, or the server) wakes
   the live session once for each reply, with the replies it woke for kept in the ask ("His reply
   when the session that asked is gone"; Astra's obstacle of the grilling); the look runs an ask's
   due effects for a task with no live session; `can_send` needs the Inbox to run, not a tailnet
   address. A unit case for criterion 1's three questions in one message and no note, one for each
   step of criterion 7, and one for a send the Inbox took before the session stopped. A contract
   case sends the same message with the same key from two senders and finds one message.
   Criteria: 1, 2, 7 (step 4), 10. Files: `src/lem/addons/inbox/`, `src/lem/model/owner/`,
   `tests/unit/addons/`.

7. **The texts say the new way.** The agents' texts: `skills/lem/SKILL.md`, the harness's
   `README.md`, `claude-code.md` and its parts `ask-owner.md` (whole again: `lem ask put`, `page`,
   `took`, `close`, the kind rule, the criteria rule of criterion 5, who sends, the reply), and
   `show-page.md`; the stages `interview.md`, `new.md`, `init.md` (onboarding has no task, no
   thread and no `sessions.jsonl`, and the owner sits at the terminal: its Jev question, a yes to
   the session's guess, stays a question in the conversation with no ask and no Inbox message, and
   only its words that name `lem-ask` change, "How Lem asks" on its hand-over page among them),
   `ladder.md` and `breaker.md` where they name a card; `prompts/session.md` (the session
   sends its own ask; `lem ask show` at the start and on a wake `lem: SLUG inbox`, and each reply
   it prints taken with `lem ask took` before anything else; `lem ask close` only for a wait that
   left another way); `skills/lem-panel/SKILL.md` and
   `skills/lem-ask-expert/SKILL.md`; `skills/lem/assets/handover.html`. No file of Lem's skills,
   stages, prompts or harness names `lem-ask`, a card page, the pick by time or `setup-goal`. The
   docs: `docs/when-lem-needs-you.md`, `docs/settings.md` (`[auto_pick]` and `[ask]` parked,
   `heard` gone), `docs/update.md`, `AGENTS.md` (the layout, the shipped skills, the home folder),
   `NOTICE`, and the backlog items that name the removed parts (each fixed by this task leaves;
   one that still holds is reworded). The rulings are not edited: they already say this step.
   Criteria: 11 (the texts). Files: `skills/`, `docs/`, `AGENTS.md`, `NOTICE`.

## Plan talk

Who argued the plan:

- the reviewer: Codex, GPT 6.2 Sol, high (its pane's status line), the seat
  `codex/gpt-6.2-sol:high` of `.lem/settings.toml`; another family than the defender;
- the defender: Claude Code, Opus 5.5, high (its pane's status line).

Seven turns, 2026-12-04, at the plan's commit e6d22e75a; repairs in 668402e3d, a0e132aff,
b86374512 and e45bfd8f2. The turns are in the task directory's `talk-turns.md`. Agreement carries
no authority: the review before the pull request reads each settled position as a claim.

The list, as the reviewer numbered it:

1. **Which write makes a criteria answer count?** A design choice, the decision "the criteria
   answer is the wait question's, and its identity is that question's id". The plan: the answer
   is the wait's `criterion` question's, written with the approval or the No in one write by
   `--question ID`; the first wait's id is `waits.question`'s, from `hold.since`
   (`model/criteria/waits.py`, `yes.py::answered_yes`, `change.py::typed`). The reviewer: the
   receipt of a second Yes has no exact link to its approval, since the first standard wait
   (`--wait interview`) sets no `Waited` (`model/task/holds.py::waiting`), and `Answer.at` is a
   whole second (`kernel/clock.py::now`) that a second approval can share. Decision 1, by the
   gate (checkable): the plan's design stands, since criterion 4, step 5 asks one approval for two
   Yes answers, which its one write holds; the printed receipt names an approval only when the
   record names it exactly.
2. **What identifies a second Yes?** Settled with 1, the same decision: the wait question's id,
   new for each wait (`question_keys.fresh`). Settled by the two, not checked by the review.
3. **How does a recorded answer finish after an Inbox failure?** A design choice, a layer over
   "the record first, then its effects" (criterion 4; `addons/inbox/delivery.py::Delivery.withdraw`).
   The plan: the effects an answer owes are written with it and run again while due. The
   reviewer: no command writes the due effects of a criteria answer, which `lem criteria approve`
   and `change --typed` record, so a session that stops after the approval leaves the Inbox
   question open. Decision 7, by the dialectic (the personas rejected the plan's design and wanted
   C or D; no break of C): the two commands write the same due withdrawal in the same write as his
   answer ("The criteria answer").
4. **Who owns the send before the receipt reaches disk?** A design choice, a layer over "the
   server sends what no live session carries" (criterion 7, step 4). The plan: the ask, its
   message and its idempotency key are written before the send, and the server's send with the
   same key returns the first message. The reviewer: an ask written and never sent, whose session
   stopped before the send, has no sender while a replacement session is live. Decision 2, by
   the gate (checkable, the ruling that writes each question in the task's Inbox thread, and
   criterion 7): `lem ask show` at a session's start sends each ask with no receipt as that
   session, with the stored key.
5. **How does a reply reach the replacement session?** A design choice, a layer over "the task
   record carries his replies after the sender goes". The plan: the server reads open asks in the
   records and wakes the live session; every session runs `lem ask show` at its start. The
   reviewer: the ask records only `session` or `server`, with no session id to compare
   (`ports/plannotator_inbox.py::Sent`, `ports/plannotator_threads.py::Author`;
   `addons/inbox/replies.py::gone` compares two ids), so a reply after the startup read is not
   told apart. Decision 3, by the gate (checkable, a probe of `CLAUDE_CODE_SESSION_ID` on
   2026-12-04): the ask keeps the sender's Claude Code id, and the server compares it with the
   live session's as `gone` does.
6. **What proves which Inbox question the owner answered?** A design choice, the decision "an
   Inbox pick is read from the Inbox's own record of each question by `MESSAGE/KEY`". The
   reviewer: that state is not bound to the reply named, so a scope note in reply R1 and a Yes
   in reply R2 can approve before the note is read. Decision 4, by the gate (checkable,
   criterion 5): the binding by `MESSAGE/KEY` stays, and before any answer is recorded the notes
   of every reply not yet handled are read in their order.
7. **What binds a reopened page to the original questions?** Settled: each page keeps its own
   ordered list of keys, and its end is read against it with the prompt checked
   (`tests/browser/test_plannotator_page.py::PICKED_B`). Settled by the two, not checked by the
   review.
8. **How does the criteria reader handle an explicit No and an existing form of note?** A design
   choice. The plan: an explicit No is never his yes; a direction-only note on the attached copy
   with no pick goes into `directions.md` and leaves the question open. The reviewer: criterion 5
   reads a direction-only note as his yes, and a different result for a note on the copy is the
   owner's. Decision 9, by the experts (Fable and Astra, two families, both A; the personas split
   B and C; the dialectic broke B on the ruling of 2026-12-02 on changed criteria): the plan's rule
   stands, and the thread's one line says that the note was kept as a direction and that the
   criteria still wait for his Yes.
9. **How does the overlay close reach the page command?** A design choice, a layer over "the page
   is an agterm overlay whose close tells the agent" (`directions.md`). The plan: three ends, the
   overlay's close read from the tree. The reviewer: the owner can send A and close the overlay
   while the process still runs, and the overlay branch marks dismissed with a decision line on
   disk (`adapters/plannotator_process.py::decided`). Decision 5, by the gate (checkable): the
   overlay branch asks `decided` first and reads a whole decision line as his answer.
10. **How does a wait from BEFORE survive the release?** A design choice. The plan: old keys kept,
    old waits listed by `lem ask show` and asked again; the server's old note withdrawn by its own
    rule. The reviewer: a Yes he gave to the old criteria message while the task had no live
    session is withdrawn unread (`addons/inbox/replies.py::replies` needs a live session).
    Decision 8, by the dialectic (the developer persona wanted C; no break of C): the server keeps
    each old note of those kinds until a session of the task read it, and that session takes his
    typed answer there.
11. **How does the live-session send prove it can receive a reply?** A design choice, the decision
    "a session's send names no session of Lem's reading". The plan: no `--session`, a required row
    of `lem doctor` for the plugin. The reviewer: a session older than the plugin hears no wake
    (`plannotator inbox --help`: a connection takes effect in the next session), and its next
    `lem ask show` needs a turn. Decision 6, by the gate (checkable): the plan's design stands,
    since the plan before the talk wakes no such session either and fails where `claude_of` finds
    no id.
12. **Where does the onboarding question live?** Settled: in the onboarding's conversation, with no
    ask (`skills/lem/stages/init.md`). Settled by the two, not checked by the review.
13. **What in the file fixes the page or line choice?** Settled: a bare `Yes` and `No` or one
    `:::question-text` is a line; the criteria ask's kind comes from `Size:`
    (`skills/lem/stages/interview.md`, step 2). Settled by the two, not checked by the review.
14. **Which file supplies a local picture after the copy?** Settled: pictures copied into
    `ask/QID/media/` and named by absolute path (`cli/ask/images.py::attach`,
    `adapters/plannotator_pages.py::PageOpens.annotate`). Settled by the two, not checked by the
    review.
15. **Which old rows should the tailnet change reach?** Settled by the refutation:
    `docs/rulings/rulings.md`, "The Plannotator Inbox is the way from his phone, over his tailnet
    or Cloudflare Access", and "one that waits for him shows it by its mark in the sidebar and his
    Inbox". Settled by the two, not checked by the review.

The mechanisms the repairs added:

- the due effects of an answer (question 3): a layer over "the record first, then its effects",
  cited by criterion 4 and `addons/inbox/delivery.py`; held, a design choice;
- the idempotency key written before the send (question 4): a layer over "the server sends what no
  live session carries", cited by criterion 7, step 4; held, a design choice;
- the server's read of open asks and the woken replies kept in the ask (question 5): a layer over
  "the task record carries his replies"; held, a design choice;
- each page's own list of keys (question 7): a layer over "a reopened page shows only the open
  questions", cited by criterion 4, step 3; the reviewer: closed, layer;
- the read of agterm's tree for the overlay's close (question 9): a layer over the owner's
  direction that the page is an agterm overlay whose close tells the agent; held, a design choice;
- the required `lem doctor` row of the plugin `plannotator@plannotator` (question 11): with the
  changed decision on the sender; held, a design choice;
- the copy of pictures into `ask/QID/media/` (question 14): a layer over "the ask's file is copied
  into the task directory", cited by criterion 7, step 4; the reviewer: closed, layer.

Raised, not argued: "No Inbox" has `lem doctor` warn that the phone cannot reach an Inbox with
Cloudflare Access and no tailnet address (a tailnet address is not the only way, by the ruling of
question 15); place: "No Inbox" and `src/lem/cli/doctor/`.

No addition was refused as unpriced.

What changed in the plan, by question and by task:

- 1, 2, 8 (668402e3d): "The criteria answer" rewritten (the wait question's id, `--question ID`
  on `lem criteria approve` and `change --typed`, the rule for each note); "One question, one
  record", "One answer", task 4 and the decision on the second yes follow it.
- 3, 6, 7 (a0e132aff): "One answer" rewritten (the page's own list, the Inbox read by
  `MESSAGE/KEY`, typed words, the due effects); "The page at the Mac", task 4 and the decision on
  the Inbox read follow it.
- 4, 5, 10, 11 (b86374512): "Who sends" rewritten; new parts "His reply when the session that
  asked is gone" and "A wait from the release before"; tasks 3, 6 and 7 and two decisions follow.
- 9, 12, 13, 14 (e45bfd8f2): "The kind" rewritten; the three ends in "The page at the Mac"; the
  pictures in "One question, one record"; tasks 5 and 7 follow.

## Decisions of the plan

- **The old ways go first (tasks 1 and 2), the new way after.** The answer it assumes: a branch
  ships nothing before its merge, so a branch with no way to ask between task 2 and task 5 harms
  nobody, and no builder keeps two `lem ask` trees alive. It rests on `lem ask`'s verbs `ask` and
  `close`, which the new tree needs for itself.
- **Lem tells a page from a line, not the session.** Criterion 3 is a rule on the question's form;
  the file shows that form, so Lem checks it by construction.
- **An Inbox pick is read by Lem from the Inbox's own record of each question, not by the
  session and not from the reply's text.** `read_thread` gives each question's `key`, `state` and
  `answer` by message, so a pick binds to its `MESSAGE/KEY` by construction, also when one reply
  answers two messages that each have a Q1 (the talk's question 6). A page has no such record, so
  its feedback is read by the strict reader against the page's own list (criterion 9). His words
  with no pick, and a note on the criteria, are the session's read, as criterion 5 says.
- **The server sends with no tailnet address too.** Criterion 10 says a question goes to the Inbox
  whenever it runs; the server's other rows are questions too, and a second rule for them would
  bend the same criterion.
- **The `[ask]` table loads and does nothing, as `[auto_pick]` does.** Only `cli/ask/preferences.py`
  and `waiting.py` read it, and they go; a file that has it must still load (the two-release rule).
- **A session's send names no session of Lem's reading: the Inbox files it under the session the
  shell names.** `plannotator inbox call --help` says that a call with no `--session` is the
  session this shell names, so the sender is the caller by construction, and a live session whose
  `sessions.jsonl` gives no Claude Code id (`addons/inbox/live.py::claude_of`) still sends as
  itself (the talk's questions 4 and 11).
- **An ask is written with its idempotency key before its send.** The server's send of an ask with
  no receipt uses the same key, so a send the Inbox took just before the session stopped comes
  back as the first message, not as a second copy (the talk's question 4).
- **The criteria's answer is the wait's question's, and its identity is that question's id.**
  The wait's `criterion` question already records the first answer of a wait, with a new id for
  each new wait (`model/criteria/waits.py`, `question_keys.fresh`), so the ask keeps no answer of
  its own for the criteria: one write records his answer, its exact wait and the change of the
  criteria record. A second Yes to the same question prints the approval that ended its wait and
  records none (Astra's obstacle at `tests/unit/criteria/test_approve.py:93-100`; the talk's
  questions 1 and 2).

## What it will not verify

- His reply in the Inbox on his phone arriving in the live session (criterion 7, step 3) is a
  Plannotator wake, which no test of this repository can start; the contract case checks that the
  message is filed under the session, and the landing's first real task checks the rest.
- The page on the Mac mini (criterion 8) is checked once by hand by the builder of task 5, not by
  a test that runs on every landing: no level reaches a second machine.
- The note on the criteria read as a direction or as his No (criterion 5) is the session's
  judgment; a test holds what Lem does with each reading, not the reading.
