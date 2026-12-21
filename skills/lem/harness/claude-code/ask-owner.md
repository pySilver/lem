# Claude Code: ask-owner

A part of `../claude-code.md`, read at the first question a session puts to the owner, and at the
first wake or reply that comes from his inbox (`inbox-reply`).

## ask-owner

**Outside a task's session** (onboarding, a helper, a session of no task), ask in the
conversation. A yes to your guess or a value he types is one line; options are a numbered list,
the recommended one first with its reason. The rest of this part is a task's session.

**An ask.** Each question of a task is written once, as one Markdown file in Plannotator's own form
(`plannotator inbox --help`, "Asking the reviewer questions"), and put with `lem ask put SLUG
--file FILE`:

- a first heading of its own, `# TITLE`, as its first line;
- one question block or more, each opened by `:::question` (one pick), `:::question-multi`
  (several picks) or `:::question-text` (his words) at the start of its line, with its question as
  its first line, and closed by a `:::` line; a sample of a block goes in a fence of backticks,
  since the Inbox reads one in a `~~~` fence as a block, and no line that is `:::` alone stands
  inside a question block, also inside a fence;
- in a choice block, two options or more, each `- [ ] LABEL`, and one line `Recommended: LABEL`,
  your guess, whose option stands first among them; its reason goes on a line `Why: ...`; a choice
  of a page holds more ("A choice on a page", below);
- every question that is ready at that moment, each a block of the same file: three questions of
  an interview are one ask, never three.

Keep the file in the task directory (`lem task dir SLUG`). A picture, `![ALT](PATH)` with a path
relative to the file or absolute, is copied with it. `lem ask put` checks the file and refuses it
with each part it lacks, writing nothing (`ask-markdown`); a block the Inbox would read from
another line or to another line than Lem is such a part, named by its line. Write what it names
again (a sample with no `:::` line in the block, a `:::note` closed by a `:::` of its own) and put
the ask again.

**Its one place.** A question of a task waits in one place, and the moment decides it: Lem reads
it in the write that records the ask, and no later word moves it.

- **A talk.** The task runs with him (`autonomous` is false in `lem task show SLUG`) while his
  request, his order, its interview or its criteria wait for his answer. A line and the criteria
  wait in this session alone: one line in the terminal, or the criteria's page over the session
  (below). Nothing of them goes to his Inbox until he is away from the Mac ("A move", below), and
  no Inbox has to run.
- **A talk's page.** A page in a talk goes at once to the task's thread in his Inbox, as this
  session, and shows there alone over this session ("The page at the Mac", below). Its `say` is
  one line, the thread's link and `lem ask page SLUG ID`, with none of its questions: say it as it
  is, run that command, and never ask its questions in the terminal too. It is an ask of the
  Inbox for every other rule below (its refusals, his answers, its withdrawal). With no Inbox that
  runs, `put` refuses it (`plannotator-no-inbox`) and writes nothing: say its `why` (the Inbox is
  off) and its fix (how he starts it) in one line, mark the session as waiting, and put the ask
  again once he says the Inbox runs.
- **Every other ask**: past his yes, a fact or a step of his. It goes to the task's thread in his
  Inbox alone, as this session, and no page opens at the Mac (`lem ask page` refuses it,
  `ask-in-inbox`). Its `say`, whatever its kind, is one line: the questions, the thread's link,
  and "or type your answer here". Say it as it is, and ask nothing more. With no Inbox that runs
  it refuses (`plannotator-no-inbox`) and writes nothing: say its `why` and its fix, `lem doctor`,
  in one line, mark the session as waiting, and put the ask again once he says the Inbox runs.
  When the Inbox reads another number of questions in the message than the ask holds, `put`
  refuses with `ask-keys`: run the `lem ask close` its fix gives, and put the ask again. Every
  send checks the blocks again, the send by `lem ask show` and by the board's server of an Inbox
  ask on record with no receipt too: one the Inbox would read on other lines is refused with
  `ask-blocks` and stays on record unsent. Run its fix,
  `lem ask close SLUG ASK --why "asked again"`, and put a fixed ask.
- **The one exception**: his words typed in this session answer an Inbox question of the task too
  ("His answer", below), but a version of the mockup, which he answers only on its card ("A
  version of the mockup").
- **A move.** When the Mac had no input for 10 minutes, or its screen stayed locked for 1 minute
  (the owner's plan of 2026-12-07, Slack's defaults, a first try), and no other Mac shows this
  session, Lem's board server moves the lines and the criteria that wait in this session once to the
  task's thread in his Inbox: one moved ask, one message for the task. The move never carries a
  talk's page, whose thread stays over this session. The moved ask's receipt withdraws its questions
  here, closes the criteria's page over this session, and wakes you with `lem: SLUG inbox`. The
  page's `say`, and the moved ask's `say` in `lem ask show`, is one line: "The questions moved to
  your Inbox while you were away: LINK. You may type your answer here too." Say it once, whichever
  of the two brings it first. Nothing moves back: `lem ask page` refuses the moved ask and each ask
  whose questions it took (`ask-in-inbox`, with the line in its fix), and `lem ask put` refuses a
  new question of the talk while the moved ones wait (`moved-waits`): wait for his answers, then put
  it. His answers go as for an Inbox ask, with the moved ask's keys; words typed for a question it
  took are refused `ask-moved`, whose fix names the key that carries it.

**In an autonomous task** (`autonomous` is true in `lem task show SLUG`: the key `--auto` or the
scheduled night opened it), ask him nothing. `lem ask put` refuses every ask with `autonomous` and
writes nothing: decide the question from the project's settings and notes, and log it as its fix
says, `lem decisions log SLUG --by lem`. Its criteria take "Without him" of `stages/interview.md`.

**A line or a page.** Lem tells the kind from the file, never from your word:

- **A line** is one block and nothing else that draws: a `:::question` whose options are exactly a
  bare `Yes` and a bare `No`, with your guess as its `Recommended:` line, or one
  `:::question-text`; no picture, no chart, no table. In a talk, say its `say` in the terminal as
  it is: the question alone. He types his answer here.
- **A page** is every other file: more than one block, an option with what it would cause, any
  options but a bare Yes and No, a picture or a chart. So a yes whose options say what each would
  cause is a page; for a line, write the bare form.

A line holds none of the parts below: "Fast track?" with a bare Yes and No is all he reads.

**A choice on a page.** Each `:::question` or `:::question-multi` of a page whose options are not
a bare `Yes` and `No` holds, in the message itself, what he needs to pick:

- after its question, its context in a line or two: what is decided, and why now;
- a story of one run, two numbered steps or more at the block's own indent, with real names and
  values, ending where the options part;
- each option `- [ ] LABEL — pro: ...; cost: ...`, its pro and its cost on its own line, beside
  the label he clicks;
- `Recommended: LABEL` and `Why: ...`, the step or the fact that decides your guess;
- a flowchart when the choice changes the steps of a run: a fenced `mermaid` block at the file's
  top level, just above its block, never inside a block or a fold;
- a sketch when he sees the result (a page, a layout, a file's columns, a command's output): a
  short fenced block inside the block, after the story, with made-up data and the line "Sketch,
  not the product" (`prompts/writing.md`, "A sketch"). A choice of column order changes no run:
  a sketch and no chart.

`lem ask put` refuses a block that lacks one of the first four, by its number and what it lacks
(`question 2: no pros and cons`), and writes nothing: add that part and put the ask again. Keep
each step and each option's line short: a story of four steps and two options fits a question's
120 words only so (the sample below counts 119, its first draft with no sketch 169: task
visual-pages-for-criteria-and-questions, 2026-12-11).

````
:::question
Where does the export put the gift note?

The CSV export gets a gift note column; its place may move others.

1. Order 1042 has the gift note "Happy birthday, Anna!".
2. The shop exports `orders.csv`.
3. The shop reads the two notes together.
4. Its import script reads columns by place.

```
Sketch, not the product
After the notes: order,notes,gift_note,total
Last column:     order,notes,total,gift_note
```

- [ ] After the notes column — pro: both notes sit side by side; cost: later columns move, and step 4's script breaks
- [ ] Last column — pro: no column moves; cost: the two notes sit apart

Recommended: After the notes column

Why: step 3, the shop reads both notes together.
:::
````

**The explainer.** A page that asks his approval comes with an explainer: the criteria's page
(`stages/interview.md`, step 6, says what it tells), and a changed criterion's page
(`stages/breaker.md`, "His decision"). A question page goes with none: the interview's, the
brainstorm's ways, a choice, a version of the mockup, and every ask past his yes (his ruling of
2026-12-11). Make one with `load-skill` of plannotator-visual-explainer: the decision first, one
story in steps, charts, the reasoning folded, then its Markdown version. Keep it with `lem task explainer
SLUG --kind interview|criteria|question --page HTML --markdown MD`, and put the ask with
`--explainer NAME`, the name it prints. Lem puts "Explainer:", its link and path, under the
title, and attaches it in the Inbox. Each question still holds its whole context. Without
it an approval's page is refused (`explainer-missing`): when the skill is missing, say so in one
line with `lem doctor`, and wait.

When he asks for an explainer of a question page ("explain this"), typed here, in a reply of the
thread or on the page itself, make it. His words on the page answer nothing: the take records no
answer for that question, which still waits, and gives its key `ASK/N` in `took.explain`. Make the
page as above, `--kind interview` for the interview's and `--kind question` for another, keep it,
close the ask (`lem ask close SLUG ID --why "asked again with its explainer"`), and put the
questions he has not answered again, in one ask, with `--explainer NAME`. An ask that names an
explainer is a page, also when one question in words is left, so it goes where a page goes, and
the board shows the explainer on its Explainers card. A changed criterion's Yes or No, and Lem's
question after his No, are never closed for it: only `lem decisions criterion` writes such an
ask. There his words come in `unread`; answer them where he wrote them, with the change's
explainer when it has one, and the ask still waits.

Plannotator opens no review with a file over 2 MiB (2,097,152 bytes opens, one byte more is
refused; Plannotator 0.29.29, task visual-pages-for-criteria-and-questions, 2026-12-11), so `lem
task explainer` refuses a criteria explainer past it, with its size: make it smaller (fewer or
smaller pictures) and keep it again. When its file is gone as a page opens, `lem ask page` refuses
it (`explainer-missing`), its `why` naming the file. Run its fix as it gives it (close the ask,
make the explainer again, keep it, put the ask again with the new name) and open the new page;
name the missing file to him, in one line with `lem doctor`, only when you cannot make it.

Past its title, and a line's question and options, an ask holds 100 words at most for its frame
(its text before its first question, the "Explainer:" line Lem adds too, and after its last) and
120 for each question (its block, the text since the block before, and the chart just above it),
a chart's labels counted and none in a closed `<details>` fold (unmeasured estimates, 2026-12-11).
A part over its limit refuses it by name (`question 2 has 150 words, 120 at most`), and so does
an unclosed fold (`ask-words`): shorten that part, or fold its detail, and put the ask again. The
criteria's ask keeps its own limits ("The criteria").

**A version of the mockup** (`stages/mockup.md`) is put with `lem ask put SLUG --file FILE
--mockup mockup-N.html`, FILE one `:::question` block, "Is the mockup right?", whose options are
exactly `Change it`, `It is right` and `Cancel the task`, in the form of "A choice on a page".
Lem checks the version and the file before it writes anything, and refuses with `mockup-name` (no
name `mockup-N.html` at the top of the task's folder), `mockup-missing`, `mockup-too-large` (past
2,097,152 bytes), `mockup-unmarked` (no "Mockup, not the product" on it) or `mockup-ask` (a file of
another form): make what its fix names, and put the ask again. In a talk it is a talk's page: its
one place is the task's thread in his Inbox, with the version attached, which `lem ask page SLUG
ID` shows over this session ("The page at the Mac"). There the version takes his first click at
once, at the Mac and at a phone's width (Plannotator 0.29.31, at 375, 390 and 430 wide in a
phone's emulation, task clickable-mockup-before-the-yes, 2026-12-14). He answers a version one
way only: on its card, with one pick, "Change it", "It is right" or "Cancel the task", and his
notes in the same reply, each under the part it sits on (`Feedback on: "Refund 30 EUR?"`). `lem
ask took SLUG --inbox REPLY_ID` records his pick with those notes; "Change it" needs a note.
Anything else records nothing, and `took` says in `unread` what to say to him, in one line with
the thread's link:

- his reply with words and no pick while the card waits ("looks good", "why is it blue?"): he
  answers on the card;
- "Change it" with no note, his words under Other with no pick, or his skip, sent on the card,
  which the Inbox closed at his send: the take withdrew the card already, so close nothing, put
  the version again with `lem ask put SLUG --file FILE --mockup mockup-N.html`, its ask file
  with the line that "Change it" needs a note (`stages/mockup.md`, step 3), and tell him to
  answer on the new card. Until that put, `lem ask show` names the version in `again`;
- his words typed here: `lem ask took --typed` refuses them (`mockup-card`), since the one
  exception of his typed words does not hold for a version.

A reply after Lem took the version's answer is no note on that version: his next notes go on the
next version's card, and after "It is right" or "Cancel the task" the round is over.

**Past his yes** (his criteria approved, the task out of its shape) a page in his Inbox holds the
whole picture, and `lem ask put` refuses one that lacks a part: a line `Agreed: ...` with the
outcome he approved; a numbered case of two steps or more, with real names and values, which may be
a block's story; each option with what he would see and its pro and cost
(`- [ ] LABEL — WHAT HE SEES; pro: ...; cost: ...`); and in each block `Holds up: WORK`, the work
that waits for this answer while the rest goes on, or `Stopped: WHY`, why nothing can go on. Each
choice takes the form of "A choice on a page" too; no check can tell where a run branches or what he
sees, so the chart and the sketch are yours to add. A page of a talk needs no `Agreed:` and no
`Holds up:` or `Stopped:`, also past his yes.

**The page at the Mac.** For a talk's page, and for the criteria's page in a talk, run `lem ask
page SLUG ID` with `run-in-background`, from this session, and go on with the work that does not
need the answer; the command's end wakes you. It shows the page in this session's overlay with no
focus taken, and marks the session as waiting while the page runs. A task shows one page at a time
(`page-open`).

- **A talk's page** is the task's thread alone, at the Inbox's address, or at its tailnet address
  when another Mac presents this session. It opens no `plannotator annotate` page, and it waits
  while a question of the ask waits: an answer to one of two questions keeps it.
- **The criteria's page** is one `plannotator annotate` review of two documents, or three: your
  explainer first, then the approved version when the ask names one ("The criteria"), then every
  question of the ask that still waits, with one Approve; when another Mac presents this session,
  it opens there, over the tailnet. A criteria's ask that names no explainer (Lem 0.4.26 or
  before), and a talk's page that a task put in this session on Lem 0.4.27, open the questions
  alone, as one document.

Its `result.ended`:

- `answered`: his answer on the page, taken as `lem ask took` takes it (below); its `took` says
  what was recorded and what still waits. With `took` null, his answers are on record (typed in
  the terminal, or from the Inbox for a talk's page, or, for an ask of Lem 0.4.23 that also went
  to the Inbox, replied there), and Lem closed the page: act on those answers.
- `dismissed`: he closed the page with no answer. Say its `say` in one line and go on in the chat:
  the questions still wait, in this session or in the thread for a talk's page, and no page of
  that ask opens again by itself. Run `lem ask page SLUG ID --again` only on his word.
- `withdrawn`: Lem withdrew the questions and closed the page: `lem ask close` of a parked or
  dropped task, an ask put again over the page, or a move of its questions to his Inbox ("A
  move", above).

A talk's page that cannot show is refused, and nothing is sent again: `thread-not-shown` (the
Inbox stopped, a presented session whose Inbox has no tailnet address, an address agterm does not
load, a busy overlay, or a load that failed); `no-agterm-session` outside agterm; `ask-unsent` for
an ask the Inbox did not take, whose fix `lem ask show SLUG` sends it; or `ask-keys`. Say its
`why` and its fix in one line, with the thread's link: he answers in the thread or types his
answer here, but a version of the mockup only on its card there. Run `lem ask page SLUG ID` again
only when its fix says so.

A page where Lem could not read only his words ends `answered`: its picks are recorded, each
question with his words still waits, and `took.unread` holds each one with the line that takes it
(below). A page with any other answer Lem cannot read gives no `result`: the command exits 1 with
`ask-unread`. It recorded no answer, and every question of the page still waits. Say in one line
what Lem could not read, its `why`.

`unseen`, when present, says a close of the page's overlay may have gone unseen: say it in
one line.

**His answer** goes through `lem ask took SLUG`, from the place of its question or typed here. It
records the first answer of each question with where it came from, withdraws in the Inbox each
question of an Inbox ask it answered, and closes a page of the ask that still runs:

- on the page: `lem ask page` takes it itself;
- typed here, to a question of a talk or, the one exception, to an Inbox question but a version
  of the mockup (refused, `mockup-card`): `lem ask took
  SLUG --typed "HIS WORDS" --question ASK/N`, with the key `ASK/N` that `lem ask show` lists for
  each question that waits (for an Inbox ask of more than one question, the number he names).
  `HIS WORDS` are the proof of his word: one whole sentence of a message he typed here after the
  ask reached him, as he typed it, never a part of one or your summary of it;
- in the Inbox, for an Inbox ask: `lem ask took SLUG --inbox REPLY_ID`.

His words typed here for a question of an ask the Inbox took (a moved ask too) read its thread
first. With no Inbox that runs they are refused (`plannotator-no-inbox`) and nothing is recorded:
take them again once the Inbox runs. When he sent an answer there before, the command is refused
with `inbox-answer-first`, whose fix holds the line that takes that answer
(`lem ask took SLUG --inbox REPLY_ID`). Run it, act on that answer, then run the typed line again:
it records nothing, as below.

**His words that Lem could not read.** His words for a `:::question` or a `:::question-multi`,
with no pick, under "Other" or beside his pick on a changed criterion's Yes or No, record
nothing: `took` names each in `unread`, his words and the line that takes them, `lem ask took SLUG
--typed "HIS WORDS" --question ASK/N --reply REPLY_ID`, or from a page `--from-page` in place of
`--reply REPLY_ID`. The line holds his words, ready for the shell; for his words outside "Other" on
a question that waits, it holds `LABEL` in their place. Its last flag is the proof of his word:
his reply, or his words that Lem kept on the question from the page.

A question that no longer waits says so in its `why`, "answered before" or "withdrawn". Run its
line as it is: read no option from his words, put no new ask, and ask him nothing. Say once where
he answered, in one line: for "answered before", the answer of `before` and where it came from;
for "withdrawn", that the question is no longer asked, and report no answer.

For a question that waits, read his words:

- Beside his pick on a changed criterion's Yes or No, which its `why` names: words that agree
  ("Yes, fine") take that pick; words against it ("No, keep the old text" beside Yes) get one
  question, as below, which answer he means, never the option they name.
- They name one option plainly ("the second one" of A, B and C is B): run the line with that
  option's label in place of his words or `LABEL`, and say where he answered, in one line, that
  you took B from his words. Under "Other", his words that name no option are his answer: run the
  line as it is. His words that ask for an explainer come here only on a changed criterion's Yes
  or No and Lem's question after his No; elsewhere the take gives them in `took.explain` ("The
  explainer").
- They name no option: ask him once which option he means. From the Inbox (a talk's page too):
  put a new ask (`lem ask put`) that holds the same choice block, his words quoted above it. His
  pick there is `lem ask took SLUG --inbox REPLY_ID` on the new ask; then take the same label for
  the first question with the line of `unread`, the reply of his words. From an annotate page: ask
  in one line here, and put no new ask. Until he answers, `lem ask show` lists each question as
  waiting.

The reply that carried his words stays unhandled, and `lem ask show` lists it, until a take read
his words for each question they were for. A take with `--reply` reads the Inbox when the ask has
another question, in any state, or when its own question no longer waits: with no Inbox that runs
it is refused (`plannotator-no-inbox`), so take it again once the Inbox runs.

Act on his pick as on his typed word, by the stage that waits for it. A later answer to a question
answered or withdrawn before (his pick, or the line of `unread` for his words) records nothing,
and the first answer stays: `took` gives that question in `before`, with its answer on record and
where it came from, or with no answer when it was withdrawn. For a question a move took to his
Inbox, `took.stands` holds one line for each: which answer stands, where and when he gave it, and
that he changes it by saying so here. Say it as it is; his word to change it is a new word of his
for the stage that waits. A take of his Inbox reply keeps the reply as read for that question, so
no later take gives it again: act on the answer on record, and say once in its thread, in one
line, which answer was taken and where, or that the question is no longer asked. The questions
that still wait (`waiting`) stay in the ask's place: in this session for a line or the criteria of
a talk, where `lem ask page` opens a page of those alone, or in the Inbox. When the withdrawal
fails (the Inbox stopped), the answer stays on record and the command exits 1 with
`ask-effect-due`: the next `lem ask took` or `lem ask show` runs it again. Its `why` names each
answer Lem could not read (`unread` above), and what no later take gives again: each first answer
a later answer met (say it as `before` above) and his own words of each reply or page the take
read (in doubt, ask him once).

**The criteria.** While the criteria wait for his yes, `lem ask put SLUG --criteria` writes the ask
itself, in its one place. In a talk it has no copy attached. One that a task put on the release
before outside a talk waits in the task's thread in his Inbox, with a copy of `criteria.md` attached, so a note on a line of the copy comes back with it.
The decision comes first: one question, "Approve the criteria of SLUG?", holding why the request
is not his and its source, Lem's proposal of the parts when the criteria have part headings
("This is large: three parts, each its own pull request into one branch", which Lem writes from
the headings), Lem's line on notes and his note after his No (page only), Yes and No; the read's
or the skip's line, and the code check's line under it; `criteria.md` whole as the Inbox draws
it, each pair of `lem criteria change SLUG --pairs` marked in place; "Left out / taken as
given"; your cards; then closed folds of `directions.md`, the panel's `criteria-read.md` and the
grilling, whose fold "What the code check found" keeps every obstacle. Your part is `--cards
FILE`, Markdown with no `:::` line: when a grilling read this text, one `Code check:` line
(`Code check: Reachable as written`, or the obstacles that stop a criterion, each by its place
and the criterion, as `stages/interview.md`, step 6, gives), else none, since Lem then writes
`Code check: none of this text (WHY)` itself; a `## Left out / taken as given` section, one item
to a line with its reason, or none when nothing was left out or taken as given; a
`### Criterion N: DOUBT` card for each criterion the read names (`--flagged-on`, `--split-on`);
and a `### Obstacle K: PLACE stops criterion N` card, K from 1, for each pair of a place and a
criterion the line names and for no other, each card with a `Lem's read:` line and its options
coded (`3b`, `O1b`); Lem adds its own line under each. `put` refuses a missing line or card, a
card for a pair the line does not name, a line or card when no grilling read this text, or a
card's bad form (`criteria-cards`), a card over 80
words, other text over 150 (unmeasured estimates, 2026-12-06) or a fold that never closes
(`ask-words`), and a `:::` line or a missing picture
(`cards-markdown`). Any line the Inbox still reads
as a block refuses it with `ask-blocks`, before anything is on
record: change that line in place and put the ask again. Its kind comes from the `Size:` line: a line for the fast
track's one criterion, a page for the standard track's set, which `lem ask page` opens in a talk.
When `directions.md` names an approved version of the mockup (its line `The approved mockup:`),
put each criteria's ask of the task with `--mockup mockup-N.html` too: Lem checks the version as
for its own ask, and the page opens your explainer, then the version, then the questions, which
start with the line "Press Esc, then click the mockup" that Lem adds, since the review opens in
Annotate mode, where his first click on the version pins a note (task
clickable-mockup-before-the-yes, 2026-12-14). An ask of the Inbox attaches the version beside the
explainer, where it takes his click at once.
Putting it again withdraws the older one and closes its page. Its answer is the wait's own
question's: `lem ask show` gives that question's id and the mark of the text the ask shows under
the ask's `criteria` (`question`, `shown`). One rule reads his answer, on the page, typed here or
in the Inbox:

- Approve or Yes with no note is his yes: `took` records the approval itself (`criteria.reading`
  is `yes`).
- No with no note here: on the standard track it is on record as "No, with no note".
  Take "His words" in `stages/criteria-note.md` as for every No. Ask what should change
  with one `:::question-text` only if he gave no correction elsewhere. On the fast track
  nothing is recorded, and you ask him what the criterion should say. Each goes to the
  place of the criteria's ask.
- A note, with any pick or none, records no answer: `took` prints it (`notes`, `criteria.reading`
  is `note`) for your read, with his pick (`criteria.pick`: `Yes`, `No` or none) and whether he
  pressed Approve (`criteria.approved`). Say where he answered, in one line, how you read each
  note.
  One that names a criterion or the set's scope is his No, also in doubt: `lem criteria change
  SLUG --typed --words "HIS NOTE" --question ID --source page|inbox --shown MARK`, MARK the mark
  of the text his page showed, as `took`'s line prints it (typed here: `--source typed`, with no
  `--shown`), with the proof of its source (below), then the stage's change. One that orders
  parts ("the Android list after the iOS button") changes that part's heading mark, so it is his
  No and a change (`lem criteria change SLUG --file ...`), never a direction with `--unchanged`.
  One that only gives
  a direction goes into `directions.md` in his words, and then: with his Yes, or his Approve with
  no pick of No, it is his yes, `lem criteria approve SLUG --shown MARK --question ID --source
  page|inbox|typed`, with the proof of its source; with his No it is his No with that note (the
  `--typed` above), then `lem criteria change SLUG --unchanged`; with no pick and no Approve the
  criteria still wait for his Yes, and your line says that the note was kept as a direction.
- A closed page is neither: the criteria still wait in this session.

Each command of his yes or his No carries the proof of his word, by where he answered:

- `page`: the page that `lem ask page` ran and kept is the proof, and the command adds nothing.
  `HIS NOTE` is one whole sentence of a note he wrote there, as he wrote it; his yes is his pick of
  Yes, or his Approve with no pick.
- `inbox`: `--reply ID`, the id of the reply that sent his pick on this question.
  For his No, quote that answer or its reply as step 6 of `stages/interview.md` says.
- `typed`: `HIS NOTE`, and for his yes `--typed "SENTENCE"`, each one whole sentence of a message
  he typed here after the ask reached him, as he typed it.

With no proof that holds, Lem refuses the command and says what it searched: ask him again, and
record nothing.

His yes typed here is `lem criteria approve SLUG --shown MARK --question ID --source typed --typed
"SENTENCE"`, and his No typed here `lem criteria change SLUG --typed --words "HIS WORDS" --question
ID --source typed`, `SENTENCE` and `HIS WORDS` each one whole sentence he typed after the ask.
Each first reads
the thread of each criteria's ask the Inbox took, a moved ask that carries the criteria's question
too: with no Inbox that runs it is refused (`plannotator-no-inbox`) and nothing is recorded, so
take it again once the Inbox runs; when he answered there before, it is refused with
`inbox-answer-first`: take that answer first, with the line of its fix. The forms with no
`--question` do the same for each criteria's ask of the wait: his yes as `lem criteria approve SLUG
--file FILE [--shown MARK] --typed "SENTENCE"`, and his No as `lem criteria change SLUG --typed
--words "HIS WORDS"`, each with `--reply ID` for his reply in the Inbox. Lem refuses them when no
ask of the criteria reached him (`owner-word-unasked`): put the ask first, `lem ask put SLUG
--criteria`, and take his answer to it.
A form with `--question` refuses an ID that is not the wait that stands (`older-text`): he
answered an older text, so say that where he answered and record nothing. A second Yes to the same
question prints the approval on record and records no second one.

**Who sends.** This session sends its own ask, as itself: the Inbox files it under the Claude Code
session whose shell runs `lem ask put`, and his reply comes back here. Lem's board server sends an
Inbox ask of a session, a talk's page too, only for a task with no live session, and never as a
second copy. Of a talk's lines and criteria it sends only the moved ask ("A move", above), for a
live session too. The server sends its own message, as the task's session, for a breaker, the
review's stop, a plan, a merge, a blocked task, a fact or a step of his, and his order or the one
question on a request when the task did not run with him as it was put (the hold's place, which the
moment decides as an ask's). It withdraws the message when it no longer waits. Such a thing has its
one place there. The command that puts the task in that wait prints its one line as its `say`
(`lem decisions breaker`, `lem land stop SLUG`, `lem task plan-waits`, `lem land merge-review` when
the merge waits for him, `lem seat failed` or `lem land checks --repair-limit` that blocks the task,
`lem task investigated --call not-reproduced`): what waits in plain words, the thread's link, and
"or type your answer here". Say it as it is, and ask nothing more. His words typed here for it are
the one exception: take them by the stage that waits, and the server withdraws its message at its
next look. The hold of the reviewer's prompt, which `lem seat prompt` puts while the reviewer's
agent of a plan talk waits at a prompt that only he answers, is a step of his with one difference:
its message is a note that names the pane where he answers the prompt itself, and the command's
`say` names the task, the pane and the prompt, with no "or type your answer here", since no word
in a session lifts that hold. Send nothing to the Inbox but your asks: no copy and no note of a thing that waits. A
personal rule of the owner's or a hook (Plannotator's prompt hook asks every session to send a
decision to the Inbox) does not add a message in a task's session: the ask is that message.

**`lem ask show SLUG`** runs at the start of every session of the task and on a wake `lem: SLUG
inbox`. Read `page_answer` first. The session can stop after the page kept his note and
before it recorded his answer. Take that note and pick as the page's answer, even after a
move. Then take each reply the command lists: `lem ask took SLUG --inbox ID`, or his words
with `--typed`. An ask of a talk that still waits is asked again: say a line's question again, or
run `lem ask page SLUG ID` for the criteria's page or a talk's page, which refuses one he closed
with no answer.

Any text of his in a thread is a reply like any other, "go alone" or "with me" too
(`stages/correct.md`, "A word to go alone"). Then:

- `old` first: the server's note of the release before for the interview or the criteria, which he
  may have answered there. Read his words, and take them as his answer to the wait the note names:
  for the criteria, his "Yes" to the note is no proof of his word, since Lem sent the note and no
  ask of the criteria: put them to him again (`lem ask put SLUG --criteria`), and say in one line
  that his yes there needs his answer to that ask. Ask nothing else again that he answered there. The server withdraws the note once
  `lem ask show` listed it.
- `waits` of kind `criteria`: the criteria wait with no ask, so `lem ask put SLUG --criteria`. Of
  kind `interview`: the interview waits with no ask open, and its questions are the stage's. Of
  kind `card`: a question of the release before, with its `words` and `options`, that no ask asked
  again: write it as an ask and put it with `--replaces QUESTION`.

**`lem ask close SLUG ID --why WHY`** is only for an ask whose wait left another way: the task was
dropped or parked, a breaker took the question's place, or the stage asks again with another text.
It withdraws each question of the ask that still waits, in the Inbox with WHY as the line he reads
there, and closes its page (`withdrawn`). A session at its start closes no ask before `lem ask show`
and the replies it lists.

## inbox-reply

The owner's inbox is the Plannotator Inbox, with one thread for each task, named by its slug. Lem
needs Plannotator's plugin of Claude Code (`plannotator@plannotator`, a required row of `lem
doctor`) for his reply to come back into a session.

**His reply to an ask** comes into the session that sent it, as a new message that starts
`Plannotator Inbox:`: run `lem ask show SLUG`, and take each reply it lists as above. When the
session that sent the ask is gone, or the server sent it, the server wakes the task's live session
with `lem: SLUG inbox`, once for each reply: the same `lem ask show SLUG`. A session that started
before the plugin was on hears no reply; its next `lem ask show` reads them.

**His pick of Start again** on Lem's question of a start again comes the same way: into this
session when the question went as it, else by the server's wake. `lem ask show SLUG` lists it under
`again`, with its line `lem task again SLUG --reply ID`: run that line (`stages/again.md`), never
`lem ask took`. His other replies to that question (his own words, a skip, a message that answers
it) come the same way, listed under `again` with no `run` and his words in `body`: read them and
answer him in the thread at once, with neither `lem ask took` nor `lem task again`: Lem lists
them to one session of the task only. A session that asked the start again for another task
takes no step on it.

**His reply in a review's thread** comes into the session of the scheduled retro or scan that
sent the review and waits for it (`stages/learn.md`, retro step 9; `stages/scan.md`, step 8), as a
new message that starts `Plannotator Inbox:`. The thread is the repository's review,
`proposals-review` with `project_path` the main checkout, or the scan's, `proposals-scan-review`
with `project_path` Lem's home folder. Run the stage's review command first; then answer in that
thread with `send_message`, as below, `reply_to` his reply's id. No task owns it: no `lem ask
show`.

**His reply to a message of the server.** The server sends each of its own things one look (10 s)
after it starts to wait; a merge, and the note of a task with no session, can go in the first look.
His reply comes into the session it went as, or the server wakes the live session with
`lem: SLUG inbox`. Read the task's thread yourself: `read_thread` of Plannotator's
`plannotator_inbox` tool, with `asked_by: "anyone"` and `project_path` the main checkout
(`main checkout:` of `session.md`), lists the threads; the one whose `thread_name` is the slug is
the task's, and `read_thread` with its `thread_id` reads it. Each answer stands under the words of
the question it answers (`### Q2. <question>`); take it for the one thing that question named
(breaker N, the merge of the commit TIP, what his repair of TIP should change, the plan, the
review's stop at round N, the blocked task, his order), and only while that thing still waits:

1. Read `lem task show SLUG` before you act. When the task left that wait (his word at the Mac came
   first, the task is `parked`, a newer state block, another proposal than TIP), act on nothing:
   answer in the thread, as yourself, that the question no longer applies and what took effect.
   On `repair-older-offer` for Merge or Repair, follow step 7 of `stages/land-owner.md`.
2. Act as on his typed word, by the stage that waits for it, and log his decision with his words,
   `--by owner`: a breaker as "After it" in `stages/breaker.md` says, Help with the words of his
   note as his part of the talk. Each command takes `--reply ID`, the id of his reply, as the
   proof of his word. His pick of a breaker's option is `--chose` with that option's label as he
   picked it; his pick of Start again is `lem task again SLUG --reply ID` alone, with no `lem
   decisions log`, which refuses that pick (`owner-word-again`); his Help ends no stop, and the decision of the talk that follows takes a sentence he
   types. His "Merge" is `lem land merge SLUG --by owner --tip TIP --reply ID` alone, TIP the
   commit the question named, with no `lem decisions log`, as his typed Merge at the Mac logs none:
   the merge keeps his reply as the proof of his approval, and a logged decision is a new line of
   his after the page was made, so the merge page would never stand through a rebase. The command
   refuses a merge of any other proposal, and nothing is merged that he did not read. His "Not
   now" leaves the pull request open. His Repair on the merge question, and his answer to Lem's
   question of what to repair, is `lem land repair SLUG --tip TIP --reply ID`, TIP the commit the
   question named, with no `lem decisions log`: the repair keeps his reply as its proof, the
   merge agent's fix that his question showed, and his note in it as his own words. Lem asks what
   to repair only after a bare Repair on a question that showed no fix, or a fix beside a
   `Check:`. On **Back** alone the command returns to the merge question. Wait for a new answer.
   When the command gives a builder, it goes as
   `stages/land-owner.md`, step 7, says, and `lem land repair SLUG --none "REASON"` ends it when
   it commits nothing. His Repair, Merge or Drop at the review's stop is `lem land answer SLUG
   --round N repair|merge|drop --reply ID`, his label in lower case, and his note on a Repair goes
   to its fix builder. An
   answer that asks something back or thinks aloud is no pick: say in the thread what you read, and
   wait for his yes there or at the Mac.
3. Clear the waiting mark (its reverse in `../claude-code.md`), and say in one line here and in one
   line in the thread that his answer came from the Inbox and what it did, before the stage's own
   last act (the close of a parked or dropped task's session).

To write in a thread, use `send_message` of the same tool, with `reply_to` his reply's id and
`project_path` the main checkout. A message from the Inbox that answers no question that waits (a
tag, a reaction, a new thread of his) is his words in the conversation, never an answer: answer it
in its thread.
