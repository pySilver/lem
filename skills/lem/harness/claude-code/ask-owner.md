<!-- lem: old form -->
# Claude Code: ask-owner

A part of `../claude-code.md`, read at the first question a session puts to the owner, and at the
first wake or reply that comes from his inbox (`inbox-reply`).

## ask-owner

`lem-ask`, Lem's own page, for every question that asks the owner to choose or to approve: each
option with what the owner would see and what it costs. Lem opens the page each time it asks; the
owner types nothing for it. It is a part of Lem, not a tool of the machine: the machine check has
no row for it, and no page for the owner lists it as one. Its command is `lem ask`,
a name of Lem's command `lem`. If `result.outcome` is `no-agterm`, ask in the conversation as a numbered list with the
recommended option first.

The question itself has one form whatever shows it: one concrete case, the options with what the
owner would see for each, the recommended one with its reason, and the shortest way to answer.
Three kinds of question stay in the terminal under every value: a value the owner types (a name,
a path, a number), a bare go-ahead on a step just described, and a fixed, trivial choice that
needs no context. The owner's global instructions say how a question is told; they outrank this
file.

**A question after his yes** to the criteria is a card, never a line in the session: one page
with the whole picture, given as the parts that "A question after the owner's yes" in `lem-ask`'s
`SKILL.md` names (`agreed`, `case`, `chart`, the options with their ends and one recommended with
its reason, one of `holds` and `stopped`, `stakes`, one of `undo` and `irreversible`). Lem builds
the page and the Inbox's text from them.

**Say what the next step does, first.** Each card past his yes says, in one line, exactly one of
two things about the step the task takes next on the recommended option: `undo`, how a later "no"
of his undoes it, or `irreversible`, what it destroys while the build runs (it drops data,
rewrites shared history, touches production, spends money, sends something to a person). What a
merge would cause later is not "while the build runs" (his words of 2026-12-01: "destructive
during the plan execution"). By his settings Lem may take the recommended option of a card with
`undo` when he does not answer; a card with `irreversible` waits for him whatever they say.

`lem ask` refuses a card of such a task that lacks a part (`ask-picture`); write the part in
the spec file and put the card up again with `lem ask ask SPEC`. A line stays for a value he
types and for his "go on" to a blocked task. The interview and the criteria page keep their form.

What waits for him reaches his inbox through the board's server, which is its one sender
(`inbox-reply`, below). A session sends no question there itself: one that is
not a thing of "Waits for you" (`lem waiting --task SLUG`) waits for him in the session.

**A card in a task's session** waits for his answer, and the session goes on meanwhile: run `lem ask ask SPEC --timeout 86400` with the Bash tool's `run_in_background`, and
without `--follow`, so that the card takes no focus. The session goes on with the work that the
card's `holds` leaves out (`prompts/session.md`, "While the owner is needed"); when nothing is left
that does not need the answer, its turn ends while the card is up, so a wake-up reaches it (the
mailbox hook hands mail over between two turns, "A wake-up" in `task-session.md`), and the end of
the command wakes it with the answer. For `result.outcome: "pending"`, run `lem ask wait PAGEID`
with `--timeout 86400` the same way: the wait's own limit is 570 s, and only a waiting command
takes a pick by time. A `notice` in the result is said in one line: a question it names must be asked
again.
The outcome `dismissed` means the owner closed the card. If the outcome is `chat`, or the
answer has `text` and no selection on a choice question, answer the owner in the session's
conversation and put up the same spec again. Each session can show one card. The outcome
`busy` names the page when that session already shows one of its question pages.

The card is on the board too: its row in "Waits for you" opens the same page to read, on the Mac
or the phone, and it takes no pick there. He answers here, or in his inbox ("A card in the inbox"
below). The result's `from` says where the answer came from; `board` is an answer that the board of
Lem 0.4.6 took before this release, with `via` (`local` or `door`), `device` (`phone` or
`computer`) and a `said` line. Say the `said` line in the session as it is, one line: which answer
was taken and from where. Then act on his pick as on his typed word, log his decision `--by owner`
with the note (the answer's `text`) as `--words`, and the card's `pageID`, `from`, `via` and
`device` in `--why` ("his pick on the board, card PAGEID, via door, from the phone"), and go on.
The outcomes `closed` and `dismissed` end the card.

**A pick by time.** With his `[auto_pick]` on, the card's own command (`lem ask ask` or `lem ask
wait`, running) takes the recommended option of a card with `undo` past his yes, when the card
waited his minutes and he was quiet as long: no message of his and no input in agterm. It then
ends with it: `from` is `lem`, with a `said` line and `event`, the name of the event's document,
which Lem wrote in the task's folder (`lem task dir SLUG`) with what was asked and what Lem took.
Say the `said` line in the session, one line, and go on as on his pick: Lem logged the decision
itself, so log none. Write the document's two parts, in place of each line that holds `<!-- lem:
write this part -->`: what was built on the option, and what a change to each other option would
cost now, in plain words for a reader who does not read code. Keep them true until `lem land
propose`, which refuses the task while one still holds that mark, and writes the file again with
Lem's facts when it is not there. The pull request is then not green and his to merge; its text
holds the document, and his merge's message in his inbox attaches it. A word of his that names
this question, before the pick or after it, at the Mac or in his inbox, is his answer, and it
rules over the pick: log it `--by owner` as his answer, follow it, put right what the pick made
wrong, and write that into the document's "What was built on it". The pick's decision stays on
record, so the merge stays his. His ruling
on the event is a talk in the session: his merge, changes he names, a drop and a new request for
another option, or a drop.

## inbox-reply

The owner's inbox is the Plannotator Inbox. The board's server sends each thing of "Waits for you"
there once, in the thread named by the task's slug, as the
task's newest Claude Code session (`plannotator inbox call --session claude-code:ID`,
`inbox.py`), and withdraws its question as the same session when the thing leaves the list. It
sends most things one look (10 s) after they start to wait, so that an answer he gives here at
once sends nothing to his phone; a merge, and the note of a task with no session, can go in the
first look. Plannotator brings his
reply back into the session the message went as ("Where replies go" in `plannotator inbox --help`,
read 2026-11-22). With no Inbox on the machine, or one with no tailnet address, nothing goes there,
and what waits stays in the session and on the board. To write in a thread, use Plannotator's
`plannotator_inbox` tool, `send_message` with `reply_to` his reply's id and `project_path` the main
checkout (`main checkout:` of `session.md`), as the server sends.

**The server is the one sender.** Send nothing to the Inbox for a thing that waits for him: no
question, no copy and no note, before the server's first look as after it. This holds also when a
personal rule of the owner's or a hook asks a session to use the Inbox while he is away: his own
rule names the Inbox for that case, and Plannotator's prompt hook asks every session to send a
decision there. In a task's session Lem's rule holds over such a rule, as "Only the skills a stage
names" in `SKILL.md` holds over one, so that each thing reaches the Inbox once. A session writes in
a thread only to answer a reply of his, as below.

**The wake.** The server wakes the session with `lem: SLUG inbox` after his reply came in a thread
whose session no longer runs the task, so Plannotator did not bring it here; when no session runs
then, the server keeps that question open and wakes the next session of the task. Read the task's
thread yourself: `read_thread` with `asked_by: "anyone"` and `project_path` the main checkout
lists the threads, the one whose `thread_name` is the slug is the task's, and `read_thread` with
its `thread_id` reads it. A reply of his answers the questions it quotes, taken as below.
Put up no card for a thing the inbox already asks (a breaker, a plan, a merge, a blocked task, an
order of his, the yes/no rows): it stays one line and the waiting mark here.

**A card in the inbox.** A card that asks one question also goes to his inbox as that question,
as every other thing: in the page's words, or, after his yes, as the text Lem builds from the
card's parts; one whose words would not stay one question goes as a note that sends him here. His reply comes here as below. First read his pick against the card's
options: the inbox may cut a label at a dash between spaces, and lets him pick more or fewer
options than the card takes. When his words name no one option, or not as many as the card
takes (two options of one label, his own words, a question back), answer him in the thread and
leave the card up. Else close the card (`lem ask close PAGEID`); its result decides. With
`answered` and `from` other than `lem` (his pick on the page here came first), that answer stands:
act on it as "A card in a task's session" says, and say in one line in the thread that it was
taken and his reply was not. With `from: lem`, a pick by time came first, and his reply is his
answer all the same: follow it as "A pick by time" says. With `closed`, his reply is the answer: say in one line which answer was taken and
that it came from the inbox, and act on his pick as on his typed word, logged `--by owner` with
his words as `--words` and the reply's id in `--why`. With `dismissed` or `gone`, the card no
longer waits: his reply is words to answer in the thread.

**His reply** arrives as a new message that starts `Plannotator Inbox:`, with his words and
"Answers to your questions", where each answer stands under the words of the question it answers
(`### Q2. <question>`). One thread holds every question of the task (a criteria hold and a card
can both be in it), so take each answer for the question its words name, never for "the newest
question". It is his answer, as if he typed it in the session, to the one thing that question
named (breaker N, the merge of the commit TIP, the plan, the blocked task, his order, a card), and
only while that thing still waits. An act already on record for that question is not done again:
`lem criteria approve` records a new approval each time it runs and refuses no second one, so the
check of step 1 is yours; `lem ask close` of a card that ended changes nothing and returns the
answer on record.

1. Read `lem task show SLUG` before you act. When the task left that wait (his word at the Mac
   came first, the task is `parked`, a newer state block, another proposal than
   TIP), act on nothing. Answer in the thread, as yourself, that the question no longer applies and
   what took effect.
2. Act as on his typed word, by the stage that waits for it, and log his decision with his words,
   `--by owner` (when the reply holds his note on the attached criteria, that note is his answer
   to the criteria question, as "His note on the attached criteria" below says): a breaker as "After it" in `stages/breaker.md` says, Help with the words of his note
   as his part of the talk. His "Merge" is `lem land merge SLUG --by owner --tip TIP`, TIP the commit
   the question named. The command refuses a merge of any other proposal
   and nothing is merged that he did not read; his "Not now" leaves the pull request open. An answer
   that asks something back or thinks aloud is no pick: say in the thread what you read, and wait
   for his yes there or at the Mac.
3. Close the card when one is up (`lem ask close`: the card's own command then returns the
   outcome `closed`, which needs no act), clear the waiting mark (its reverse in
   `../claude-code.md`), and say in one line in the session and in one line in the thread that his
   answer came from the Inbox and what it did. Do this before the stage's own last act (the close
   of a parked or dropped task's session).

**His note on the attached criteria.** The question of criteria that wait for his yes attaches a
copy of `criteria.md` at `inbox/QID/criteria.md` of the task's folder (`lem task dir SLUG`), QID
the id of that question. His notes on an attached file come in the same reply, after "The
following feedback is on the files you attached", one section for each file and version, each
under the file's path alone: the path names no message (Plannotator 0.29.17, read in its binary
on 2026-12-03). A note on the copy whose QID is the
`criteria_question` that `lem task show SLUG` prints is his note on the criteria, with the line of
`criteria.md` it names, and the stage that waits takes it as his typed note
(`stages/interview.md`, step 6, "His note on the attached file"; the fast track of
`stages/new.md`). It takes the place of his answer to the criteria question only: whatever that
answer says ("Yes" too), and also when the reply gives none, the note is his note on the criteria
and never his yes. Step 2 still takes each other answer of the same reply by the question it
names. A note on a copy of another QID, or one that comes while `criteria_question` is null, is
only his words: answer it in the thread, and it changes nothing.

When the criteria's page is up at the Mac, close it before you act on the note (`lem ask close
PAGEID`); its result decides, as for a card. With `answered` and `from` other than `lem`, his
answer at the Mac came first and stands: act on it, and the note is only his words, answered in
the thread. With `closed`, or an outcome that holds no answer of his (`dismissed`, `gone`), the
note acts, and the stage asks again with a new page: a session shows one page.

A message from the Inbox that answers no such question (a tag, a reaction, a new thread of his, a
reply with no answer picked and no note on the attached criteria) is his words in the session's
conversation, never an answer to a thing that waits: answer it in its thread. When the thing of a card leaves its wait another way (his park
at the Mac, a newer state block), close the card the same way.
