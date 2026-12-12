# land-repair

Read this part when a step of `stages/land.md` from `base` to `propose` stops for a repair; after
it, take the step of `stages/land.md` that `lem land next SLUG` names.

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
conflict, when the plain rebase left out a commit whose patch the base holds, or when a command
fails, runs past its time limit or changes a file that is not built, the step undoes the rebase and
refuses `conflict` with the files; its why names a failed command and the file of its output.
`spawn-builder` with the brief at the end of `stages/land.md`, the job "the repair of a conflict
with the base", and as its paths what the refusal names: the branch to rebase onto, the rebase to
run, those files, and the command of each built file among them, which the fix names. Then run the
step again. Lem runs the plain rebase only; the refusal's rebase is the one that applies every
commit (`--reapply-cherry-picks`) when the plain one leaves out a commit whose patch the base
holds, and its why says so.

A command of the setup that fails refuses `setup`: its why says that the base came into the
worktree and names the command, its exit and `setup.log`, and the setup stays due until one
passes, so each next run of the step runs it again, whatever the base holds by then.
`spawn-builder` with the brief at the end of `stages/land.md`, the job "the repair of a failed
check", and as its paths the command, its exit and `setup.log`, as for a red run; then run the
step again. What only the owner can repair (the command in the settings, a tool the machine
lacks), the builder's reply names, and that goes to him in one line.

A rebase that leaves no commit of a change it could not show kept (the change sat only in a merge
commit) is refused `merge-only` with the tip before it and the `git reset --hard` that puts it
back: that goes to the owner. A rebase that git refuses or stops with no file in conflict (a hook
of git that refuses it, a lock of another git) is no builder's job: the step refuses `git-refused`
with git's words and keeps nothing. Tell the owner what git names, and run the step again once it
is gone. The step looks at the worktree after git's abort: when it is not as it was (a detached
HEAD, a rebase still in progress), it says so with the commands that put it back, and those go to
the owner too. A builder's own rebase that is still in progress stops the step before it starts
one (`rebase-in-progress`): the builder finishes it or ends it, as the fix names. A second rebase
of the tip that Lem's own rebase made, before anyone pushed it, is refused (`rebase-again`): git
may have left a commit out of the first. Its fix names the `git reset --hard` that puts the branch
back on the tip before Lem's rebase; that goes to the owner, since it moves the branch, and after
it the command runs again.

## Step 4

- a refusal `red`, `criteria` or `tracked-change` on the standard track, a refusal
  `criteria-differ` on either track, and a red run of the recheck of an approved task on either
  track (`stages/land-owner.md`): the repair builder below. For `criteria-differ` the builder puts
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

A check that fails is work, and a builder's. Before you start another builder for the same
failure, count the builders that worked on it. If two builders worked on it, start no third
builder and take the ladder when an approval stands through the recheck. Ask the owner only if a
criterion must change or the breaker applies. In other landings, run
`lem land checks SLUG --repair-limit` to put the block on the board, which sends it to his Inbox,
its one place. Say its `say` line, which names the thread's link and that he may type his answer
here, ask nothing more, and wait for his word. On his word, run
`lem task move SLUG ready --line "go on"` to lift the block.

With fewer than two builders on that failure, `spawn-builder` with the brief at the end of
`stages/land.md`, the job "the repair of a failed check", and as its paths what the refusal names
(the commands that failed with their output files, or the criterion and its test, or the criterion
whose words differ) and the task's plan. For a red command of the checks the builder runs the same
command on the base. A failure the change caused, it fixes and commits, and `lem land next SLUG`
names the checks again. A failure the base already has is not this task's to carry and not these
checks' to hide: open a task for the failing command ("Open the task" of `stages/new.md`, with no
talk). Run `lem task red-base SLUG --after REPAIR` for this task, tell the owner in one line that it
waits for the repair, and `run-in-background` with
`lem session wait REPAIR --until landed,dropped,answered`, REPAIR being the new task. When it ends
with `"gone": true`, that task's session is gone: open it again once,
`lem session open REPAIR --why dead`, and wait again. If the second session is gone, tell the owner
in one line that the repair session is gone again. Keep the hold and wait for his word. When the
repair lands, run `lem task move SLUG ready --line "the base is green again"` to lift the hold,
and start `lem land run SLUG` again: the block names the red run the base's, so the command takes
the landing on with what it carried. If the repair is dropped or answered, tell the owner in one
line and wait for his word before you lift the hold. Skipping or changing a command of the checks
is the owner's decision only.

## Step 5

- Before it publishes the brief, `lem land read SLUG` asks the Jev model once about each item the
  branch adds with `worth: no`, which a builder or the polish pass filed. When Jev reads one as
  over the bar, the read refuses one time (`jev-over`), names the item with its score, and
  publishes no brief. Look at the item again, or have a builder do it: an item it now calls over
  the bar becomes `worth: later` in a commit; an item it keeps under the bar keeps `worth: no` with
  its `Decided against:` line, which the read asks for again while it is missing. Then run
  `lem land next SLUG`: it names the checks after a commit, and then the read, which does not ask
  Jev about that item a second time. So the review reads each item's `worth` as it stays, and
  `propose` does not ask Jev about it again.
- *a must-fix*: when `next` names `read` again because the last review left a must-fix, or names
  `review-fix` after the owner answered Repair, the next read waits for the fix. After Repair,
  take the report from `next.paths`, which can name an archive. If Lem gives
  no report, put the stopped round's must-fix list from the task's record in the builder's brief.
  If the record gives only a count, recover its report before you start the builder.
  `spawn-builder` with the brief at the end of `stages/land.md`, the job "the fix of a review's
  findings", and as its paths the report when you have it (`reviews/review-N.md` for a usual
  repair), the task's plan, and each finding of the record outside the change that the review
  called `cheap`, by its id, its `where` and its title
  (`r1.3 src/app.py:load "the docstring says the opposite"`). It fixes each
  must-fix, and each should that is cheap, with a test for what was wrong only where rule 2 of
  "The rules of a test" in the tester's file gives one, and each cheap entry in a commit of its
  own, which it names in its reply by its id. Beside the must-fix, it deletes each test out of
  reach that the same review named (`out_of_reach`). Then `lem land next SLUG` names the checks
  and the next round, which is a round of the review tool at the least and reads both. After his repair at
  the review's stop, add to its paths each item its `next.why` names. The builder removes an item
  named there when it fixes that item's finding.
- *nobody answered*: that is no review. `next` names `read` once more: start the review agent on the
  new brief. A review agent that ended with no files of its own (it died, or hit a limit itself)
  wrote no record, and with none the attempt is not counted: you write the record at the brief's
  `record`,
  `{"attempt": N, "tip": TIP, "kind": FLOOR, "answered": [], "silent": [{"name": "the review agent", "why": WHAT ENDED IT}]}`,
  with N, TIP and FLOOR from the brief, and record it as step 5 of `stages/land.md` says. It makes
  no careful call, and the step takes it without one.

It is green when the last round left no must-fix and nothing changed after it but the commits it
covers (the trim of its tests out of reach, the items of `file`), and not green otherwise.

## Step 6

`propose` refuses each line under `## Left open` and `## Seen, not filed`, and on the fast track
each line before the notes' first heading, that has neither a bar call with its reason nor the
path of an item of the backlog folder that the tip holds or another open task's branch adds,
whoever wrote it, and names it (`no-bar-call`): give it a call and a reason, or have a builder file
it, then run the step again.

Then the step asks the Jev model once about each finding called under the bar that no earlier step
asked about: each `under:` line of those parts of the notes, and each item the branch adds with
`worth: no` that neither `lem land file` nor the review's read asked about (an item committed
after the second round, or one whose review passed before the read asked Jev). When Jev reads one
as over the bar, `propose` refuses one time (`jev-over`) and names it with its score. Look at the
finding again: change the `under:` of a notes line in the notes, or keep it with its reason; an
item stays as it is, with or without its `Decided against:` line. Neither is a commit: none comes
after the last review. Then run the step again: it does not ask Jev about that finding a second
time, and the line of each finding in the pull request's details ends with Jev's score, or with why Jev was
not asked (no key, no answer, too long, off in the settings, no bar in the file of rule 6). Jev's
read never stops the landing for good.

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

It refuses a request whose branch still holds the task's own item (`own-item`): a task started from
a backlog item of `docs/backlog/` (its record holds the item, `backlog_item` in `lem task show
SLUG`) did that item's whole work, and its branch removes the item, so that the merge takes it off
the base and off the board. A task that does less of it ran `lem task keep-item` at the approval of
its criteria (`SKILL.md`, "A task's backlog item leaves only with the item's whole work"), holds no
item, and the step refuses nothing for it. The polish pass and the fast track's builder remove it
first; when neither did, `spawn-builder` with the brief at the end of `stages/land.md`, the job
"the removal of the task's item", and as its path the item the refusal names. Then the checks and
this step again, as `next` names them: the removal is a commit, which the checks run on, and the
review still covers it when the builder changed nothing else. Nothing waits for the owner.

Last, it refuses a body of the pull request over GitHub's limit of 65,536 characters (`size`),
before the text is published, the branch pushed or the body sent: GitHub would refuse it and keep
nothing. The body is a short frame: the head, the results with the explainer pages, and one line
for each decision. The request, the criteria, the checks, the notes and each decision's story are
in the details beside it, which never go to GitHub, so only a head or decision lines past the limit
make the refusal. Its why gives the body's size, the limit and the body's largest part, by its
name: `the head`, `the results`, `Decided without a person` or `Decided with the owner`. The same
record and the same notes make the same body, so the step refuses again until that part is
shorter. The fold `Decided without a person` holds the lines of the notes' `## Decisions` after the
record's own, and the step prints the body once more without them. When that body fits, the
refusal puts no hold, and its fix says so: they are your notes: say the same in fewer words in
`notes.md` and run the step again; none of it is a commit. When that body is still over the limit,
the why says so: Lem's own lines, which it writes from the task's record, make the body too long,
and only a release of Lem makes them shorter. The step puts the hold of a release on the task
before it refuses, and its fix says that the task waits for a release of Lem after the one that
runs: say the refusal's why in one line, once, and wait as "A hold for the owner" of
`stages/land.md` says.

An edit of the body after the proposal (the merge review's lines, the line of a decision taken for
the owner later, `lem land merged`) adds its lines to the text GitHub holds, and is refused the
same way before it is sent: `text`, with a why that gives the size, its larger part (`the text on GitHub`
or `the merge's lines`) and what to cut. The merge's lines are each line the edit needs, those
GitHub holds already and those it adds, each with its line break; the rest is the text on GitHub.
A decision logged later passes that why on. The text waits on record, and the merge agent's call
to the owner waits with it. Do not give the same reply again, which makes the same body and the
same refusal. When the merge's lines alone fit, the cut is his, whichever part is larger: he
shortens the text on GitHub, his own words or a body an earlier release of Lem wrote, since no
proposal is due on an open pull request or after its merge. Tell him in one line, with the
refusal's why. The refusal's fix is then the step after his cut: before the merge,
`lem land next SLUG` and the step it gives; after it, `lem land merged SLUG`. When the merge's
lines alone are over the limit, no cut of his makes the body fit: what to cut says so, the edit
put the hold of a release on the task before it refused, and you run no step for the edit. Say
the refusal's why in one line, once, and wait as "A hold for the owner" of `stages/land.md` says.
After a newer Lem, the board's retry at its look at GitHub makes the edit again, or
`lem land merged SLUG` after GitHub's merge; a merge read that the refusal cut off is not on
record, and `lem land next SLUG` names `merge-review` again.
