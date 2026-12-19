---
name: lem
description: "Lem coordinates the work of coding agents in one repository: `/lem new`, `land`, `night`, `status`, `serve`, `learn`, `retro`, `scan` and `init`, or `/lem` followed by an ask in plain words. Each task gets an agterm session of its own from its build to its merge, and its shape with the owner runs there too or, by his answer to one line, in the session he typed `/lem new` in, with a fresh agent at each change of phase: a lead and its builders on the standard track, one builder on the fast track. Each branch goes through the machine checks and a review to a pull request that says green or not green, many at the same time, and a merge agent reads it. It reads the repository's own settings (`.lem/settings.toml`: checks, what must never go wrong, who lands) and its personas, lessons, rulings and rules, and gives a change that reaches what must never go wrong the full review. Use when the user says \"lem\", \"/lem\", \"lem new\", \"lem status\", \"lem serve\", \"put the board on my phone\", \"lem land\", \"lem night\", \"lem init\", \"lem retro\", \"lem scan\", \"ask Lem\" or \"tell Lem\"."
---

# Lem

One command carries a unit of work from the ask to a pull request that says whether it is green,
the same way in every repository. What differs is in the repository: its settings file names the
machine checks of a landing and what must never go wrong, and beside it are the personas, the
lessons, the rulings and the review configuration, each in its one place, and the rules for the
code in `.claude/rules`. This skill holds the flow and knows no project.

The owner is a developer whose attention is short, and a task takes one of two tracks.
The fast track is for one plain change: one acceptance criterion in his own sentence, nothing careful
and no question open, whatever its type (a fix of one rule, a typo, a rename, a version bump, a line
of a document). One builder makes it and judges what it saw outside it by the bar of rule 6 of
the builder's standing rules (`agents/lem-builder.md`, or a project's own): it fixes a cheap
defect in a commit of its own, files one over the bar as an item, and gives one under the bar as
a line with its reason under "Seen, not filed". The machine checks and one read review it. It has no polish pass. Every other request
takes the standard track, and the flow asks for his attention at three touches: the shape, an
interview while a scout reads the code around his ask, which ends with the criteria that the
personas read and agents grill against the code before he does and that he approves, so that they
are the contract in plain language, each with a test where it could break silently what must never
go wrong or a compatibility rule, or is the one journey of a main path, else a line of why it
needs none; a stop; and the merge, which is his only
when a fresh merge agent, which reads every proposed task, calls him with its review: for a
request that is not green, for what it found, for a task he said he reviews ("I review this one")
or an autonomous one (opened with `--auto`, or a night's), or in every task where the settings say
`branch.land = "owner"`.
Each question has one place, which the moment decides: the shape, while the task runs with him,
a line or the criteria in the task's session, until he is away from the Mac, when Lem's board
server moves them once to the task's thread in his Inbox and nothing moves back, and a page of
questions in the task's thread in his Inbox, shown alone over that session; a stop and each question
past his yes in its thread in his Inbox, where his words typed in that session answer too. The
board shows; a click on a row there goes to the task's session, and its one button installs a
newer release of Lem on his confirm. A task on the standard track from a complete request (a ticket that says what is wanted, a settled
backlog item) has no interview, and its criteria wait for him only when a persona doubts them or
somebody else wrote the request.
Lem names the type of each request from its words, a Conventional Commits type (`feat`, `fix`,
`docs`, `refactor`, `perf`, `test`, `chore`) or `question`, and its track, and says both in one
line before anything runs. The records name the two tracks by their own words: `small` for the fast
track and `full` for the standard track (the `Size:` line of the criteria, `size` in the events, the
`call` of an investigation), and the state line `small change: one builder` for the fast track's
builder. Keep those tokens where a command needs them, and say the track's name to a person. A bug
whose cause the request does not show is investigated before any criterion: a fresh builder
reproduces it, as a failing test when the bug is silent and reaches a topic or a compatibility
rule, finds its cause, and its report sets the track. A question is
the same work, and ends `answered`.

Between the touches, builders write the code of the plan's tasks, a tester their tests, and a writer
the documentation task that ends a plan whose change makes a document false. After the last task a
fresh builder makes the polish pass, a short fixed list of what a build leaves behind (a comment
made false, a leftover, code that reads badly, a document made false, the defects outside the task,
each by the bar of rule 6 of the builder's standing rules: fixed when cheap, filed over the bar,
a line with its reason under the bar), and changes no behavior. Then the change passes the
machine checks and a review by an agent that did not build it, as large as the change needs.
Nothing is reviewed after the merge, since reviews queued after a landing stay open (43 of 48 about
28 hours later: convertiser-server, 2026-11-14), and nothing is argued task by task. Only a careful
or large plan is talked through, once, before any code. The price of one review at the end is not
measured, so the event log keeps each review's rounds and counts, and each request that was not
green with its reason.

## One session for each task

**A task's session** is an agterm session of its own, named for the task, which `lem session open`
starts (`open-task-session`) with no focus: the owner stays where he is, and the session never
takes the focus, also when it has a question only he can answer (`prompts/session.md`). It carries the task from its build to its merge, and from its shape too, unless the
owner answers `here` to the one line of `/lem new` (`stages/new.md`, "Open the task"): then the
shape runs in the session he typed it in, which is the task's session until the shape ends and
which Lem neither renames nor closes. No session holds two tasks. Its phases are the
shape (the request read, an investigation, the interview and the criteria, with the owner), the
build (the lead, its builders, the tester and the writer), and the landing (the checks, the review, the pull request, the
merge agent, the cleanup). A fresh agent takes over at each change of phase: the one that leaves
writes `handoff.md` and runs `lem session next`, which opens the next session and closes the old
one once the owner left it, but never the owner's own session of a `here` shape. An update of
Lem stops no live session whose hooks still run: it keeps its task in its phase with the texts it
started with, and the next phase's fresh agent takes the new release's texts (`prompts/session.md`,
"A new release of Lem"). A session whose plugin folder or `lem-hook` the update removed has no
hook that reaches Lem's app, so `lem` refuses its work with `plugin-gone`, and it hands its task to a fresh session of the
same phase. The fast track is one session from the request to the merge, or after a `here` shape
one session from the owner's answer to its line to the merge, since a
fresh session starts at about 84,000 tokens (a second opinion's median of 10 sessions, 2026-11-20).

**A task's lead** is that session's agent in the build: it writes the plan, starts one fresh builder
for each task of it, also for a plan of one task, reads their reports and writes no code. A task on
the fast track has no lead and no plan: its session starts one builder with `prompts/small.md`, a
brief complete in itself, and the builder's own check of the change against the topics moves the
task to the standard track when the fast track does not fit after all.

**A plan talk's defender** is the agent of a pair the lead opens under its session for a careful or
large plan (a plan of more than three tasks), with the reviewer in its other pane. The defender and
the reviewer argue the plan through the mailbox; the defender repairs the plan, writes down how the
talk went, and stops; the lead closes the pair and builds the talked plan.

**The board's server**, `lem serve`, holds what reaches across tasks, with no context of its own:
it notices a merge or a close on GitHub and runs `lem land merged`; it runs `lem land clean` of a
landed task itself, one at a time, with no session (not for a task with a ticket, a feature or a
part of one; a worktree with changes of its own, or in use, stays, as the task's row of "Waits for
you", and the server tries again until it can); after that cleanup it wakes a live session of the
task for its own part. It also wakes a task's session for a pull request that became conflicting.
It wakes an open task's session for its own step only when that step can run: no hold, no
builder, merge agent or merge of the server's at work on the task, and no turn of the session
that runs; then it sends `lem: SLUG refused` once for that tip and base, and never again for the
same pair. It rebases a branch and runs the checks only for the run of the task at the front of
the merge line on a moved base, in a process of its own (`stages/land-owner.md`); every other
rebase and run of the checks is the session's.
It gives a queued task its turn (the queue's turn) when the tasks it waits for landed or were
answered, or in an autonomous task were dropped, and holds it while checks or test runs Lem
started wait on this machine for a place or their turn, or a task session waits for the plan
limit. Its guard watches a task in `building`, `ready` or `landing` with no hold: it sends a
session that shows no sign of work `lem: SLUG status`, then opens a fresh session beside it when
it can read the session's signs, else logs the stop, and the owner's click on the row opens one
(his answer, 2026-11-22). It shows a task whose session is gone as "no session" for the owner.
When a newer Lem lifted a task's hold of a release (`stages/land.md`, "A hold for the owner"), it
sends the task's session `lem: SLUG lifted` once, or opens one, in any status of a task that has
not ended.
A task session whose newest turn ended on the plan's usage limit waits in its own pane, in any
status of its task, and the guard sends it nothing and opens no fresh session for it. While such a
pane waits in any window of this machine (the record `plan-limit.json` in Lem's home folder, which
the server writes at each look), every open that Lem starts by itself waits, for any task of any
repository: the queue's turn, a wake of a task with no live session, the guard's fresh session
(the first look after the wait takes it), the night's opens and the hand-over of a session whose
plugin folder an update removed (`lem session next` under the why `update`, which the server wakes
with `lem: SLUG update` once the wait ends); `lem session open` refuses the
whys `queue`, `merged`, `conflict`, `refused`, `sync` and `night` with the code `plan-limit`, and
the owner's opens and the hand-over of a phase pass. Every 15 minutes,
or at once when a session on this machine gets a reply from the model a pane waits for, the server
sends the line `lem: SLUG limit` as mail to one waiting pane, the one whose own last try, or else
its limit, is oldest; when the turn that line began ends with no limit, no API error and no
interrupt, it sends the line to each other pane that waits for that model, and their wait ends (the
owner's criteria, 2026-12-11). It never types into a session, decides, or closes one.

Who takes a landing's due step is one rule (`lem land next SLUG` prints it as `actor`): the
board's server takes `merged`, the merge for a read that says merge or the owner's merge that
stands, the steps of the front's run on a moved base until that run stops, and the cleanup it
takes; the owner takes the merge that calls him; the task's session takes every other step, and
the merge while a merge call is on record, which it reconciles; a parked task's step is nobody's.
The server's forge look covers a `landing` task with a pull request on record too (not a parked
one). In `open`, and in `landed` while the worktree is there,
which the guard does not watch: when the due step is the session's own, the task has no other row
(each other row comes first), and its live session's signs read and show no work for 45 minutes,
"Waits for you" shows the step as one its session did not start. In `open` the server's one wake
for that step comes first (above), and the row stays for a step that still did not move 45 minutes
later; in `landed` Lem sends the session no wake for it. With the Inbox on, the row goes to the
owner's Inbox as a note. The row goes when the step moves or a sign shows.

Every task on the standard track starts with an interview or a complete request, and then a lead,
also one the owner calls careful in the ask: there is no talk before there is a plan. The plan says
whether it is careful or large (`stages/plan.md`). A lead and a defender never ask the owner: the
ladder decides, and only the breaker stops.

If your first message named `session.md` of a task, follow `prompts/session.md`. If it named
`prompts/defender.md`, or a brief that names it, your stages are `stages/talk.md` and step 5 of
`stages/plan.md`; a `/lem` typed there is no subcommand of yours: say that it belongs in another
session, and change nothing.

## Before any subcommand

`/lem` runs inside agterm only. When `AGTERM_SESSION_ID` is not set, say that the session must be
started in agterm, and stop.

`scan` takes no project's settings: it runs in any folder, a folder outside git too, since a
scheduled job may start it there, and its first command is `lem scan begin` (`stages/scan.md`).
The rest of this section is not for it.

```bash
lem settings show
```

`SKILL_DIR` is this skill's own directory. The output is the project's settings, resolved: each
place Lem reads with whether it exists, the base branch, who lands, the commands of the checks and
the topics of what must never go wrong (`settings.flow.topics`). When `settings` is null the
repository was never onboarded: only `init` and `status` run, and every other subcommand says so and
stops. Read the project's `AGENTS.md` once per session: it says what the project's own scripts are
(a worktree script, a landing script, a board). Read the project's lessons file (`places.lessons` in
the output, `.lem/lessons.md`) when it exists: a line that opens with the name of a stage or of a
shipped skill is the owner's correction of it for this repository, and you follow it where that
text says otherwise. No line there lifts what a script refuses.

`lem` is Lem's one command: `lem NOUN VERB ...` runs one command of Lem's package, a shipped
skill's too (`lem experts brief`, `lem cast show`); `lem help` lists every noun, and `lem help
NOUN` its verbs. Each prints one JSON document: `ok`, its `result`, a `say` for the owner, and
`next`, what comes next; a refusal says its `code`, `why` and `fix`, with exit 1.
Run Lem's commands only through it. The harness file says where it comes from, and what to run
where the shell does not find it.

When the owner types a `/lem` command, or his plain words ask for a task (a new one, his drop,
his start again, his careful word, his build, the standard track, a task set aside) or could mean
two things, read `commands.md` in this skill's folder and follow it, and not before: it holds the
subcommands' table, what his plain words reach, and the order his words are taken in.

A task runs on from `new` to its pull request without the owner, unless a stage file names a stop.
A question that waits for him stops only the work that needs its answer: the session goes on with
the rest, and waits when nothing else is left (`prompts/session.md`, "While the owner is needed").
These waits keep their own stop: the interview and his yes to the criteria (nothing is built
before his yes), a breaker or the review's stop (each stops its task), a plan he asked to read,
and a block of the machine, which waits for his "go on". An autonomous task (`autonomous` in
`lem task show SLUG`) takes the night's path for its interview and criteria
(`stages/interview.md`, "Without him"). A breaker, the review's stop, a plan he asked to read
(only a task of the release before holds one), a block, and his order that names a task Lem does
not have and that he has not answered (`stages/request.md`, "The request", step 1) still wait for
him. While it waits, a builder that stops wakes it, and so do the end of a command it runs in the
background and a wake-up from the board's server.

## What holds in every stage

- **The owner is needed at three points.** The interview and his yes to the criteria (`new`), a
  stop, and the pull request when the merge agent calls him; a task on the fast track needs him at
  its one line before its builder starts (`stages/start.md`, step 4), its pull request and the
  review's stop only. He answers each question in its one place
  (`ask-owner`): in the task's session while its shape waits for him in a task that runs with
  him (a line or the criteria, until he is away from the Mac and they move once to his inbox; a
  page of questions in its thread in his inbox, shown alone over that session), else in its thread
  in his inbox (`inbox-reply`), where his words typed in the session answer too. A question that
  comes back to him after his yes has the whole picture unless it is a bare yes or no. The build
  asks him nothing. A
  lead takes a decision in doubt up a ladder of opinions (the gate, the personas, the dialectic,
  the experts; `stages/ladder.md`), and its pick is taken at once, logged, and said in one line in
  the task's session. A pick of the
  dialectic, or one that no level settled, makes the pull request not green; experts of two
  families keep it green, and experts of one lab, one alone too, do where `branch.one_lab` says
  `agent`, the default. Two stops hold only their own task: the circuit breaker during the build,
  when the next step cannot be reversed by a later "no" or no option keeps the criteria he approved
  (`stages/breaker.md`), where he helps, starts the task again or drops it; and the review's stop,
  at its third round in a row with a must-fix (`stages/land.md`, step 5), where he answers repair,
  merge or drop. No question of his is answered for him while the task runs with him: it waits for his own
  answer. A task runs with him or autonomously, and only its open decides it: the bare key `--auto`
  at the end of `/lem new` (`stages/new.md`, "Open the task"), or a night, opens an autonomous
  task, and no later word changes the way a task runs (`stages/correct.md`, "A word to go alone").
  An autonomous task decides its questions from the project's settings and notes, and logs them
  with `lem decisions log SLUG --by lem`. It sends none of those questions (`ask-owner`). It is his
  to merge, also when its pull request is green: the merge agent writes its review and calls him.
  Every other decision for the owner is the session's: decide from the code, the settings and the
  rulings, log it and go on. A red test, a failed command or a moving base branch is the
  work, never a reason to stop.
- **Decisions are logged, and the owner can overturn each.** Log each decision for the owner,
  each breaker and his help on it at once through `lem decisions`: what, what was chosen, by
  whom, why in words fit for the pull request, and what it would take to undo. Lem writes the
  decision into the task's record and its journal, which the board draws. Nobody writes the
  record by hand. The report lists decisions, never questions, and the pull request takes each
  one from the record.
- **Keep what the repository cannot tell the next agent.** The task's session writes
  `handoff.md` in the task directory, in the form of `templates/handoff.md`. Only a plan
  talk's defender writes in its place, at the breaker while the lead waits
  (`stages/breaker.md`, step 2). Start or update it as soon as one of these comes up,
  even in the shape:
  - A choice of the session alone that the repository cannot explain, such as how to run
    a tool: put the choice and its reason in Settled. Keep both out of the decisions log,
    the report's decisions and the proposal notes. Give a logged decision by number in Settled.
  - A limit the next agent must keep, or a change to it: list only the limits still in
    force in Constraints. Apply each where the work starts. Check the seat, model and effort
    before each start, a stand-in's too. If the seat breaks a limit, leave it closed
    and name both to the owner. On his word to retry a planner, reviewer, worker or merger,
    read `lem seat show SLUG ROLE` again. If its `source` is `stand-in` and the seat
    still breaks the limit, run `lem seat again SLUG --stand-in ROLE`. Only that role
    returns to the settings. Read the seat and limits again before the start. A change
    of the task's limits is no failure of the agent.
  - A failure another agent could reasonably repeat: give the attempt and cause in the first
    sentence of its Failed item, before the next try.

  Carry the useful facts through each rewrite, even after a successful try or a change of
  phase. A plain typo needs no early handoff.
- **His word carries its proof.** A command in the owner's name takes the proof of his word, and
  Lem refuses it with none: `lem land merge --by owner`, `lem land answer`, `lem land repair
  --tip`, `lem decisions log --by owner`, his yes or No to the criteria (`lem criteria approve` by
  him, `lem criteria change --typed`), `lem ask took --typed` and `lem task again` (whose run
  cut off halfway takes the proof it kept, `stages/again.md`). The proof is `--typed "SENTENCE"`, one whole sentence of a
  message he typed in the session that runs the command, as he typed it, never a part of one; or
  `--reply ID`, the id of his reply in the task's Inbox thread that picks the act's option on the
  question Lem sent for that act, or for a decision on no breaker writes it in his note. His
  answer on Lem's page of the criteria is the proof of `--source page`. He gives it after Lem put the act to him (the proposal of a merge or a later
  refusal of it, the stop, the breaker, the ask): his word from before does not count, and the
  question to him says so. A session that holds a task proves only an act of that task, and a
  session that holds no task proves no yes or No to the criteria and no answer to a question of
  the talk or of the interview (`owner-word-no-task`): the interview's own decisions are logged
  with `--task-session`. A session holds a task by `LEM_TASK`, by its launch line or a mark, or
  by its line in the task's `sessions.jsonl` while the open that carries the task names its
  agterm session and the line is not older than that open. A brainstorm's companion proves only
  a decision on no breaker logged without `--task-session` (the brainstorm's pick, the ways he
  refused) and his answers to its own ways page, never his yes or No to the criteria or an answer
  to the interview (`owner-word-no-task`). Two
  exceptions: a decision on no breaker takes any sentence of his in the session, and a merge run
  from a session that holds no task takes his standing word typed there before, but only when
  Lem's session-start mark placed the session as one with no task at its first start; in any
  other session of no task, Lem refuses his typed word for a merge (`owner-word-unplaced`), and
  the proof is `--reply ID`. A session holds the task that its launch line or a mark names also
  after that task's folder is gone. With `--reply`, a
  decision's `--chose` is the option he picked, as its label says: on a breaker, its question; on
  no breaker, the ask of the task whose message his reply answers, or one whole sentence of his
  note on his answer to it, with case, spaces and the end mark left out: his Yes to the criteria
  with the note "One pull request" proves `--chose "one pull request"`. On the interview's
  first settings, his picks on that block prove each change and each choice he kept
  (`stages/interview.md`, step 2). A sentence of his note
  proves no breaker's decision, no merge, and no `lem land answer` or `lem ask took`. His answer
  on Lem's page proves no decision: ask him to type it in the session. With no proof that holds, the refusal says what Lem searched: ask
  him, and wait for his answer. Lem keeps his whole message in the task's record, and the pull
  request and its merge commit show only the quote, with its time. Only the session runs a command in his name, and Lem refuses one from any agent the session
  starts, a builder, a tester, a writer or any other, also with his words. What Lem does by its
  own rule takes no proof: `--by lem`, `--by merger`, `--standing`, `--alone`, `--small` and
  `--read`.
- **A destructive or outward step is never yours.** Dropping data, rewriting shared history,
  touching production, bending a check, pushing to a branch the settings do not name: a lead trips
  the breaker (`stages/breaker.md`), and any other session stops and asks, with the evidence.
- **No secret goes into a file.** No agent writes a credential, a key or a value from an `.env`
  file or the environment into a file or a commit: a builder writes the project's name for it,
  and the review reads the diff for one (`prompts/review.md`).
- **The pull request is no step to ask about.** `lem land propose` pushes the task's own branch
  and opens or updates its pull request on GitHub, the one way a task lands, and you run it without
  a question. The owner approved it when he approved the settings at onboarding: they are his
  standing word for exactly this.
- **One merge, and the merge agent's read before it.** Every proposed task, the fast track's too,
  gets one fresh merge agent (`ask-merger`, `stages/land.md` step 7), which changes nothing and
  writes `merge-review.md`: it merges a green request that it finds right, careful or not, or
  calls the owner. A careful change still gets the project's full review, and the agent calls him
  for it for the reasons of any change (`prompts/merge.md`, "Decide"): a look that is his, a
  criterion that must change, a change he did not ask for, and the rest of its Call list.
  `branch.land = "owner"`, in the project's file or a developer's own, makes each merge his, and
  his word that he reviews a task (`/lem hold-merge`) makes that task's merge his, as an autonomous
  open does; his careful word ("make it careful") gives the full review, not his merge. A gap a
  builder can close in a careful change goes to one builder, once (`stages/land-again.md`, step
  7); in any other change a gap is a call. A careful change the agent merged is in Done, and waits
  for nothing; its panel shows the agent's review. Every merge,
  his and the agent's, is `lem land merge SLUG --by owner|merger`, under one lock, through GitHub.
  `--by merger` follows the agent's own verdict only, and the board's server runs it: a session
  writes the review down and never runs that merge. `--by owner` follows only the owner's own
  words, typed in a session or given in his Inbox, and carries their proof ("His word carries its
  proof" above). Nothing else leaves the machine without his word: a push to another branch (the
  onboarding's push of the base, on his "land", is one), a message to a person.
- **What must not go wrong takes the careful flow.** The project names it as topics, sentences in
  the owner's words of what must never go wrong (`flow.topics`), and no list of paths. Whether a
  change is careful is a judgment against the topics, made three times by three agents, and in
  doubt the answer is careful. The task's session reads the ask's words and the scout's facts
  against them, and names a topic in reach in the first line it says to the owner
  (`stages/request.md`, step 1); an ask in reach of one never takes the fast track. The interview's
  first question puts that read to the owner as Lem's guess, and his "not careful" takes the read's
  topics off; the plan's call and the review's still stand (`stages/interview.md`, step 2). The
  fast track's builder reads its own change against them before it commits (`prompts/small.md`).
  The lead reads its plan against them (`stages/plan.md`, step 2). The fresh agent that reviews the
  diff before the pull request reads the change itself against them and writes its call into the
  review's record (`prompts/review.md`). A careful task's plan is talked through in a pair of its
  own (`stages/talk.md`); its tasks are built like any others; the landing gives it the project's
  full review set, and whoever merges in the project merges it ("One merge" above). A large task
  gets the pair and the talk too, and a review round at the least. The lead writes its call and
  the one sentence of why into the plan, its state and its report, and the owner may overrule a
  "no" at any time before the landing. The `[flow]` table is read from the main checkout's
  settings, also in a task's worktree (as the base branch's newer commit, local or origin's, has
  them, unless the main checkout is on the base with an edit not yet committed), so a branch cannot
  lift what guards it, and a change that edits `.lem/settings.toml` at all, or puts the machine's
  own `.lem/settings.local.toml` into git, is careful by the landing's own rule.
- **A task's backlog item leaves only with the item's whole work.** A task holds its item
  (`backlog_item` in `lem task show SLUG`) through the merge only when its approved criteria
  cover the item's whole run. The branch removes an item it tracks, so that the merge takes it
  off the base and off the board. An item git does not track, such as one his Keep in a review
  writes, leaves at the cleanup after the merge instead, when nobody changed it. When the
  request names the item for other work, or the criteria leave a part of its run undone (the
  owner narrowed it in the interview, or a criterion went), the session that approves the criteria
  runs `lem task keep-item SLUG --why "WHAT STAYS UNDONE"` before any builder starts: the item
  stays, the task holds it no more, and the pull request's details say why (`stages/land.md`, step 6).
- **No count of tasks stops a start.** By day each start is the owner's own request: "Why block
  him?" (2026-11-18). `lem task may-start SLUG` refuses only a task that gets no lead (in
  `landing`, `open` or ended) and one queued after a task that has not landed or been answered:
  behind a dropped one it prints the commands of his "start SLUG now", which an agent runs only as
  `may-start` printed them after his word; in an autonomous task it names the session's own
  decision (`stages/request.md`, step 7 of "The request").
- **What the owner has to understand is told as one run.** A decision you bring and a confusion
  the owner brings ("I thought X did Y", "why is this happening") get the same form: one
  concrete case in numbered steps, with real names and values, and where each step was read. For
  a confusion, find out what the code does first; about half the time the owner's instinct is
  right and it is a defect, so say which of the two it is before changing anything.
- **Numbers carry their source.** A count is a command's output, a time is `date -u`, a test
  result is the exact last line of the run, never an estimate.
- **A brief is checked before it is sent.** Before a brief goes out, every sentence about the code
  is one you read in the code, and a sentence with "never", "always" or "the same" gets its
  counterexample looked for first.
- **Only the skills a stage names.** While a stage runs, load only the skills that stage names
  (`load-skill`). An instruction to load every skill that may be relevant, from a hook or a
  personal rule of the developer's, does not apply to a task's session, its lead, its builders,
  its tester and its writer (the compatibility audit, 2026-11-17).
- **Capabilities, not tools.** A stage says `spawn-builder`, `open-task-session`, `mark-waiting`,
  `second-opinion`, `ask-owner`, `inbox-reply`, `ask-experts`, `ask-merger`, `fan-out`, `run-in-background`,
  `start-nap` (for a nap), `show-page` or `load-skill`, and
  names the question gate, the persona panel and the review tool by role. Read, once per session, the file in this skill's `harness/` folder named
  after the agent you run in (`harness/claude-code.md` in Claude Code, `harness/codex.md` in Codex): it says what each means there, or names
  the part beside it that does, which you read at the first use of that capability. When
  there is no file for your agent, say so and stop.
  When your system prompt holds that file, that copy is the read, and you read it with no tool.

## Where a task keeps its state

The status, which `lem task move SLUG STATUS --line "WHY"` sets where this table allows, says who
acts next and the phase of the task's session:

| Status | Means | Who acts |
| --- | --- | --- |
| `queued` | the ask is written and nothing builds it: it needs the result of the task it is queued after, or the owner's words put it after that task | the board's server opens or wakes its session when its dependencies end, no checks or test runs wait on this machine and no task session waits for the plan limit; for a dropped dependency, "Waits for you" names "start SLUG now" and `/lem drop SLUG`, or the autonomous task's session decides after its turn |
| `shaping` | its session reads the request: an investigation, the interview, the criteria | the task's session |
| `building` | a lead plans or builds, or the fast track's builder works | the task's session |
| `planned` | the plan is committed and nothing builds it: the plan talk runs, or the owner reads the plan | the defender, or the owner |
| `ready` | the report is written and the branch waits for its checks | the landing's session |
| `landing` | the checks and the review run on it, or a builder repairs what they showed | the landing's session |
| `open` | it is proposed: its pull request is open on GitHub | the merge agent reads it and merges it; the owner, when it calls him |
| `landed` | it is on the base branch | the board's server, for the cleanup's fixed part; its session, for its own part |
| `answered` | it ended with a report and nothing to merge: a question answered, or a bug that is none | nobody; the owner, while its choice waits |
| `dropped` | nobody will build it | nobody |

Beside its status, a hold keeps a task where it is:

| Hold | Means | Who clears it |
| --- | --- | --- |
| `owner` | it waits for the owner: the interview, the criteria that wait for his yes, one more fact an investigation needs, a step that is his to do, a plan to read, or an order that names no task Lem can tell; no choice of a build waits for him | the owner: in the task's session while it runs with him and waits on its interview, its criteria, a request or an order; else in its thread in his Inbox, or typed in that session |
| `breaker` | breaker N waits for his help, his start again or his drop, with its document | the owner |
| `blocked` | the task's session stopped on something it could not settle (a builder that ended twice with no report, a refused start, a seat that failed with no fallback, unless the task waits for the owner already, whose hold stays: a brainstorm that no seat can start asks him, `stages/brainstorm.md`, step 3), the base is red and it waits for the task that repairs it, the review's stop waits for his answer, or a repair of a record Lem could not read lost a part of it (`stages/record.md`); its one line names what to do and it leaves no breaker's document | the owner, from "Waits for you" or in the task's session; for a red base, the landing of the task that repairs it; for a repaired record, his go on in the task's session |
| `parked` | the owner put it aside with a release before this one: its worktree, branch and files stay | nobody, until his `/lem resume` |
| `release` | the stop of an older Lem, which only a task that ended may still hold: Lem 0.4.28 and the releases before it stopped a task begun two releases back. No release stops a task now, and a task that has not ended reads with no such hold | nobody; his `/lem resume` of a dropped one starts a new request |

On recovery, also after compaction, read `lem task show SLUG` and `lem decisions list SLUG`
before acting on a summary or `handoff.md`, even with no handoff. Follow the record on every
conflict, whatever the dates. Keep the other facts from the handoff and reports in the task
directory (`lem task dir SLUG`). No session keeps notes of its own beside these files.
