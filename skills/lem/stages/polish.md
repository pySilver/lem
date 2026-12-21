# The polish pass

Step 3 of `stages/land.md`, on the standard track.

The task's own work is done, so this is the one moment for what it left around it, before the checks
and the review, so that the review reads the code as it will merge. Rules and reviews do not catch
what this pass catches: "Polishing step, sadly is unavoidable (most likely). I've tried many rules
etc but polishing step shows that there are some drifted comments, ugly code, leftovers and so on
always to be found" (the owner, 2026-11-16). `lem land polish SLUG` prints what the pass works on
and keeps the tip it starts at, and the board shows the pass from then on; keep its `result` as
`polish.json` in the task directory.
Before it keeps that tip, it takes the plan into the record as `checks` does (step 4 of
`stages/land.md`), so a test line the lead committed after the build's last `lem criteria record`
reaches the pass and its brief. A refusal there (`criteria-differ`, `track`, the other refusals of
that read) starts no pass: it goes to the repair builder of step 4 of `stages/land-repair.md`, as a
refusal of the checks does, and `lem land polish SLUG` runs again after it.
`spawn-builder` with the brief at the end of `stages/land.md`, the job "the polish pass", and as its
path that file. The builder looks for a short fixed list and nothing else, inside the task's own
commits (`prompts/landing-polish.md` has the list): a comment the change made false, a leftover, code that
works and reads badly, a document the change made false, and the defects outside the task that
`report.md` and the interview's `outside.md` name, each by the bar of rule 6 of the builder's
standing rules: one line of "Seen, not filed" when an open item names it, fixed in a commit of its
own when cheap, filed in the backlog with `worth: later` over the bar, and under it one line of
"Seen, not filed" in the form `` - `PLACE`: TITLE; under: REASON ``, which the review's read gives
the Jev model before the review reads the tip; it files no `worth: no` item. Before each item it files, it runs `lem land alike SLUG` and reads the items that may
hold the same defect; an item that `alike` names from another open task's branch is an open item
too, a line of "Seen, not filed" with its path and that task's slug; an item that says `worth:
no` of a defect it calls over the bar gets a new `worth: later` item beside it that names it. And the item the task
was started from, `item` in `polish.json`, which it removes. It changes no behavior. Then `lem land polish SLUG --done` checks what it committed. Its check of the criteria takes a place
of the machine after the gate's wait, as the checks take one (step 4 of `stages/land.md`), only
when the criteria name a test; with none, it waits for no place, and still checks the criteria
against the plan and records that they held with no test run. It
refuses a worktree with changes nobody committed (`dirty`), a branch that no longer holds the tip
the pass started at (`rewritten`), a change of a criterion's test file or of the plan other than
the repair of a test the base broke (`frozen`), tests of the criteria that no longer pass on the
branch and fail on the base commit (`criteria`), and tests of the criteria that fail at the tip
the pass started at too, which the base broke and not the pass (`base-broke`). A `base-broke` goes
to the repair builder of step 4 of `stages/land-repair.md`, and not to a builder of the pass; so
does a `criteria` or a `frozen` of a `--done` after that builder's repair of a named test, inside
the same count of two builders, since a builder of the pass may not change a criterion's test. Any
other refusal goes back to a builder with the same job and the refusal's `why` and `fix`. Otherwise it keeps the pass on the task's record, with its run of the criteria's tests, which `checks` takes in place of its own while that run's
inputs stay the same (step 4 of `stages/land.md`), and the checks of the pull request's details say how many
commits it made and how many items it filed. The pass
runs once for a task, here, and never after each task of a plan; a builder of a later job of this
landing has the same list in its brief. So when the landing comes back from a later step,
`lem land next SLUG` names the step after this one while the tip still holds the pass. `checks` refuses a
task on the standard track with no pass on the tip it checks. A rewrite of the branch after the pass asks for the
pass again, and so does a rebase of `base` in which git leaves out one of the branch's commits:
`checks` says so.

Read `report.md` again after the pass: its builder brought it up to what it did, the documents it
corrected, and its three lists of the defects outside the task, "Fixed on the way", "Seen, not
filed" and "Filed in the backlog". When its agent refused it the write, its
reply holds the report's text instead, and you write `report.md` from it word for word.
A page the pass corrected whose docs rules ask for a look, and that its report does not give as
`Looked at:`, you look at before `checks`, as `prompts/session.md`, "When a worker cannot read its
brief or run a check", says.
