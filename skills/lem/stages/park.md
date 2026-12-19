# `resume`

Read when the owner goes back to a task, `/lem resume [task]`, or says the same in plain words
("let's go back to the gift note"). Which task: as `stages/correct.md` says under "Which task", and
a dropped task with a breaker is the guess. Lem sets no task aside: his words to park one get the
one line of `commands.md`, "What his plain words reach". A task parked with a release before this one
still holds the hold `parked`, waits for nobody, gets no lead, and comes back here.

## resume

```bash
lem task resume SLUG
```

- **A parked task**, parked with a release before this one, is the same task again, with the hold
  it had before the park, in its own worktree: a breaker's wait, criteria for his yes, a step of
  his. A breaker that comes back offers his help, his start again and his drop, also when its
  document, written before, names a park (`stages/breaker.md`, "After it"). Then `lem session open SLUG --why owner`: its session
  reads the record, `handoff.md` and the breaker's document (`breaker-N.md`), so the talk goes on
  where it stopped.
  A parked task begun two or more releases back comes back the same way: no release stops a task.
  A park that the release stop of an older Lem replaced reads as that park again.
- **A dropped task** stays dropped. The command opens a new task from it, with the next free
  number, `SLUG-2` (then `-3`): its branch `TYPE/SLUG-2` is cut from the tip of the old branch, so
  the commits come with it; its task directory gets the old one's request, criteria, handoff and
  breaker document, and a brief whose `task`, `branch`, `worktree` and `task directory` lines are
  its own; its record keeps the release the old one began on and names the old slug
  (`resumed_from`); its worktree is made; and its hold is the breaker that waited, with the line
  `resumed from SLUG, which was dropped`. Then
  its session opens as for a parked task, with the new slug. A dropped task with no breaker that waits, and no release stop of an older Lem, has
  no talk to go back to, and the command says that a new ask does it; a dropped task resumed once is not
  resumed again (the command names the task it went on in). Nor is a dropped task whose journal
  an earlier release of Lem folded into one summary entry past `state.keep_days`: its handoff, the
  personas' read and its decisions but the changes to its criteria went with it, so the command
  refuses before it makes anything, and its message ends with the line of the new ask, `/lem` and
  the dropped task's ask (`ask` in `lem task show SLUG`), which you give the owner. A dropped task
  that nobody resumed goes whole past `state.keep_days`, and the command then refuses `no-task`:
  tell the owner that `/lem` and his request start a new task. The plan comes with the branch under
  the old slug's name: `lem task plan-file SLUG-2` gives it as `found`, and `lem criteria show
  SLUG-2` reads it, until its lead writes a plan of the new name.
- **A dropped task the release stop of an older Lem blocked** (dropped from the hold `release`,
  which Lem 0.4.28 and the releases before it put on a task begun two releases back; no release
  puts it now) needs no breaker and no `handoff.md`: it goes on as a new request on this release, `SLUG-2`. Its
  branch `TYPE/SLUG-2` is cut from the branch the stop named, with the type of that branch's name;
  when git no longer has that branch, or the stop named none, the result gives `branch` null and
  the missing name as `missing`, and the new task starts from the base. Its task directory gets the
  notes (its Markdown documents, each breaker's document, `media/` and the ticket's files) and the
  ask; its record is new, on this release, and names the old slug (`resumed_from`), with nothing
  of the old record and no worktree: those are an older Lem's. Then run the `next` its result names, `lem session open SLUG-2
  --why new`: the new session takes the shape anew from the notes (`stages/request.md`, "The
  request"), and the owner approves the criteria once more.

Say its `say` in one line: what came back, and the session where he talks it through.
