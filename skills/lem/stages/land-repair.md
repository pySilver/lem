# land-repair

Read this part when a step of `stages/land.md` from `base` to `propose` stops for a repair; after
it, take the step of `stages/land.md` that `lem land next SLUG` names. Each `spawn-builder` here
takes the brief at the end of `stages/land.md`, with the job and the paths its paragraph names.

A repair after a run on a moved base stopped (a red run of a task the owner approved, or a stop of
the board server's run at the front of the merge line for a conflict, a changed tree or a red run,
`stages/land-owner.md`) takes origin's base as it is then before its next run of the checks:
`base` rebases onto it, again when the base moves before the run starts, and after a passed run
the round takes no move of the base, conflicting or not, and GitHub's `BEHIND` asks none either.
The next move waits for the front's run, when the task holds the front again.

## Step 2

A commit on origin's task branch that Lem did not push (a teammate's suggestion on the pull request)
stops the step (`teammate`), with each such commit named. Nothing is pushed over it: the refusal
names the commands that bring it into the task's worktree: `git -C WORKTREE fetch origin`, then
`git -C WORKTREE rebase --no-update-refs origin/BRANCH`, `BRANCH` the task's branch, since with
git's `rebase.updateRefs` on, a plain rebase moves each other branch that points into the task's
commits; for a feature's branch, `git -C WORKTREE pull --no-rebase origin BRANCH`. After it,
`lem land next SLUG` names the step, and the commit is then part of the change, with its checks and
a read. `propose` asks the same before its push.

A conflict is where two tasks on the same files meet, and it is not yours to resolve. For any other
conflict, when the plain rebase, the only one Lem runs, left out a commit whose patch the base
holds, or when a command fails, runs past its time limit or changes a file that is not built, the
step undoes the rebase and refuses `conflict` with the files; its why names a failed command and
the file of its output. When the plain rebase left out a commit, the refusal's rebase is the one
that applies every commit (`--reapply-cherry-picks`), and its why says so. `spawn-builder` with the
job "the repair of a conflict with the base", and as its paths what the refusal names: the branch
to rebase onto, the rebase to run, those files, and the command of each built file among them,
which the fix names. Then run the step again.

A command of the setup that fails refuses `setup`: its why says that the base came into the
worktree and names the command, its exit and `setup.log`, and the setup stays due until one passes,
whatever the base holds by then. `spawn-builder` with the job "the repair of a failed check", and
as its paths the command, its exit and `setup.log`; then run the step again. What only the owner
can repair (the command in the settings, a tool the machine lacks), the builder's reply names, and
that goes to him in one line.

A rebase that leaves no commit of a change it could not show kept (the change sat only in a merge
commit) is refused `merge-only` with the tip before it and the `git reset --hard` that puts it
back: that goes to the owner. A rebase that git refuses or stops with no file in conflict (a hook
of git that refuses it, a lock of another git) is no builder's job: the step refuses `git-refused`
with git's words and keeps nothing. Tell the owner what git names, and run the step again once it
is gone. When the worktree after git's abort is not as it was (a detached HEAD, a rebase still in
progress), the step says so with the commands that put it back, and those go to the owner too. A
builder's own rebase that is still in progress stops the step before it starts one
(`rebase-in-progress`): the builder finishes it or ends it, as the fix names. A second rebase of
the tip that Lem's own rebase made, before anyone pushed it, is refused (`rebase-again`). Its fix
names the `git reset --hard` that puts the branch back on the tip before Lem's rebase; that goes to
the owner, and after it the command runs again.

## Step 4

- a refusal `red`, `criteria` or `tracked-change` on the standard track, a refusal
  `criteria-differ` on either track, and a red run on a moved base of a task the owner approved or
  the merge agent cleared, the board server's or yours, on either track (`stages/land-owner.md`):
  the repair builder below. For `criteria-differ` the builder puts
  each criterion's words back to the approved ones with each recorded change (`lem decisions
  changes SLUG` gives them) and changes no criterion; a criterion that must change is the owner's,
  as below. A `criteria` refusal whose why says that a git of the run failed is no builder's: the
  run put the hold of the owner's step on the task, and its fix names his step and his go on
  ("A hold for the owner" of `stages/land.md`);
- a refusal `base-broke`, from `lem land polish SLUG --done` or from the checks: the repair builder
  below, with the named tests, their criteria and the base commit as its paths; then
  `lem land next SLUG` names the step again. The count of two builders and `--repair-limit` below
  hold for it as for a failed check, also when it came from `--done`. A `criteria` or a `frozen`
  of the `--done` after its repair comes back to it, with that refusal's `why` and `fix`, and
  counts as its next builder;
- a refusal `stopped`: nothing, since the word that stopped them (a drop, a track change, "stop
  the checks") says what comes next;
- a refusal `contract-moved`: the criteria changed while the checks ran, and nothing needs a
  repair: take the step `lem land next SLUG` names with its own command, the checks with
  `run-in-background`.

"stop the checks", in the owner's words, is `lem land checks SLUG --stop`; the landing then waits
for his next word. The stop holds on its tip: `lem land run` takes no `base` and no `checks` there
again, and says so in `held`. His word to go on is one command, `lem land run SLUG --go-on` with
`run-in-background`: it takes the base first when origin's base moved, then the checks; for a
feature or a part of one, take the steps `lem land next SLUG` names, one by one. A repair's new
commit runs as usual.

A check that fails is work, and a builder's. Before you start another builder for the same failure,
count the builders that worked on it. If two did, start no third, and take the ladder when an
approval stands through the run on a moved base. Ask the owner only if a criterion must change or
the breaker applies. In other landings, run `lem land checks SLUG --repair-limit` to put the block
on the board, which sends it to his Inbox. Say its `say` line, ask nothing more, and wait for his
word. On his word, run `lem task move SLUG ready --line "go on"` to lift the block. When his
word raises a threshold of the checks, log it first, `lem decisions log SLUG --by owner --what
"THRESHOLD" --chose "NEW" --why "his word" --words "HIS WORDS"` with `--typed` or `--reply` as
its proof, and start one more repair builder whose brief names that decision by its number.

With fewer than two builders on that failure, `spawn-builder` with the job "the repair of a failed
check", and as its paths what the refusal names (the commands that failed with their output files,
or the criterion and its test, or the criterion whose words differ) and the task's plan. For a red
command of the checks the builder runs the same command on the base. A failure the change caused,
it fixes and commits, and `lem land next SLUG` names the checks again. A failure the base already
has is not this task's to carry: open a task for the failing command ("Open the task" of
`stages/new.md`, with no talk). Run `lem task red-base SLUG --after REPAIR` for this task, tell the
owner in one line that it waits for the repair, and `run-in-background` with
`lem session wait REPAIR --until landed,dropped,answered`, REPAIR being the new task. When it ends
with `"gone": true`, open that task's session again once, `lem session open REPAIR --why dead`, and
wait again. If the second session is gone, tell the owner in one line that the repair session is
gone again. Keep the hold and wait for his word. When the repair lands, run
`lem task move SLUG ready --line "the base is green again"` to lift the hold, and start
`lem land run SLUG` again. If the repair is dropped or answered, tell the owner in one line and
wait for his word before you lift the hold. Skipping or changing a command of the checks is the
owner's decision only.

## Step 5

- Before it records an early read or publishes a brief, `lem land read SLUG` asks the Jev model
  once about each line under `## Seen, not filed` of the task's `report.md` that carries `under:`,
  a defect a builder or the polish pass gave no item, and about each item the branch adds with
  `worth: no`, which only a person files. When Jev reads one as over the bar, the read refuses
  once (`jev-over`) and names the line or the item with its score. Look at it
  again, or have a builder do it. For a line: file a `worth: later` item for its defect in a
  commit and take the line out of `## Seen, not filed` of `report.md`, or keep the line with its
  reason. For an item: one now called over the bar becomes `worth: later` in a commit; one kept
  under the bar keeps `worth: no` with its `Decided against:` line, which the read asks for again
  while it is missing. Then run `lem land next SLUG`: it names the checks after a commit, and then
  the read, which does not ask Jev about that line or item a second time. The same lines reach the
  review as `seen` in its inputs. A `report.md` whose code block never closes stops the read
  (`report-fence`): close the fence, then run the read again (Lem keeps an earlier
  `--limited`). After either refusal, take the read's answer by step 5 of `stages/land.md`, the
  record or the brief.
- *a must-fix*: when `next` names `read` again because the last review left a must-fix, or names
  `review-fix` after the owner answered Repair, the next read waits for the fix. After Repair,
  take the report from `next.paths`, which can name an archive. If Lem gives no report, put the
  stopped round's must-fix list from the task's record in the builder's brief. If the record gives
  only a count, recover its report before you start the builder. `spawn-builder` with the job "the
  fix of a review's findings", and as its paths the report when you have it
  (`reviews/review-N.md` for a usual repair), the task's plan, and each finding of the record
  outside the change that the review called `cheap`, by its id, its `where` and its title
  (`r1.3 src/app.py:load "the docstring says the opposite"`). For each must-fix, it names the
  rule the must-fix breaks, searches every place of that rule in the branch, fixes each place that
  breaks it, and lists the rule, its search and its places as a block in the message of each
  commit that fixes one (`landing-findings.md`, step 1): you write no list, and the next round
  gets the blocks from the commits. It fixes each should that is cheap too, with a test for what
  was wrong only where rule 2 of "The rules of a test" in the tester's file gives one, and each
  cheap entry in a commit of its own, which it names in its reply by its id. Beside the must-fix, it deletes each test out of reach that the same review
  named (`out_of_reach`), and only a row's lines where the entry names a row (`test_x[ID]`). Then `lem land next SLUG` names the checks and the next round, which is a
  round of the review tool at the least and reads both. After his repair at the review's stop, add
  to its paths each item its `next.why` names, and give the brief the line `owner's repair` with
  that `next.why` word for word: the review's proposed fixes and his note, or the line that he gave
  none. The builder removes an item named there when it fixes that item's finding.
  Before its first edit, the builder judges the fix of each must-fix (`landing-findings.md`). A
  reply that opens with `Out of scope: REASON` made no edit: the owner decides that round, and
  you ask him nothing. Before the stop, run `lem land scope SLUG --round N --why "REASON"`, N the
  round of the review it fixed: `lem land next SLUG` then names `propose`, not green with that
  reason, and the merge agent's call names it. After his Repair at the stop, and for any fix
  builder of that Repair that committed nothing, run `lem land repair SLUG --none "REASON"` with
  its reason: that ends his Repair and the builder's span, and the stop's question goes back to
  him with the reason.
- *nobody answered*: that is no review. When `next` names `read` once more, take step 5 of
  `stages/land.md`. A review agent that ended with no files of its own (it died, or hit a limit itself)
  wrote no record: you write the record at the brief's `record`,
  `{"attempt": N, "tip": TIP, "kind": FLOOR, "answered": [], "silent": [{"name": "the review agent", "why": WHAT ENDED IT}]}`,
  with N, TIP and FLOOR from the brief, and record it as step 5 of `stages/land.md` says. It makes
  no careful call, and the step takes it without one.

## Step 6

`propose` refuses each line under `## Left open` and `## Seen, not filed`, and on the fast track
each line before the notes' first heading, that has neither a bar call with its reason nor the
path of an item of the backlog folder that the tip holds or another open task's branch adds,
whoever wrote it, and names it (`no-bar-call`): give it a call and a reason, or have a builder file
it, then run the step again.

Then the step asks the Jev model once about each finding called under the bar that no earlier step
asked about: each `under:` line of those parts of the notes (a line of `report.md` copied word for
word was asked about at the review's read), and each item the branch adds with `worth: no` that
the review's read did not ask about (an item committed after the second round, or one whose review
passed before the read asked Jev). When Jev reads one
as over the bar, `propose` refuses one time (`jev-over`) and names it with its score. Look at the
finding again: change the `under:` of a notes line in the notes, or keep it with its reason; an
item stays as it is, with or without its `Decided against:` line. Neither is a commit. Then run the
step again: it does not ask Jev about that finding a second time, and the line of each finding in
the pull request's details ends with Jev's score, or with why Jev was not asked (no key, no answer,
too long, off in the settings, no bar in the file of rule 6).

The step refuses while a breaker of the task waits for the owner (`breaker`): a `ready` was written
over it, and the task goes back to its breaker, in the build (`prompts/session.md`, "A change of
phase"). It refuses a task whose record holds a decision that Lem of the release before took for
the owner with no answer of his, while a line of its event's document `event-N.md` still holds
`<!-- lem: write this part -->`, or the document is not there (`event-document`): write those
parts in the task's folder (what was built on that decision, the cost of each other option now),
and run the step again; such a request is not green and its merge is the owner's. It refuses a
request whose plan called for a plan talk (its own `careful: yes`, or more than three tasks) and
whose record holds no plan talk (`plan-talk`): its lead skipped the talk (`stages/talk.md`). Move
it with `lem task move SLUG planned --line "needs a session: careful"` (or `--line "needs a
session: large, N tasks"`) and hand the task back to the build, whose lead holds the talk
(`stages/plan.md`, step 3). A request that became careful after its plan, by the owner's word, by
the review's call or by its edit of `.lem/settings.toml`, had no talk due; it gets the full set,
and its text says that it had no talk and why.

It refuses a request whose newest read of its criteria had no answer and was the first such read in
a row (`criteria-silent`): the read is started once more (`stages/interview.md`, step 5). After a
second read with no answer the request is proposed, not green, with "the criteria were not read"
first.

It refuses a request whose branch still holds the task's own item (`own-item`), the backlog item of
`docs/backlog/` its record holds (`backlog_item` in `lem task show SLUG`); a task that ran
`lem task keep-item` holds none (`SKILL.md`, "A task's backlog item leaves only with the item's
whole work"), and the step refuses nothing for it. The polish pass and the fast track's builder
remove it first; when neither did, `spawn-builder` with the job "the removal of the task's item",
and as its path the item the refusal names. Then the checks and this step again, as `next` names
them; the review still covers the removal when the builder changed nothing else. Nothing waits for
the owner.

Last, it refuses a body of the pull request over GitHub's limit of 65,536 characters (`size`),
before the text is published, the branch pushed or the body sent. The fold `Decided without a person` holds the lines of
the notes' `## Decisions` after the record's own, and the step prints the body once more without
them. When that body fits, the refusal puts no hold, and its fix says so: they are your notes: say
the same in fewer words in `notes.md` and run the step again; none of it is a commit. When that
body is still over the limit, the why says so: Lem's own lines, which it writes from the task's
record, make the body too long, and only a release of Lem makes them shorter. The step puts the
hold of a release on the task before it refuses, and its fix says that the task waits for a
release of Lem after the one that runs: say the refusal's why in one line, once, and wait as "A
hold for the owner" of `stages/land.md` says.

An edit of the body after the proposal (the merge review's lines, the line of a decision taken for
the owner later, `lem land merged`) adds its lines to the text GitHub holds, and is refused the
same way before it is sent: `text`, with a why that gives the size, its larger part
(`the text on GitHub` or `the merge's lines`) and what to cut. A decision logged later passes that why on. The text waits on record, and the
merge agent's call to the owner waits with it. Do not give the same reply again: it makes the same
refusal. When the merge's lines alone fit, the cut is his, whichever part is larger: he shortens
the text on GitHub, his own words or a body an earlier release of Lem wrote. Tell him in one line,
with the refusal's why. The refusal's fix is then the step after his cut: before the merge,
`lem land next SLUG` and the step it gives; after it, `lem land merged SLUG`. When the merge's
lines alone are over the limit, no cut of his makes the body fit: what to cut says so, the edit
put the hold of a release on the task before it refused, and you run no step for the edit. Say
the refusal's why in one line, once, and wait as "A hold for the owner" of `stages/land.md` says.
After a newer Lem, the board's retry at its look at GitHub makes the edit again, or
`lem land merged SLUG` after GitHub's merge; a merge read that the refusal cut off is not on
record, and `lem land next SLUG` names `merge-review` again.
