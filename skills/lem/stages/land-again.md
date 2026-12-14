# land-again

Read this part when an `open` task lands again; its round takes the steps of `stages/land.md` from
`start`, as `lem land next SLUG` names them.

## Step 1

An `open` task lands again when a later step says so (a read of the moved base says another round,
the owner's approval, or the merge agent's read that says merge, stands on a moved base, GitHub
shows the pull request behind its base, GitHub refused the merge agent's merge for a conflict, a
commit hook changed the one commit): its reviews
and its pull request stay its own, and each new landing counts in the record's `relands`. That is
the one way back for it: `lem task may-start` refuses a lead for a task in `landing` or `open`, and
a change the owner asks for after the build is a new ask, but for his Repair at the merge call:
`lem land repair` takes it on the open task, and its builder's commit lands again by `start`
(`stages/land-owner.md`, step 7).

A task that was proposed before goes on with what its landing carried after a wait or a stop:
`start` keeps its record whole, and its reviews, its merge agent's read, the owner's standing merge
and the count of new landings stay, as with no wait between. Only a start over takes them:
`lem task move SLUG ready --start-over "WHY"`, where a refusal names it. Its reviews then stay on
the task's record as the landing's before, the new review starts at attempt 1, and the owner's
standing merge ends with "the landing started over: WHY"; tell him WHY in one line. Checks that
still cover the tip on the same base stay. When `start` then refuses for want of a command of the
checks, your one line says both.

## Step 2

A review carries over a rebase only when git's merge of the base and the tip before is clean and is
the new tip's tree. Otherwise the step goes on and keeps `unshown` on the record, its reason, which
names the paths and each commit the rebase left out: no review carries over it, `read` asks for a
read because nobody reviewed what changed after it, and `propose` ends the owner's merge with
`unshown`, unless git's merge of the tip he approved onto the new base is the new tip's tree
(`stages/land-owner.md`).

## Step 6

When `lem land next SLUG` names the merge instead of `merge-review`, the read of the tip proposed
before carried onto this one (step 7 below says when), and no merge agent starts: the board's
server merges it, for the merge agent's `merge` or for the owner's merge that stands, as step 8
below says of a new landing. A carried read that calls the owner, with no merge of his that stands,
waits for him as `stages/land-owner.md` says: "Waits for you" shows "Read the merge review".

## Step 7

- It names `start`: the read said `Base: another round.` Nothing merges, and the owner is not
  asked. Tell him in one line that the task is checked again on the new base, with the read's `why`.
  When the read's verdict is `merge`, that round is the board server's run once the task holds the
  front of the merge line (`stages/land-owner.md`): take its steps only where `lem land next SLUG`
  gives them to you, with `actor` `session`.
- It names `lem land gap SLUG`: the read calls the owner only to name a gap a builder can close
  (a missing test, a test that asserts less than its criterion), in a careful change,
  nothing else makes him merge, and the task had no gap round yet; in any other change a call with
  a gap is his, as any call. Run it: it writes the task's one gap round on its record, and the
  start of its builder's span, and its `next` starts a builder with the job "the close of a gap":
  the `paths` line of its brief (at the end of `stages/land.md`) gives the review's path from
  `paths` and the gap's sentence from `why`. Tell the owner in one line that a builder closes the
  gap the merge agent named, with that sentence; "Waits for you" shows no merge for him
  while the span is open. When the builder replies with a commit, `lem land next SLUG` names
  `start` for the moved tip: run `lem land start SLUG` first, and only then end its span,
  `lem task span SLUG builder end --job "the close of a gap"`. Then run the rest of
  the new round as for a moved tip (`base`, `checks`, the review that is due, `propose`), and
  the new tip gets its review whatever rounds came before the gap, and a fresh merge agent's
  read. When the builder replies with no commit, end its span first, and then do what
  `lem land next SLUG` names: the owner's wait, which a move of origin's base meanwhile keeps, as
  `stages/land-owner.md` says, or a new round when it names one. A builder that ends with no commit
  and a second gap of the same task are the owner's, as for any call: never a second builder.
  A session that finds the gap's span open with no builder of its own at work runs
  `lem land start SLUG` first when `lem land next SLUG` names `start`, and then ends the span;
  otherwise it ends the span and does what `lem land next SLUG` names. When origin's base moves
  with no conflict before the gap round starts, the read that names the gap stays in force on the
  new base: no merge agent reads the tip again. While the gap's builder works, the board's server
  sends no wake for it; with no builder at work and no turn of yours that runs, it wakes you once
  for that tip and that base. `lem land next SLUG --record` then says that the base moved since
  the read, and `lem land next SLUG`, which reads the base as it is now, names `lem land gap SLUG`
  again (`prompts/session.md`, "A wake-up").

On a moved base, a second answer of that brief that cannot be recorded is recorded as
`another round`, with that reason as its `why`: the checks decide, and the owner is not asked.

A proposal made again keeps the merge read of the tip proposed before in three cases, each with no
commit after it: a rebase that met no conflict and kept the review, an open must-fix of it too
(another round on a moved base, or a conflict (`stages/conflict.md`) that git rebased by itself); a
rebase of the tip the owner approved, while his approval stands after the new proposal, or of a tip
whose newest read says merge, while no approval of his ended at the new proposal, when git's merge
of that tip onto the new base is clean and is the new tip's tree, whether or not a review carries
over it; and a builder's resolution of a conflict, or the step's rebuild of its built
files, whose one read found nothing (no must-fix, no should, no nit), on a request that no call
makes careful, neither a reason of `careful` now nor the newest round's call. Then the proposal on
the task's record says `merge_review: carried`, a read of the new tip that names the one it
`carried_from` is on the record, who merges is worked out again from the rules as they are now (a
request that became not green calls the owner), and `lem land next SLUG` names the merge as after
step 7. Start no merge agent then. Any other new proposal gets a fresh read (a builder's commit, a
read of the resolution that found something, did not answer or did not run, a careful request, a
review that does not cover the change and no approval of his that carries the read, no read of the
earlier tip with a verdict on record): `next` names `merge-review`, since a read of an earlier tip
counts for nothing.

## Step 8

- *GitHub refused the merge because the head is behind its base* (`behind`), under a rule of
  the base branch that wants the branch up to date with it: the step keeps no refusal and no
  intent, so nothing waits for the owner, and `lem land next SLUG` names a new round, as it does
  before any merge while GitHub shows the pull request behind: `start`, `base` onto the newest
  base, `checks`, the review that is due and `propose`. For a task whose approval of the owner or
  read that says merge holds the front of the merge line, that round is the board server's run
  (`stages/land-owner.md`). When the merge was the owner's own word, his approval stands for the
  tip he saw, as for Lem's refusal for a moved base, and the new round's green run merges with no
  second approval, at the front of the merge line; tell him in one line that his approval stands
  and the task is checked again on the new base. For the merge agent's merge, tell him nothing.
  The round of a repair, after its one look at the newest base, takes no rebase for `behind`: the
  move waits for the front's run (`stages/land-repair.md`).
- *GitHub refused the merge agent's merge for a conflict with the base* (GitHub's line names a
  conflict): the step keeps GitHub's line for the tip, its fix names `lem land start SLUG`, and
  nothing waits for the owner. Nobody merges that tip: `lem land next SLUG` names `start`, a
  new round onto the base with GitHub's line in its why, and the round is the one
  `stages/conflict.md` takes when GitHub calls the pull request conflicting. Read that file now
  and follow it; `lem land start SLUG` starts the same round with `--conflicting` or without
  it. `base` puts a tip that does not hold origin's base onto it, whatever passed run covers
  the tip, and a builder resolves a conflict the rebase meets (step 2, `stages/land-repair.md`).
  The new proposal clears the refusal of the old tip.
- *the base moved after the checks ran* (`base`): `lem land next SLUG` names what comes
  next. For a standing approval, and for the merge agent's merge, whose read of the tip says
  merge, it names a new round of the checks when the task holds the front of the merge line, and
  a wait behind the task at the front otherwise: for these, Lem refuses any move of the base
  commit since the checks, also one to the same tree and one that a safe read covers. At the
  front the board's server takes that round (`stages/land-owner.md`), and no merge agent reads the
  tip again: its read goes on to the rebased tip when git's merge of the tip onto the new base is
  the rebased tip's tree.
  Tell the owner nothing of a refusal of the merge agent's merge: it is no row of "Waits for you".
  When `lem land next SLUG` gives the round to you, or the newest read of the tip said
  `Base: another round.`, whose refusal a new landing alone answers, and `merge-review` refuses a
  new brief of that tip (`another-round`): `start`, `base` and `checks` again on the new base, as
  `lem land next SLUG` names them with `actor` `session`, then step 5, where a
  rebase that met no conflict keeps the review, since the task's own diff is the same, then
  `propose`. Then `lem land next SLUG` says what follows: the merge, by the server, for the
  merge agent's `merge` or for his merge that stands, with no merge agent again; or
  `merge-review`, step 7 again. A tip that already held the new base takes no rebase and stays
  the tip: once its checks pass on that base, `merge-review` is due, and a fresh merge agent
  reads it there as on a base that did not move. Tell him in one line that the task is checked
  again on the new base, and nothing more. Each new landing of an open task is counted (`relands`
  of the record, and a `land-again` entry), and the merge agent reads the count; nothing bounds
  it. Only a merge call of Lem's meets this: a pull request he merges on GitHub himself is checked
  by nobody again (`stages/conflict.md`).
- *the tip is not the commit that was proposed* (`tip`): the steps of a new landing again,
  `start`, `base`, `checks`, the review that is due and `propose`, as `next` names them.
- *the definitions of the checks changed* since they ran (`checks-changed`): the checks again,
  as `next` names them, before the merge.
