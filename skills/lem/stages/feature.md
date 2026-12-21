# A feature in parts

Read when a stage names this file: an ask that says "as a feature" or "in parts", an ask `part of
NAME: ...`, criteria that an interview or a lead writes in groups for parts, a lead's plan that
needs more than seven tasks, a task that `lem task show SLUG` gives `parts` or `part_of` (its
`session.md` has the line `feature:`), the wake `lem: NAME sync`, and the landing of a feature or
of a part. No other task reads it. A feature carries no key of its own: `parts` is the tasks its `after` names whose
`part_of` names it.

A feature is one task, NAME, whose work goes in parts. Its branch is `feature/NAME`, cut from the
project's base. Each part is an ordinary task whose base is `feature/NAME`: its own checks, its own
review and its own small pull request into that branch. Nothing reaches the base until the end,
and no release flag hides a part. NAME waits `queued` for all of its parts, takes in the base after
each merge to the base (the sync), and at the end goes to the base in one pull request, one squashed
commit, which the owner approves. To throw it away before the end, he drops NAME and deletes one
branch; after the end, he reverts one commit. That is his direction of 2026-11-25
(`docs/rulings/rulings.md`, "The review, the pull request and the merge").

Lem proposes the parts; the owner does not have to ask for them. His direction of 2026-12-07:
"its NOT MY JOB how to handle the development. It's for Lem to properly split". An ask is large
when it holds two or more outcomes, each one pull request a reviewer reads in one sitting (a
guess, not a measurement). Its criteria then come in a group for each part, and the page of his
criteria opens with Lem's proposal, which Lem writes from the headings: "This is large: three
parts, each its own pull request into one branch". His yes runs the parts as a feature, with no
command of his; his note "One pull request" keeps one task. The headings come from the
interview's read of the size (`stages/interview.md`, step 4), from the lead that writes the
criteria of a complete request (`stages/plan.md`, step 1), or from his words "as a feature" or
"in parts". A plan that needs more than seven tasks after his yes becomes parts that its lead
makes ("The lead's split"). A feature has no fast track: `lem task split` refuses criteria of
`Size: small`.

## The limits of a part

Before each seat starts, read `feature_constraints` in `lem task show PART`. Its `text`
gives the feature's current limits, even for a part that opened before they changed. Apply
those that cover this part. A later word of the owner for the part takes precedence. Keep
only the part's own limits in its handoff.

On `unavailable`, read the part's directions and record for limits. An older handoff can
lack Constraints. If Lem could not read the file, report the block and retry the read
before you use the seat.

## The ask

`/lem new as a feature: <ask>`, an ask that says "in parts", or any ask that the interview reads
as large. "Open the task" of `stages/new.md` as for any ask. A ticket goes with the feature, never with a part: `lem task open` refuses
`--ticket` with `--part-of`. The feature takes the standard track with an interview, from a ticket too: the
read of step 8 of "The request" (`stages/request.md`) with `--track full --then interview --wait
interview`, then `stages/interview.md`, with the steps below in their places.

## The criteria in groups

At step 4 of the interview, or as the lead of a complete request writes them, write the criteria
in one group for each part, in the order in which a part takes a free place, each after every
part it names, and one group for what only the whole feature meets, when a criterion does. The
numbers run on across the groups:

```
## Acceptance criteria

Size: full, because the server and both apps save an item, in three parts.

### save-endpoint: the server saves an item and returns it (independent)

1. A saved item comes back from the server: item 17 saved by Ania is in her list.

### ios-save-button: the iOS app saves the item it shows (after save-endpoint)

2. The iOS app saves the item on its screen: a tap on Save adds item 17 to her list.

### android-saved-list: the Android app lists the saved items (after save-endpoint)

3. The Android app lists her saved items: item 17 is in the list after a refresh.

### The whole feature

4. An item saved on the iOS app shows on the Android app: item 17 shows on both.
```

- A part's heading is `### SLUG: WHAT IT DOES (NEED)`. The slug follows step 2 of "Open the task"
  (`stages/new.md`) and is free: no task has it. The words before the mark are the part's ask.
- Each heading you write ends in its need: `(after SLUG)` for the part whose result it needs,
  `(after SLUG-A, SLUG-B)` for two, and `(independent)` for none. A part waits only for the parts
  its mark names, until each lands in `feature/NAME`; a part with `(independent)` starts at the
  split. A part names only parts whose headings come above its own: the split refuses a name
  below it, one that is no part of the split, and the part's own, with the heading, the name and
  the fix. The order of the headings only says which waiting part gets its turn first when
  several are ready. A heading with no mark, which only criteria approved before the marks hold,
  waits for the heading directly above it, and the first heading for none.
- An order the owner gives in his own words ("the Android list after the iOS button") is a mark,
  `(after ios-save-button)` in that part's heading, also when the part needs nothing of the other.
  A mark in criteria of his yes is his order: no read lifts the part's wait, only his word does
  (`stages/start.md`, "His word to build"), and only his new yes to criteria without the mark
  removes the mark. His note that orders parts after you put the criteria to him is a change of a
  heading (`stages/interview.md`, step 6).
- When Lem splits with no yes of his to the headings (the lead's split, a feature that runs
  without him), its decision of the split names each part and its need ("The split"), and the
  feature's pull request lists it.
- `### The whole feature` holds what only the joined parts meet, and is left out when each
  criterion belongs to a part. The tester of the end writes its tests ("The end").
- A part is one pull request a reviewer reads in one sitting (a guess, not a measurement). A part
  that holds two outcomes is two parts.

At step 5, show each group under its heading. The personas read the whole set at each read, also
at a read again after a changed criterion ("A flagged criterion without him" of
`stages/ladder.md`), never one group alone.

At step 6, the criteria's ask shows each group under its heading, as `criteria.md` has them. Say
in the conversation before it, by their marks, the parts that start at once and the parts that
wait, each with the parts it waits for, and that his note "One pull request" builds them as one.
His yes approves the criteria and the split together:

- **His yes**, on the page or typed here (in his Inbox when the criteria went there): step 7, and then "The split", in the place of
  `stages/start.md`. A task whose record holds `plan_only` (his "plan only") is the one
  exception: `stages/start.md` as for any task, and its lead writes one plan of the whole that
  names the parts, which his Build splits (`stages/plan.md`, step 3).
- **"One pull request"**, his note with his Approve or Yes: his yes to the criteria and his no to
  the parts, a direction that changes no criterion. Write it into `directions.md` in his words,
  and log it as his, `lem decisions log NAME --by owner --what "the split" --chose "one pull
  request" --why "HIS NOTE"`: the pull request says that he kept the work whole, and no lead
  splits the task after it, however many tasks its plan needs. His yes is recorded as step 7
  says; split nothing, and go on to `stages/start.md` as for any task. The headings stay, and
  change nothing for a task with no parts.
- **His No that asks only for one pull request** after the read of all his notes
  (interview step 6) changes no criterion: record his No, then `lem
  criteria change NAME --unchanged`, then the criteria's ask again, where his yes with that note
  is "One pull request".

## The split

When the newest approval is not his yes (`by` in `lem criteria approved NAME` is not `owner`: the
lead's `--read` or `--alone` of `stages/plan.md`, step 1, or a feature that runs without him) and
`lem decisions list NAME` holds no decision on "the split", log one first, `--by lead` as a lead
and `--by lem` otherwise, whose `--chose` names each part and its need: `lem decisions log NAME
--by lead --what "the split" --chose "three parts: save-endpoint (independent), ios-save-button
(after save-endpoint), android-saved-list (after save-endpoint)" --why "WHY"`. The feature's pull
request lists it.

```bash
lem task split NAME --file TASK_DIR/criteria.md
```

The file is the text he approved, word for word, with its headings. The command cuts
`feature/NAME` from origin's base, pushes it, makes the feature's worktree and one task for each
part, with the part's criteria, the personas' read and his approval copied, and the feature's
`directions.md`, `scout.md` and `investigation.md` when it has them, with the approved mockup
that the line `The approved mockup:` of `directions.md` names, under its own name: each part's
lead reads it with that part's copy of the directions. His choices at his yes to the criteria
override the mockup. A choice he withdrew binds nobody. The preview controls and **Copy choices**
stay in the mockup alone. The command keeps the split's file as NAME's `criteria.md`. NAME is then
`queued` after every part, with its lead next. A refusal names its
fix: do it, and run the split again. A worktree of NAME on another branch (a lead's or an
investigation's `TYPE/NAME`) is refused with the git commands that put it on `feature/NAME`, cut
from origin's base, and, for a plan on record, that take the plan's commits there: run them, and
the split again. While `plan_only` stands, the split refuses `his build first: lem task build
NAME, then the split`. A split that was cut off makes only what is missing when it runs again. A
`said` in the result is the line of an origin that did not answer: say it.

1. Write `branch:` and `worktree:` of NAME's `brief.md` again, with `branch` and `worktree` of the
   result: the lead of the end works there.
2. For each slug in `starts`, `open-task-session`: `lem session open PART --why new`. These are
   the parts with `(independent)` and the first heading. Each other part waits for the parts its
   mark names, and the board's server opens it at its turn once they landed in `feature/NAME`,
   in the order of the headings when several are ready.
3. The tick ("The ticks").
4. Say in one line the parts, which start now and which wait. Then write `handoff.md`, and close
   this session as step 7 of "The request" (`stages/request.md`) says: `lem session close NAME --why handoff --when-unselected` with
   `run-in-background`.

## The lead's split

A lead whose plan needs more than seven tasks after his yes splits the task itself, with no new
question to him, when the split can run: two or more parts can hold his approved criteria, the
task is no part, and his "One pull request" is not on record (`lem decisions list NAME`,
`directions.md`). When it cannot, the plan stays whole (`stages/plan.md`, step 2). It splits
before any commit of a plan; a task that stops at its plan (`plan_only`) splits at his Build of
its plan of the whole, and not before (`stages/plan.md`, step 3).

1. Write the split's file, `TASK_DIR/criteria-split.md`: his approval (`lem criteria approved
   NAME`), each criterion's number, sentence and case word for word, with a heading of "The
   criteria in groups" over each group, its mark naming the part's need. The split refuses a file
   that changes a word, and names that criterion: write the groups again with his exact words.
   The file keeps his numbers in their order, and a part names only a part above it, so a group
   that needs a group below it cannot be its own part: put the two groups, with each group
   between them, in one part. When that leaves fewer than two parts, the plan stays whole
   (`stages/plan.md`, step 2, "When it cannot").
2. Log the split with its reason, which the feature's pull request lists: `lem decisions log
   NAME --by lead --what "the split" --chose "two parts: PART-A (independent), PART-B (after
   PART-A)" --why "WHY"`, the `--chose` with each part and its need as its heading's mark gives
   it, the why with the count of tasks ("the plan needs eleven tasks; criteria 1 to 4 and 5 to 9
   are two outcomes").
3. Remove the plan file you began, when you committed none: each part's lead writes its own.
   Then `lem task split NAME --file TASK_DIR/criteria-split.md`, and its fix when it refuses
   your worktree's branch. End your span, `lem task span NAME lead end`.
4. "The split", from its step 1. Its line says too that you split the task, and why, in a few
   words.

## A part's session

A part from the split opens with its read and its criteria on its record, approved with the
feature's (`lem criteria approved PART`). It runs no read, no interview and no persona read:

1. Write the lead's `brief.md` (`stages/lead-brief.md`), with `branch: TYPE/PART`, TYPE the
   `type` of its shape, and the line `mockup: mockup-N.html` when its copy of `directions.md` names
   one (`The approved mockup:`).
2. Steps 1 to 3 of `stages/start.md`. `lem task worktree PART` cuts the part's branch from origin's
   `feature/NAME`, not from the base. It refuses a part whose feature ended or has no branch on
   origin: tell the owner its `why` in one line, and stop.
3. Say one line: the part, its branch, and that its pull request goes into `feature/NAME`.
4. You are its lead (`stages/start.md`, step 4, the standard track from a complete request).
   After a fix's split, the investigator's failing test, when it committed one (`investigation.md`
   names its commit), stays on NAME's old branch `TYPE/NAME`,
   out of `feature/NAME`, where it would make each part's checks red. The part whose criteria
   the test proves cherry-picks its commit, which its copy of `investigation.md` names, as its
   first commit; the other parts leave it.

From there the part is a task as any other: its build, its landing into `feature/NAME`, and its
merge by the merge agent or by the owner as step 7 of `stages/land.md` says. After its merge, the
tick ("The ticks"). The owner may drop a part (`/lem drop PART`). NAME then waits for his "start
NAME now" (`stages/start.md`, "His word to build"), as behind any dropped task. For an autonomous
NAME, the session takes its turn once no part runs and no checks or test runs wait on this
machine. The session decides as step 7 of "The request" (`stages/request.md`) says.

## A part added later

`/lem new part of NAME: <words>`, in any session. "Open the task" of `stages/new.md`, with his
words after the colon as the ask:

```bash
lem task open SLUG --ask "HIS WORDS" --part-of NAME
```

It refuses when NAME is not `queued` with its branch on origin, and when NAME is a part itself:
say its `why`. NAME then waits for this part too. The part's own session takes "The request"
(`stages/request.md`) as any task: its read, its interview or the fast track, and his yes to its
criteria. Its worktree starts from `feature/NAME`.

## The sync

`lem: NAME sync`, or a session opened because `sync`: the base moved while NAME waits for its
parts.

```bash
lem task sync NAME
```

It merges origin's base into `feature/NAME` by a merge commit, never a rebase, runs the settings'
`checks.setup` and then its checks on the merge, and pushes it. A setup that failed or was cut,
here or after a part's merge, stays due: the next sync or the feature's `base` runs it.

- *Exit 0*: say its `say` in one line.
- *`conflict`*: `spawn-builder` with the landing's builder brief (`stages/land.md`), the job "the
  repair of a conflict with the base", the feature's worktree, and as its paths the refusal's
  files and its fix: the merge stays in the worktree, and the builder commits it. Then run the
  sync again.
- *`red`*: the same brief, the job "the repair of a failed check", and as its paths the commands
  that failed with their output files. Then run the sync again.
- *`setup`*: the same brief and job, and as its paths the command, its exit and `setup.log`. Then
  run the sync again, which runs the setup again.
- *`lease`*, *`stopped`* or *`fetch`*: run the sync again, as its fix says.
- After two builders on the same failure, start no third. Tell the owner the refusal's `why` and
  `fix` in one line, mark this session as waiting for him (`mark-waiting`), and wait for his word.

Each other refusal names its fix: do it, and run the sync again. When the sync ran, write
`handoff.md` and close this session as a queued task's session does: `lem session close NAME --why
handoff --when-unselected` with `run-in-background`. NAME stays `queued`.

## The end

When the last part ended and no checks or test runs wait on this machine, the board's server gives
NAME its turn, `lem: NAME queue`, and its
session takes it as any queued task whose lead comes next: step 8 of "The request"
(`stages/request.md`), the standard
track from a complete request, and you are the lead of the end. A read keeps the parts in NAME's
`after`, where its landing finds them, and lifts the queue only once each part landed or was
answered. Behind a dropped part NAME waits for his word, as step 7 of "The request"
(`stages/request.md`) says; his
"start NAME now" (`stages/start.md`, "His word to build") keeps the parts too. An autonomous
NAME's session decides that part as the same step says: its read again keeps the parts, and the
dropped part holds NAME no more.

- The plan's criteria are his approval with the headings and the numbers of `criteria.md` in
  NAME's task directory, the file the split took: after a lead's split his approval has no
  headings. Under a part's criterion goes the test line of that part's plan, which
  `feature/NAME` holds.
- A fix's failing test, when the investigation names its commit, that no single part's criteria
  prove (a flow that only the joined parts pass) is the end's: cherry-pick it from `TYPE/NAME` onto `feature/NAME` as the end's first
  commit.
- The end's plan is its own, at the path `lem task plan-file NAME` gives (`NAME--end` in its
  name), and `lem task planned NAME` records it. A plan of the whole that `feature/NAME` holds
  after a split at his Build is the parts' map: build none of its tasks again.
- One task, "tests first": the tester's run 1 writes the tests of the whole-feature criteria, and
  then one builder builds what they show is missing, code only (`stages/build.md`). `feature/NAME`
  holds every part already, so the tester's brief says that a test may pass on the branch: each
  test must still fail on the base, and its report names those that fail on the branch and each
  criterion with `- no test` that the branch does not do yet. Either starts the builder; when the
  report names none, no builder starts. A criterion the build must change takes `lem decisions criterion`, as in every build.

The landing is `stages/land.md`, with these differences:

- `start` refuses `parts-open` while a part has not ended: each part lands, or the owner drops it.
- `base` merges origin's base into the branch, never a rebase. A conflict leaves the merge in the
  worktree, for the builder of a conflict with the base, as in "The sync".
- No polish pass: each part had its own.
- The review: `lem land read NAME` names `prompts/feature-review.md`. Start the review agent with
  the line of step 5 of `stages/land.md`, with `prompts/feature-review.md` in the place of
  `prompts/review.md`.
- The merge is the owner's alone, whatever the settings say: one squashed commit with the report's
  commit subject as `--message`. It refuses while an open pull request has `feature/NAME` as its
  base: tell the owner which one.
- After the merge: the tracker's "land" and the tick, then `clean`, which removes `feature/NAME`
  here and on origin.

## The ticks

When NAME holds a ticket (`ticket` in `lem task show NAME`), its plan of parts is one comment of
Lem's own on that ticket, with a box for each part. `load-skill` the skill `tracker.kind` names,
its "tick", for NAME: for a GitHub issue that is `lem issue tick NAME`. A tick at each of these
places:

- after the split;
- after each part's merge, in the part's session, at step 9 of `stages/land.md`;
- after NAME's own merge, beside the tracker's "land".

A tick writes the comment again from the records. A tick that a stop lost comes back at the next.

## The drop

`/lem drop NAME`: drop it as `stages/correct.md`, "drop", says. Each part that has not ended drops
with it, and each pull request stays open. Say its `say`: it names each open pull request and the
command that deletes the feature's branch on origin, `git push origin --delete feature/NAME`. That
command is the owner's: Lem never deletes the branch. GitHub's docs say that the deletion of a
branch closes its open pull requests; whether that takes in a part's pull request into the branch
is untested (the plan of 2026-11-27, section 5).
