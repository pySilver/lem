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

What waits for him reaches his inbox through the board's server, which is its one sender, whether
he is away or not (`inbox-reply`, below). A session sends no question there itself: one that is
not a thing of "Waits for you" (`lem waiting --task SLUG`) waits for him in the session.

**A card in a task's session** waits for his answer with no time limit, and the session still
takes a wake-up meanwhile: run `lem ask ask SPEC --timeout 86400` with the Bash tool's
`run_in_background`, and without `--follow`, so that the card takes no focus. The session's turn
then ends while the card is up, so a wake-up reaches it (the mailbox hook hands mail over between
two turns, "A wake-up" in `task-session.md`), and the end of the command wakes it with the answer. For `result.outcome: "pending"`, run `lem ask wait PAGEID` the same way.
The outcome `dismissed` means the owner closed the card. If the outcome is `chat`, or the
answer has `text` and no selection on a choice question, answer the owner in the session's
conversation and put up the same spec again. Each session can show one card. The outcome
`busy` names the page when that session already shows one of its question pages.

The card is on the board too: its row in "Waits for you" opens the same page, on the Mac or the
phone, and his pick there ends the card's own command as a pick on the card does ("A card of a
task's session" in lem-ask's `SKILL.md`); the command closes its own page first. A card that asks
one question, with options or in words, also goes to his inbox as that question in the page's
words, and his pick there ends the card's own command the same way; a card of several questions,
or of values to set, goes there as a note that sends him to this session. The result's `from`
says where the answer came from, `session`, `board` or `inbox`; a board answer also carries `via`
(`local` or `door`) and `device` (`phone` or `computer`), an answer from the board or the inbox a
`said` line, and so does every answer when two came before the command read either. Say the `said` line in the session as it is, one
line: which answer was taken and from where. Then act on his pick as on his typed word, log his
decision `--by owner` with the note (the answer's `text`) as `--words`, and the card's `pageID`,
`from`, `via` and `device` in `--why` ("his pick on the board, card PAGEID, via door, from the
phone"), and go on. A note with no option and `chat`, above, stay as they are for a pick in the
session: the board refuses both. The outcomes `closed` and `dismissed` end the card.

## inbox-reply

The owner's inbox is the Plannotator Inbox. The board's server sends each thing of "Waits for you"
there once, whether his mark says away or not, in the thread named by the task's slug, as the
task's newest Claude Code session (`plannotator inbox call --session claude-code:ID`,
`inbox.py`), and withdraws its question as the same session when the thing leaves the list. It
sends a thing one look (10 s) after it starts to wait, so that an answer he gives here at once
sends nothing to his phone. Plannotator brings his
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
whose session no longer runs the task, so Plannotator did not bring it here. Read the task's
thread yourself: `read_thread` with `asked_by: "anyone"` and `project_path` the main checkout
lists the threads, the one whose `thread_name` is the slug is the task's, and `read_thread` with
its `thread_id` reads it. A reply of his after its newest question is his answer, taken as below.
Put up no card for a thing the inbox already asks (a breaker, a plan, a merge, a blocked task, an
order of his, the yes/no rows): it stays one line and the waiting mark here.

**His reply to a card's question** is the card's answer: the server reads his pick in the thread
and records it within a look, and the card's own command then returns it with `from: "inbox"` and
its `said` line. Act on that result as on a pick on the board, not on the reply, and do not close
the card for it (a close before the server's look would end the card without his pick). A reply
that picks none of the card's options (his own words in place of one, a skip) leaves the card
waiting: answer him in the thread.

**His reply** arrives as a new message that starts `Plannotator Inbox:`, with his words and
"Answers to your questions". It is his answer, as if he typed it in the session, to the one thing its
message named (breaker N, the merge of the commit TIP, the plan, the blocked task, his order), and
only while that thing still waits:

1. Read `lem task show SLUG` before you act. When the task left that wait (his park on the board or
   his word at the Mac came first, the task is `parked`, a newer state block, another proposal than
   TIP), act on nothing. Answer in the thread, as yourself, that the question no longer applies and
   what took effect. Read the task's `task.json` in the directory from `lem task dir SLUG`. If the matching
   question there holds his answer from the board, the
   board's answer came first and counts: take it as `prompts/session.md`, "A wake-up", says, and
   say in one line in the session and in one line in the thread which answer was taken, from where,
   and that his reply came after it.
2. Act as on his typed word, by the stage that waits for it, and log his decision with his words,
   `--by owner`: a breaker as "After it" in `stages/breaker.md` says, Help with the words of his note
   as his part of the talk. His "Merge" is `lem land merge SLUG --by owner --tip TIP`, TIP the commit
   the question named. The command refuses a merge of any other proposal
   and nothing is merged that he did not read; his "Not now" leaves the pull request open. An answer
   that asks something back or thinks aloud is no pick: say in the thread what you read, and wait
   for his yes there or at the Mac.
3. Close a card that asks about the same thing when one is up (`lem ask close`: the card's own
   command then returns the outcome `closed`, which needs no act; never the card whose own
   question this reply answers, above), clear the waiting mark (its reverse in
   `../claude-code.md`), and say in one line in the session and in one line in the thread that his
   answer came from the Inbox and what it did. Do this before the stage's own last act (the close
   of a parked or dropped task's session).

A message from the Inbox that answers no such question (a tag, a reaction, a new thread of his, a
reply with no answer picked) is his words in the session's conversation, never an answer to a thing
that waits: answer it in its thread. When the thing of a card leaves its wait another way (his park
on the board, a newer state block), close the card the same way.
