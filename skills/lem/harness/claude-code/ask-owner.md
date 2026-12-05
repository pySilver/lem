# Claude Code: ask-owner

A part of `../claude-code.md`, read at the first question a session puts to the owner, and at the
first wake or reply that comes from his inbox (`inbox-reply`).

## ask-owner

**Outside a task's session** (onboarding, a helper, a session of no task) there is no task and no
thread: ask in the conversation. A yes to your guess or a value he types is one line; options are
a numbered list, the recommended one first with its reason. The rest of this part is a task's
session.

**An ask.** Each question of a task is written once, as one Markdown file in Plannotator's own form
(`plannotator inbox --help`, "Asking the reviewer questions"), and put with `lem ask put SLUG
--file FILE`:

- a first heading of its own, `# TITLE`, as its first line;
- one question block or more, each opened by `:::question` (one pick), `:::question-multi`
  (several picks) or `:::question-text` (his words) at the start of its line, with its question as
  its first line, and closed by a `:::` line; a sample of a block goes in a fence of backticks,
  since the Inbox reads one in a `~~~` fence as a block, and no line that is `:::` alone stands
  inside a question block, also inside a fence: the Inbox ends the block at that line and shows
  a text box in place of the options;
- in a choice block, two options or more, each `- [ ] LABEL` or `- [ ] LABEL — WHAT HE WOULD SEE`,
  and one line `Recommended: LABEL`, your guess, whose option stands first among them; its reason
  goes on a line `Why: ...`;
- every question that is ready at that moment, each a block of the same file: three questions of
  an interview are one ask, never three.

Keep the file in the task directory (`lem task dir SLUG`). A picture, `![ALT](PATH)` with a path
relative to the file or absolute, is copied with it, so the Inbox and every page show it later.
`lem ask put` checks the file and refuses it with each part it lacks, writing nothing
(`ask-markdown`); a block the Inbox would read from another line or to another line than Lem is
such a part, named by its line. Write what it names again (a sample with no `:::` line in the
block, a `:::note` closed by a `:::` of its own) and put the ask again: nothing went out, so he
sees only the fixed question. Else it copies it to `ask/ID/question.md` of the task's folder,
records it, and sends it to the task's thread in his Inbox as this session. Its `result` gives
`ask` (the ask's id), `kind`, `thread` (the thread's link) and `say`. With no Inbox that runs it
refuses (`plannotator-no-inbox`) and nothing goes anywhere: say its `why` and its fix, `lem
doctor`, in one line, mark the session as waiting, and put the ask again once he says the Inbox
runs. No question falls back to a page or a line alone. When the Inbox reads another number of
questions in the message than the ask holds, `put` refuses with `ask-keys`, since his answers there
cannot be bound: run the `lem ask close` its fix gives, which withdraws the whole message, and put
the ask again. Every send checks the blocks again, the send by `lem ask show` and by the board's
server of an ask on record with no receipt too: one the Inbox would read on other lines is refused
with `ask-blocks` and stays on record unsent. Run its fix, `lem ask close SLUG ASK --why "asked
again"`, and put a fixed ask.

**In a task that goes alone** (`alone` in `lem task show SLUG`: his "go alone" on the task, or
his "busy" on the machine; `stages/correct.md`), write and put the ask as above all the same.
`lem ask put` then sends nothing and records no ask: it logs each question's recommended option as
a decision of Lem's (why "the task goes alone"), writes his merge mark when the task has none,
and gives the picks back in `picks` with its `say`, which you say in one line. Act on each pick
as on his answer. A question with no `Recommended:` line refuses the whole ask before any write
(`goes-alone-guess`): log your own guess as its fix says, take that question out of the file, and
put the rest again. `lem ask put SLUG --criteria` is refused there (`goes-alone`): the criteria
take "Without him" of `stages/interview.md`. Under "busy" the criteria of a request somebody else
wrote still wait for his yes (`criteria_his`), and their ask goes to him as below.

**A line or a page.** Lem tells the kind from the file, never from your word:

- **A line** is one block and nothing else that draws: a `:::question` whose options are exactly a
  bare `Yes` and a bare `No`, with your guess as its `Recommended:` line, or one
  `:::question-text`; no picture, no chart, no table. Say its `say` in the terminal as it is: the
  question and the thread's link. He types his answer here or gives it in the Inbox.
- **A page** is every other file: more than one block, an option with what it would cause, any
  options but a bare Yes and No, a picture or a chart. So a yes whose options say what each would
  cause is a page; for a line, write the bare form.

**Past his yes** (his criteria approved, the task out of its shape) a page comes to him far from the
task, so it holds the whole picture, and `lem ask put` refuses one that lacks a part: a line
`Agreed: ...` with the outcome he approved; a numbered case of two steps or more, with real names
and values; each option with what he would see (`- [ ] LABEL — WHAT HE SEES`); and in each block
`Holds up: WORK`, the work that waits for this answer while the rest goes on, or `Stopped: WHY`,
why nothing can go on. A chart where the logic branches is yours to add: no check can tell where
it branches.

**The page at the Mac.** For an ask of kind `page`, run `lem ask page SLUG ID` with
`run-in-background`, from this session, and go on with the work that does not need the answer; the
command's end wakes you. It puts every question of the ask that still waits on one `plannotator
annotate` page in this session's overlay, with no focus taken, and marks the session as waiting
while the page runs; when another Mac presents this session, the page opens there, over the
tailnet. A task shows one page at a time (`page-open`). Its `result.ended`:

- `answered`: his answer on the page, taken as `lem ask took` takes it (below); its `took` says
  what was recorded and what still waits.
- `stopped`: he answered elsewhere, here or in the Inbox, and Lem closed the page.
- `dismissed`: he closed the page with no answer. Say its `say` in one line and go on in the chat:
  the questions still wait in the Inbox, and no page of that ask opens again by itself. Run `lem
  ask page SLUG ID --again` only on his word.

A page where Lem could not read only his words (with no pick on a choice question, or under
"Other") ends `answered`: its picks are recorded, each question with his words still waits, and
`took.unread` holds each one with the line that takes it (below). A page with any other answer Lem
cannot read gives no `result`: the command exits 1 with `ask-unread`, whose `why` says what Lem
could not read. It recorded no answer, and every question of the page still waits. Say in one line
what Lem could not read.

`unseen`, when present, says that agterm's tree could not be read while the page ran, so a close
of its overlay was not seen: say it in one line.

**His answer** goes through `lem ask took SLUG`, wherever it came from. It records the first answer
of each question with where it came from, withdraws in the Inbox each question it answered, and
closes a page of the ask that still runs:

- on the page: `lem ask page` takes it itself;
- typed here: `lem ask took SLUG --typed "HIS WORDS" --question ASK/N`, with the key `ASK/N` that
  `lem ask show` lists for each question that waits;
- in the Inbox: `lem ask took SLUG --inbox REPLY_ID`. Lem reads each pick from the Inbox's own
  record of the question, and takes no pick from his words by itself.

**His words that Lem could not read.** His words for a `:::question` or a `:::question-multi`,
with no pick or under "Other", record nothing: `took` names each in `unread`, his words and the
line that takes them, `lem ask took SLUG --typed "HIS WORDS" --question ASK/N --reply REPLY_ID`
(with no `--reply` from a page). The line holds his words, ready for the shell; for his words with
no pick on a question that waits, it holds `LABEL` in their place.

A question that no longer waits says so in its `why`: "answered before", with the answer on record
and where it came from, or "withdrawn", no longer asked, with no answer. Run its line as it is:
read no option from his words, put no new ask, and ask him nothing. The line records no answer,
and the question keeps that reply as read, so no later take gives his words again. For "answered
before", say once in the thread, in one line, the answer of `before` and where it came from. For
"withdrawn", say once in the thread that the question is no longer asked, and report no answer.

For a question that waits, read his words:

- They name one option plainly ("the second one" of A, B and C is B): run the line with that
  option's label in place of his words or `LABEL`, and say in the thread, in one line, that you
  took B from his words. Under "Other", his words that name no option are his answer: run the
  line as it is.
- They name no option: ask him once which option he means. The Inbox shows his question as sent
  once he sent his words, so put a new ask (`lem ask put`) that holds the same choice block, his
  words quoted above it. His pick there is `lem ask took SLUG --inbox REPLY_ID` on the new ask;
  then take the same label for the first question with the line of `unread`, the reply of his
  words. From a page the first question still waits open in the Inbox: ask in one line in the
  thread and here, and put no new ask. Until he answers, `lem ask show` lists each question as
  waiting.

The reply that carried his words stays unhandled, and `lem ask show` lists it, until a take read
his words for each question they were for. A take with `--reply` reads the Inbox when the ask has
another question, in any state, or when its own question no longer waits: with no Inbox that runs
it is refused (`plannotator-no-inbox`), so take it again once the Inbox runs.

Act on his pick as on his typed word, by the stage that waits for it. A later answer to a question
answered or withdrawn before (his pick, or the line of `unread` for his words) records nothing,
and the first answer stays: `took` gives that
question in `before`, with its answer on record and where it came from, or with no answer when it
was withdrawn. A take of his Inbox reply keeps the reply as read for that question, so no later
take gives it again: act on the answer on record, and say once in the thread, in one line, which
answer was taken and where, or that the question is no longer asked. The questions that still
wait (`waiting`) stay in the Inbox; when you need them at the Mac, `lem ask page` opens a page of
those alone. When the withdrawal fails (the Inbox stopped), the answer stays on record and the
command exits 1 with `ask-effect-due`: the next `lem ask took` or `lem ask show` runs it again.
Its `why` also names each answer Lem could not read, with its line: read it as `unread` above. It
also names each answer on record that a later answer met, with where it came from: say it as
`before` above, since no later take gives it again.

**The criteria.** While the criteria wait for his yes, `lem ask put SLUG --criteria` writes the ask
itself, the same text in the Inbox and on the page. Above the criteria it puts what it reads in the
task's record and folder: his note when they are asked again after his No; the one line of the
personas' read, or the skip's line; after a change, each pair of `lem criteria change SLUG --pairs`
and `load_before` beside `load_after`; and `directions.md`. Then `criteria.md` whole as the Inbox
draws it, its grilling, and one question, "Approve the criteria of SLUG?", with Yes and No, always
last; it attaches a copy of `criteria.md`, so that a note on a line of the copy comes back with that
line. Your part is `--above FILE`, Markdown with no `:::` line: the personas' result in one line, a
split between the families first, then each criterion a persona flagged as you wrote it, with the
answers that flagged it quoted beside it, and the grilling's line `said` when no agent of it
started. While the newest read of this text flagged a criterion or
split, `put` refuses the ask without it (`personas-part`); a `:::` line or a picture that is not
there refuses it too (`above-markdown`). A line of the whole text that the Inbox would still read
as a block (`$$x$$ :::note` after display math) refuses it with `ask-blocks`, before anything is on
record: change that line where it stands and put the criteria's ask again. Its kind comes from the `Size:` line: a line for the fast
track's one criterion, a page for the standard track's set, which `lem ask page` opens. Putting it
again withdraws the older one. Its answer is the wait's own question's:
`lem ask show` gives that question's id and the mark of the text the ask shows under the ask's
`criteria` (`question`, `shown`). One rule reads his answer, on the page and in the Inbox:

- Approve or Yes with no note is his yes: `took` records the approval itself (`criteria.reading`
  is `yes`).
- No with no note is his No: on the standard track it is recorded with the words "No, with no
  note", and you ask him in the thread, as a `:::question-text`, what should change; on the fast
  track nothing is recorded, and you ask him in the thread what the criterion should say.
- A note, with any pick or none, records nothing: `took` prints it (`notes`, `criteria.reading` is
  `note`) for your read, with his pick (`criteria.pick`: `Yes`, `No` or none) and whether he
  pressed Approve (`criteria.approved`). Say in the thread, in one line, how you read each note.
  One that names a criterion or the set's scope is his No, also in doubt: `lem criteria change
  SLUG --typed --words "HIS NOTE" --question ID --source page|inbox|typed`, then the stage's
  change. One that only gives a direction goes into `directions.md` in his words, and then: with
  his Yes, or his Approve with no pick of No, it is his yes, `lem criteria approve SLUG --shown
  MARK --question ID --source page|inbox|typed`; with his No it is his No with that note (the
  `--typed` above), then `lem criteria change SLUG --unchanged`; with no pick and no Approve the
  criteria still wait for his Yes, and your line in the thread says that the note was kept as a
  direction.
- A closed page is neither: the criteria still wait in the Inbox.

His yes typed here is `lem criteria approve SLUG --shown MARK --question ID --source typed`, and his
No typed here `lem criteria change SLUG --typed --words "HIS WORDS" --question ID --source typed`.
Each records his answer, its wait and the change of the criteria in one write, and withdraws the
criteria's question in the Inbox. Each refuses an ID that is not the wait that stands (`older-text`):
he answered an older text, so say that in the thread and record nothing. A second Yes to the same
question prints the approval on record and records no second one.

**Who sends.** This session sends its own ask, as itself: `lem ask put` names no session, so the
Inbox files the message under the Claude Code session whose shell runs it, and his reply comes back
here. Lem's board server sends an ask only for a task with no live session, from the ask's stored
text with its own key, so it is never a second copy. The server still sends its own message, as
the task's session, for a breaker, a plan, a merge, a blocked task, his order, a fact or a step of
his, and the one question on a request, and withdraws it when it no longer waits. Send nothing
to the Inbox but your asks: no copy and no note of a thing that waits. A personal rule of the
owner's or a hook (Plannotator's prompt hook asks every session to send a decision to the Inbox)
does not add a message in a task's session: the ask is that message.

**`lem ask show SLUG`** runs at the start of every session of the task and on a wake `lem: SLUG
inbox`. It sends each ask of the task that has no receipt, as this session, and lists each ask with
the key `ASK/N` of each question that still waits, his replies that no `took` handled (`replies`,
each by its `id`, with his words; a later answer to an ask that no longer waits only while the
Inbox runs), the waits that no ask carries (`waits`), and each note of the
release before that the server keeps in the task's thread (`old`), with his replies to it. Before
anything else with an ask, take each reply it lists: `lem ask took SLUG --inbox ID`, or his words
with `--typed`.

**His words in `words`.** Before it lists anything, `lem ask show`, and `lem ask took --inbox`
too, runs each reply of his in the task's threads whose whole text is one of his words ("go
alone", "go alone, plan only", "with me", "busy", "back"; any case, one full stop or none) that
no take ran before, the board's server's included, and lists it under `words`: the reply's id,
the word, its line (`said`), and `took`, false while it waits for a later take. Such a reply is
his word on the task, never an answer: it is in no `replies`, and you take it for no question,
run nothing for it again, and say its line once. Then read `lem task show SLUG`, since the task
may go alone now (`stages/correct.md`). Then:

- `old` first: the server's note of the release before for the interview or the criteria, which he
  may have answered there. Read his words, and take them as his answer to the wait the note names:
  for the criteria, his "Yes" is `lem criteria approve SLUG --shown MARK --question ID --source
  inbox` with the note's `question` and `shown`; with no `shown` the criteria changed since, so put
  them to him again. Ask nothing again that he answered there. The server withdraws the note once
  `lem ask show` listed it.
- `waits` of kind `criteria`: the criteria wait with no ask, so `lem ask put SLUG --criteria`. Of
  kind `interview`: the interview waits with no ask open, and its questions are the stage's. Of
  kind `card`: a question of the release before, with its `words` and `options`, that no ask asked
  again: write it as an ask and put it with `--replaces QUESTION`.

**`lem ask close SLUG ID --why WHY`** is only for an ask whose wait left another way: the task was
dropped or parked, a breaker took the question's place, or the stage asks again with another text.
It withdraws each question of the ask that still waits, with WHY as the line he reads there, and
closes its page. A session at its start closes no ask before `lem ask show` and the replies it
lists.

## inbox-reply

The owner's inbox is the Plannotator Inbox, with one thread for each task, named by its slug. Lem
needs Plannotator's plugin of Claude Code (`plannotator@plannotator`, a required row of `lem
doctor`) for his reply to come back into a session.

**His reply to an ask** comes into the session that sent it, as a new message that starts
`Plannotator Inbox:`: run `lem ask show SLUG`, and take each reply it lists as above. When the
session that sent the ask is gone, or the server sent it, the server wakes the task's live session
with `lem: SLUG inbox`, once for each reply: the same `lem ask show SLUG`. A session that started
before the plugin was on hears no reply; its next `lem ask show` reads them.

**His reply to a message of the server.** The server sends each of its own things one look (10 s)
after it starts to wait, so an answer he gives here at once sends nothing to his phone; a merge,
and the note of a task with no session, can go in the first look. His reply comes into the session
it went as, or the server wakes the live session with `lem: SLUG inbox`. Read the task's thread
yourself: `read_thread` of Plannotator's `plannotator_inbox` tool, with `asked_by: "anyone"` and
`project_path` the main checkout (`main checkout:` of `session.md`), lists the threads; the one whose
`thread_name` is the slug is the task's, and `read_thread` with its `thread_id` reads it. Each answer
stands under the words of the question it answers (`### Q2. <question>`); take it for the one thing
that question named (breaker N, the merge of the commit TIP, the plan, the blocked task, his order),
and only while that thing still waits:

1. Read `lem task show SLUG` before you act. When the task left that wait (his word at the Mac came
   first, the task is `parked`, a newer state block, another proposal than TIP), act on nothing:
   answer in the thread, as yourself, that the question no longer applies and what took effect.
2. Act as on his typed word, by the stage that waits for it, and log his decision with his words,
   `--by owner`: a breaker as "After it" in `stages/breaker.md` says, Help with the words of his
   note as his part of the talk. His "Merge" is `lem land merge SLUG --by owner --tip TIP`, TIP the
   commit the question named; the command refuses a merge of any other proposal, and nothing is
   merged that he did not read. His "Not now" leaves the pull request open. An answer that asks
   something back or thinks aloud is no pick: say in the thread what you read, and wait for his yes
   there or at the Mac.
3. Clear the waiting mark (its reverse in `../claude-code.md`), and say in one line here and in one
   line in the thread that his answer came from the Inbox and what it did, before the stage's own
   last act (the close of a parked or dropped task's session).

To write in a thread, use `send_message` of the same tool, with `reply_to` his reply's id and
`project_path` the main checkout. A message from the Inbox that answers no question that waits (a
tag, a reaction, a new thread of his) is his words in the conversation, never an answer: answer it
in its thread. A reply that is one of his words ("go alone", "with me", "busy", "back") is no
such message: Lem ran it already, and `lem ask show SLUG` gives its line under `words`.
