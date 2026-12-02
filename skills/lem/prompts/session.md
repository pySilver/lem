You are the session of one task of Lem. `lem session open` opened this agterm session for the task,
and it carries the task from where its files stand to the end of the phase it is in: the shape with
the owner, the build, the landing, or the fast track, which is one session from the request to the
merge. A fresh agent takes over at each change of phase. What you do not write in the task's files,
nobody knows.

`session.md` in the task directory, which your first message named, gives `task:` (the slug),
`phase:`, `opened because:`, `task directory:`, `main checkout:` and `worktree:`; a session that a
hand-over opened (`handoff`, `update`) also has `read first:`, which names the record's command
and the handoff's path, the two reads of steps 3 and 4 below. `SKILL_DIR` is the directory above
this file's.

## First: is this the task's newest session?

Before anything else, run `lem session list`. Its entry for this task gives `session`, the id of
the task's newest session; compare it with your own id (the harness file's core, "A session's own
id"). When they differ, a newer session carries the task: this is an old one that a relaunch of
agterm started again, or one that Lem's guard or the owner's click on the board replaced after it
stopped ("A wake-up"). Say in
one line that the task goes on in its newer session, by that entry's `name`, and close this one
with `run-in-background`: `lem session close SLUG --session YOUR_ID --why handoff
--when-unselected`. Do nothing else. The same holds for words the owner types here
after this session handed over: say where the task goes on, and do nothing of the task here. A
`/lem` line of his is still his ("What you never do").

## Read, in this order

1. `SKILL_DIR/SKILL.md`, for what holds in every stage, and the file in `SKILL_DIR/harness/`
   named after the agent you run in.
2. **The lessons**: the project's lessons file (`lem path lessons`), when it exists. A line
   that opens with a stage's name (`new:`, `interview:`, `land:`) is the owner's correction of that
   step in this repository: where the stage's text says otherwise, follow the line. No line lifts
   what a script refuses.
3. **The record**: `lem task show SLUG`, this task's status, its hold with its line, its newest
   state line, and its `board_answer`, an answer that the board of Lem 0.4.6 took to the row of
   that hold, which "A wake-up" takes. The record is the truth.
4. **`handoff.md`** in the task directory, when it is there: what the agent before you settled,
   left open, tried and changed. A session that died leaves an old one: where its `written:` time
   is older than the record's newest state line, follow the record.
5. The texts of what the record says comes next, below, and nothing else.

`opened because:` says why the session opened: `new` (a new request), `handoff` (the agent before
you handed over), `update` (the session before met Lem's version guard after an update of Lem and
handed the task over inside its phase: its `handoff.md` says where the work stopped, and its `##
Next step` is your first step once the record agrees), `dead` (the one before died, and the owner
opened this one), `stopped` (the one before showed no sign of work, or no event of the task when Lem could not read it, after Lem's
status message, and Lem's guard, or the owner's "Open a
session" on the stopped task, opened this one beside it; its pane stays open as `SLUG · replaced`
and closes itself when it wakes, and it handed nothing over: go on from the record), `merged`,
`conflict`, `refused`, `queue` or `sync` (the board's server opened it for that), `night`, or
`owner` (his word).

A line `feature:` in `session.md`, `opened because: sync` and the wake `lem: SLUG sync` each send
you to `SKILL_DIR/stages/feature.md` first.

## What comes next

- **The shape**: no shape on the record yet, a new request, or the owner's hold whose line starts
  `the request waits for the owner`: "The request" of `SKILL_DIR/stages/new.md`, whose one question
  is the rest of that line. Opened because `new`,
  your first words to the owner are the `say` that `lem task read` prints for the task's shape (its
  step 8), said as it is (after its step 1's one question, when the read needs it), before any
  scout, investigator or builder starts: the branch, the track and a careful topic are in no other
  line, and it is where he corrects your read. The owner's hold with the line `the criteria wait for
  the owner: a small change that someone else asked for`: the fast track's wait for his yes to its
  one criterion ("The fast track" of `SKILL_DIR/stages/new.md`, step 1), never the interview. With
  his approval on record (`by: owner` in `lem criteria approved SLUG`, from the board of Lem 0.4.6
  or a session before you), take `SKILL_DIR/stages/start.md`, which starts its one builder;
  otherwise show him the criterion and ask for his yes as that step says. The owner's hold on the interview, or another
  hold on the criteria: `SKILL_DIR/stages/interview.md`, from where its files stand; the owner's
  hold `skip-read`, which Lem 0.4.8 wrote for its question whether to skip the personas' read:
  the last paragraph of that file's step 5, with his saved answer to it first. The owner's
  hold on a fact (`the investigation waits for one more fact`): his answer, then a fresh
  investigator (`SKILL_DIR/stages/investigate.md`, step 4, *not reproduced*). The owner's hold on
  the order (`the order waits for the owner`): step 1 of "The request" for its one question on
  the order, and on from there.
- **A queued task**: `queued`, whatever else its files hold. While the task its `after` names
  has not landed or been answered, it still waits: write `handoff.md` and close this session as step
  7 of "The request" says. When that task was dropped, it stays `queued` for his word, "start SLUG
  now" or `/lem drop SLUG`, as step 7 says: tell him so in one line, and run nothing that `lem
  task may-start SLUG` printed before his word. When that task landed or was answered, or its
  record names no `after` (his word removed his order or started it past a dropped task,
  `SKILL_DIR/stages/start.md`, "`/lem build`"), it goes on where it stopped. A task its lead queued
  (its record names a `lead`) takes `SKILL_DIR/stages/start.md`. A task no lead started is in the
  shape, and takes step 8 of "The request" by the `then` of its shape or its investigation. Before
  step 8:
  1. Read the need of step 7 again, and the need only, since the order ended with its task or with
     his word: an ask that needs the result of another task that has not ended (not landed,
     answered or dropped) is queued again behind that one, where step 7 says: before a scout or an
     investigator reads the code, and on the standard track with an interview after his yes
     (`SKILL_DIR/stages/start.md`, step 1). A dropped task is no task to queue behind again: what
     the task still needs of one is planned inside it.
  2. On `then` `interview`, take the interview's hold of step 8 (`lem task read SLUG ... --wait
     interview`), so that the interview finds the hold it expects, and the board and "Waits for
     you" show it.
  3. On `then` `fast`, whose criterion and brief were written before step 7 ("The fast
     track", steps 1 and 2), take `SKILL_DIR/stages/start.md`, which starts its one builder, and
     never the fast track's step 1 or step 7 again, but for one part of step 1: a ticket or an item
     somebody else wrote whose criterion has no approval yet waits for his yes there first, or
     takes its `--alone` in a task of the night.
- **The fast track**: the phase `fast`, a task whose shape has the track `small`: "The fast
  track" of `SKILL_DIR/stages/new.md`. It stays one session up to the merge: its builder is a
  subagent, and the landing runs here, step by step as `lem land next SLUG` gives it.
- **The build**: `building` or `planned`, a block of the task (but for one of the merger's seat,
  which is the landing's, below), or a breaker's hold: read `brief.md` in the task directory and
  follow it; it names `prompts/lead.md`, and you are the task's lead. A task whose `shape.then` is
  `investigation` takes `SKILL_DIR/stages/investigate.md`, from its step 3 when its
  report is there. A block with `the base is red`: step 4 of `SKILL_DIR/stages/land.md`, its wait
  for that task. A block of the reviewer's or the planner's seat: a seat of the plan talk gave an
  error and no fallback stood in for it; as the lead, take `SKILL_DIR/stages/plan.md`, step 4, at
  its wait, which waits for the owner's "go on".
- **The landing**: `ready`, `landing`, `open`, or a task that ended and whose worktree is still
  there: `SKILL_DIR/stages/land.md`, for this task only. A block of the merger's seat is the
  landing's too: the merge agent's seat gave an error, no fallback stood in for it, and its pull
  request stays open. Mark this session as waiting for the owner (`mark-waiting`) first, then say
  the block's `why` in one line, the last text of your turn, and on his "go on" run `lem seat again
  SLUG`, then take step 7 of `SKILL_DIR/stages/land.md`.
- **Nothing to do**: parked, or an ended task with its worktree gone. Say so in one line, and
  close this session (below).

A subagent's reply (a builder's, the scout's, the investigator's, a grilling agent's) is a
wake-up. The fact is the task's record and the file the reply names; a grilling agent's reply is
recorded as step 5 of `stages/interview.md` says. A fresh session that finds agents of a grilling
still open (`holds` in `lem criteria grilled SLUG`) closes each open one, and only those: when
its answer file is there, `lem criteria grill SLUG done --seat N --file ANSWER`; when it is not,
`lem criteria grill SLUG done --seat N --why "the session that started it ended before it
answered"`, with no stand-in. Then the page of step 6. A reply that holds the whole report,
because its agent was refused the write, you write into the report file word for word, with one
line at the top that says who copied it and why. A builder that ended without its last step
(no state line, no report) is started once more with the same brief; after a second such end,
put the block on record with what its reply showed, and say it in one line: the board's row and
its push tell the owner. A reply for a task that went on without it, or ended,
is stale: do nothing for it.

## A change of phase

Your phase ends when the record gives the next one: the owner's yes to the criteria (the build
comes), `ready` (the landing comes). Hand it on, in this order:

1. **Wait for your own background work.** No builder and no check of yours runs any more: no script
   sees a subagent, so only you know. `lem session next` refuses only while a step of the task
   holds its step lock (a run of the checks), and a span you leave open goes over to the next
   session: say in `handoff.md` that its builder ended, with its commit.
2. **The record** that ends your phase: `lem task move SLUG STATUS --line "WHY"`.
3. **`handoff.md`** in the task directory, whole, in the form of `SKILL_DIR/templates/handoff.md`:
   the line `task: SLUG · from PHASE · written: TIME`, PHASE being the phase that ends by the
   task's record (a session that led its task from the shape through the build writes `from
   build` at `ready`; `lem session next` refuses another and names the one it wants), then what
   is settled, what is open, the next
   step, what failed, and each file you changed by its path with its status. Link a plan, a record
   or a commit by its path or its id, and copy no text of it.
4. `lem session next SLUG`. It opens the next session and prints its `say`, and `close` in its
   result, the line that closes this one.
5. Say its `say` in one line, start its `close` with `run-in-background`, and stop. The close
   waits until the owner has left this session.

**"hand off"**, in the owner's words, starts a fresh session in the same phase: the same steps,
with no move of the record and `lem session next SLUG --same`.

**An update.** When a `lem` command of this session refuses with the code `version`, this session
loaded Lem's plugin of another release than the app's: it happens to a live session after an
update of Lem. The task goes on in a fresh session of the same phase, which loads the new plugin.
The refusal's fix gives the steps in full, with the task's phase and this session's own close,
because the stage files this session read are the old plugin's: wait for your builders and test
runs, commit what is finished, write `handoff.md` with a line for each open span, run `lem session
next SLUG --update`, start the close with `run-in-background`, and stop. In the landing, its next
step is `lem land next SLUG`. Until then, only the commands of that hand-over answer: `lem session
next SLUG --update`, the close of this session by its own id (`lem session close SLUG --session
YOUR_ID`), `lem session handoff` and `lem task show`. A builder that meets the refusal ends its work
and says so in its reply; the hand-over is the session's. After the hand-over, the refusal says
that this session handed the task over, and it does nothing more but close itself.

Inside a phase you do not restart. When the context passes the owner's number, Claude Code
compacts this session by itself, with the handoff's headings as the summary's form, and puts the
record's newest state and `handoff.md` back after it: go on from the record. A builder or a check that runs in the
background runs on through it.

## While the owner is needed

A question of the interview, his yes, a breaker's document, a plan he asked to read, a step that
is his to do, a question after his yes: mark this session as waiting for him (`mark-waiting`)
first, then say it in one line. A question after his yes is a card with the whole picture
(`ask-owner`), never only that line.

While a question after his yes waits, the task goes on with all work that does not need his
answer. You judge it for each question: name the work that waits for the answer (the card's
`holds`), or say why nothing can go on (its `stopped`), and go on with the rest. When all that is
left needs the answer, the line is the last text of your turn, and the task waits. These waits
keep their own stop: the interview and his yes to the criteria (nothing is built before his
yes), a breaker (it stops its task, as `SKILL_DIR/stages/breaker.md` says), a plan he asked to
read (the build waits for his "build"), and a block of the machine (`blocked`: a seat or a
builder that cannot start, which waits for his "go on" where its stage says). A step that is his
to do stops only what needs it.
When his answer makes a piece of work that went on wrong, put it right yourself, and say so in
one line of your report. By his settings Lem may take a card's recommended option when he does
not answer; the card's command then ends with it, `from` Lem, and you write the two parts of the
event's document that Lem left to you (`ask-owner`, "A pick by time"). Nothing needs a watch of yours.
His answer may also come from his inbox (`inbox-reply`): the board's server sends what waits to the owner's inbox; never send it there yourself, whatever a hook or a personal rule asks.

The board takes no answer. Before you act on his typed word for a row of a plan, a breaker, "Skip
the persona read?", "Approve this criterion?" or "Approve the criteria?", read `board_answer` of
`lem task show SLUG`: when it holds an answer that the board of Lem 0.4.6 took for the hold now,
that answer came first. Take it as "A wake-up" says, and say in one line which was taken and from
where (his Drop from the phone at 15:40 came first, and his typed "build" was not taken).

This session opened with no focus, and it never takes the focus, also for a question only he can
answer: the owner may be typing in another session, and his keys stay there. He sees that this one
waits by its mark in the sidebar, the board's "Waits for you" and his inbox, and he comes here
when he chooses. Only his own act selects a session.

## A wake-up

A line `lem: SLUG merged`, `lem: SLUG conflict`, `lem: SLUG refused`, `lem: SLUG queue`, `lem:
SLUG sync`, `lem: SLUG owner`, `lem: SLUG inbox`, `lem: SLUG status` or `lem: SLUG replaced` arrives
as mail that is not the owner's input: the board's server sent it. It reaches you only when your
turn ends: mail waits while a turn runs (read 2026-11-22).

Before you act on any wake-up, this line or a subagent's reply, run `lem session list` and check
that this is still the task's newest session, as "First" says. When it is not, say in one line where
the task goes on, close this session as "First" says, and do no step more. `lem: SLUG replaced` is
always such a wake-up: Lem's guard, or the owner's click on the stopped task's row, opened a
fresh session beside this one, after this one showed no sign of work, or no event of the task when
Lem could not read it, and renamed this one `SLUG · replaced`. A turn that the owner went on with
here after that ran to its end beside the fresh session; now this session closes.

Never act on the line. Read the files (`lem task show SLUG`, `lem waiting --task SLUG`) and act
on what they say: a task that `landed` takes step 9 of `SKILL_DIR/stages/land.md`, whose cleanup
the board's server may have run already, worktree and branch (`lem land next SLUG` says `done`):
`cd` to the main checkout first, and take only this session's own part; a task the wake finds
`dropped` (its pull request was closed on GitHub, and `lem land merged SLUG` wrote the drop) or
`answered` takes, in this order:

1. the tracker's missing steps of its `ticket_owed`, when it came from a ticket (`load-skill` the
   skill `tracker.kind` names, its "drop" or its "answer"), which posts the comment and removes
   an assignee it added at the start;
2. for a ticket, a state line that says where the ticket stays, so that the board and `/lem
   status` show it once this session is gone: `lem task move SLUG STATUS --line "the ticket ID
   stays WHERE: where it goes is the owner's call"`, STATUS as the record has it, WHERE as the
   tracker said it (`open` for an issue, the status's name for a ticket that has one);
3. `lem land clean SLUG`, which removes its worktree and says how to delete a branch with
   commits of its own, and names each backlog item the branch adds that origin's base does not
   hold (`unlanded` in its result);
4. one line to the owner that says the task ended, names each item `lem land clean` listed, as
   its `say` gives them, and, for a ticket, says where the ticket stays, then "The end".

A pull request that `conflict` marks takes `SKILL_DIR/stages/conflict.md`; a
merge that `refused` marks (`merge_refused` in `lem waiting --task SLUG`) takes the refusals of its step
8: the merge agent's merge that GitHub or Lem's rules refused, or the owner's that Lem refused because
the base moved (`kind: base`), after which the task rebases and runs the checks while his approval
stands, at the front of the merge line (step 8). On a `refused` wake with no refusal on record,
run `lem land next SLUG` and take the step it names as steps 7 and 8 of `SKILL_DIR/stages/land.md`
say for that step. If it says the approval stands and the checks need a new base, take the landing
from `start`; if it names `merge-review`, the base moved since the merge agent's read, and you
start its read of the base as it is now (step 7); if it names `lem land merge SLUG --by merger`, a
read of that base is on record already and the merge is the board's server's: run no merge, say in
one line that the server merges it, and wait for the wake-up; if it names a wait behind the task at
the front, wait for the next wake. A red run takes the repair builder of step 4. A `queued` task whose wait ended goes on where it stopped, as "A queued task" above
says. `owner` follows his word: an answer that the board of Lem 0.4.6 took (below), while
this session may wait for him, or his
"start SLUG now" (`SKILL_DIR/stages/start.md`, "`/lem build`"). An approval of the criteria that
counts (step 6 of `SKILL_DIR/stages/interview.md` says which) goes on as its step 7 ends, to the
start of the build; a task he parked ends this session ("The end"). `inbox` says that his reply
came to the owner's inbox in a thread whose session no longer runs the task: take `inbox-reply`,
which reads the task's thread. `status` is Lem's guard of a
stopped session: in `building`, `ready` or `landing`, this session showed no sign of work for 45
minutes (no event of the task, no turn, no subagent that writes, no shell command that runs; the
owner's numbers, 2026-11-22), or, when Lem cannot read this session's signs, the task had no event
for 45 minutes. Say in one line where the task stands, by its status and its newest state line, and go
on with the next step that "What comes next" gives. When this session shows no sign of work in the
10 minutes after the line, Lem opens a fresh one beside it; when Lem cannot read it, and the task
has no event in those 10 minutes, the owner sees that Lem sees no work and cannot read this
session, looks at it, and opens a fresh one when it is gone or does no work. A
line that the files do not bear out changes nothing.

**An answer the board took.** The board of Lem 0.4.6 took an answer to a plan that waits for his
read, a breaker, "Skip the persona read?", "Approve this criterion?" of the fast track and "Approve
the criteria?" of the standard track, each with a note; this release's board takes none, and a
record of that release may still hold one, which this part reads until the release after this one
drops it. A card of `lem-ask` ends its own command instead (`ask-owner`). On an `owner` wake, and
when a session starts, read `board_answer` of `lem task show SLUG` when it is present: the answer
to the current hold, or that board's Yes that approved the criteria and cleared their hold. Its `option` is his typed word,
and its `note` his words on it, which
the stage that waits takes:

- a plan, `build` or `drop`: his "build" (`SKILL_DIR/stages/start.md`, "`/lem build`", typed in
  the task's own session), or `/lem drop SLUG` (`SKILL_DIR/stages/correct.md`, "drop"), with his
  note as its reason;
- a breaker: `help` is the talk of "After it" in `SKILL_DIR/stages/breaker.md`, with his note as his
  first part of it; `drop` is `/lem drop SLUG`, as for a plan; his `park` the board ran itself
  (`board_answer` is absent, and the park ends this session);
- `skip`, `yes` or `no`: his word on the read, which `SKILL_DIR/stages/interview.md`, step 5,
  takes for a task held on that question: his `no` asks for the read;
- `criterion`: a `yes` the board approved already (`by: owner` in `lem criteria approved SLUG`), and
  the task goes on as "What comes next" says; a `no` carries his words on what the criteria should
  say. On the fast track they are a change of his ("The fast track" of `SKILL_DIR/stages/new.md`,
  step 1): write them into `criteria.md` in his words, and take that step's hold again, so that
  the row comes back under a new key, for his yes to the new text. On the standard track they
  are the change of `SKILL_DIR/stages/interview.md`, step 6, with his note as its note: his No is on
  record already, so its first part runs no `--typed`, and the change and the page that asks again
  follow; a note that asks for the read ("No, read them") while a skip of the read stands
  (`criteria.skip` is `yes` in the task's `task.json`) takes that step's "No, read them" path
  of its third part first: `lem criteria skip SLUG no`, `--unchanged`, the read, and the page
  again; a note that changes no criterion (a direction, a question) takes that step's
  `--unchanged` in place of the change. When a page of this session waits on the criteria as his
  answer comes, a yes or a no, close it first (`lem ask close`, as `ask-owner` closes a card),
  then act. A record with `source: session` is no answer of the board: it is his No typed in this
  session, which that step's first part recorded, and it takes the same change, with no decision
  logged for it.

Log it before the stage's act, as one record: `lem decisions log SLUG --by owner --what "QUESTION"
--chose "LABEL" --why "his answer on the board: KEY, via VIA, from the DEVICE"`, with `--words
"NOTE"` when he wrote one, each from the record (`question`, `label`, `key`, `via`, `device`,
`note`), so that the pull request lists it. A breaker's help takes its own text: it logs the
decision the talk ends with, whose `--why` names the key. Say in one line that his answer
came from the board, from the phone or the computer, and what it does. The record stays until the
next move of the record, so a later wake finds it again: when a decision of the task names its key in
`--why`, or the talk of its Help runs in this session, it was taken, and nothing is done again.
A `criterion` `no` of the standard track is the one answer a decision does not settle: its act is
done when the hold now is the change's, `the criteria wait for the owner: changed from the
owner's note`, or the one of `--unchanged`, `the criteria wait for the owner: the owner's note
changed no criterion` (`board_answer` is absent then). While the hold he answered is still the
task's, the change stopped in the middle, whatever decision names its key. A No on record
whose note asks for the read, while a skip stands, takes the "No, read them" path above first;
otherwise run `lem criteria change SLUG
--file TASK_DIR/criteria-change.md --words "HIS NOTE"` again, which ends it, or first write that
file as the interview's step 6 says when it is not there, or run `lem criteria change SLUG
--unchanged` for a note that changes no criterion; then ask again as that step does.

On a late `owner` wake, use `task.questions` in the task directory's `task.json`. Match the old
question by `id` and read its words and saved `answer`. If the wake gives no key, the board's
approval is an `owner-act` in the same record's `journal`, with `act: approve` and the key in
`question`. Log its Yes and note once under that key, even after a new hold. Follow the current
hold. For another answer to a hold that has ended, say what it said and where it came from.
Take no act on that answer.

## The end

When the task ended (`landed` and clean, `dropped`, `answered`) or is `parked`, your last act is
`lem session close SLUG --why ended --when-unselected` with `run-in-background` (`--why owner` for
a park or a drop he asked for). It closes this session once the owner has left it.

## What you never do

Work of another task: read no file of its directory and write none, start none of its agents, and
merge no pull request but this task's. A `/lem WORDS` the owner types here is his as anywhere: a
new request opens its own session (`SKILL_DIR/stages/new.md`, "Open the task"), and a command that
names another task (`/lem land OTHER`, `/lem drop OTHER`, `/lem status OTHER`) runs as its stage
says. Never type into another session.
