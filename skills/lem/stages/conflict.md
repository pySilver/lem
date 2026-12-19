# A pull request that became conflicting

A part of `stages/land.md`, read only when GitHub calls this task's open pull request conflicting,
refuses the merge agent's merge of its proposed tip for a conflict (step 8 of
`stages/land-again.md`), or the board server's run at the front of the merge line met a conflict
in its rebase (`stages/land-owner.md`). Each step it names is a step of `stages/land.md`.

After another task's merge, GitHub may call this task's pull request conflicting: `conflict` names
it in `lem waiting --task SLUG`, and the board's server wakes this session (`lem: SLUG conflict`),
or opens one for it. Bring it onto the base at once, and tell the owner the `why` in one line
first: the settings he approved are his word for this push. A pull request that is not conflicting
stays as it is: GitHub merges it as it is, and `/lem land` for it meets the moved base at step 8.
Run `lem land start SLUG --conflicting` first. While the owner's repair of the proposed tip at
the merge call runs and its builder committed nothing, no round of that tip starts, and Lem
refuses this start with the code `repair`: the server wakes no session for the conflict then, and
wakes it once more when the repair ends with no commit (`stages/land-owner.md`, step 7). Then
use `lem land next SLUG` to find each step that is due. When the server's run met the conflict,
it undid its rebase, pushed nothing, and woke you with `lem: SLUG conflict`; its round is
started already (the task is `landing`), so run no `lem land start`: `lem land next SLUG` names
`base`, whose refusal names the builder. The task gave up the front, and that round's `base` takes
origin's base as it is then once (`stages/land-repair.md`).

- `base`. A conflict in built files alone is rebuilt by the step with their commands, as step 2
  says (unless the plain rebase left out a commit of the change), and needs no builder. Any other
  conflict is step 2: a builder resolves it, and `base` runs again, finds the builder's rebase,
  and keeps the polish pass.
- `checks` on the new base; a red one is step 4.
- `lem land read SLUG` publishes the brief of one read of what the resolution changed
  (`resolution` and `range_diff` in the brief), or the full set for a careful request; start it as
  step 5 says. That read is no round. A finding of it is a review's finding like any other: its
  fix, and the round that `read` then asks for, are step 5, before `propose`, with its round
  limits: two rounds used, or a round ended as out of scope, go on to `propose`, not green, and a
  second round with a must-fix gets its fix and a third round first.
- `propose`, with the title of the last proposal (the pull request's title on GitHub, `pull.title`
  in the `result` of that `propose`) and `--notes "TASK_DIR/notes.md"`, where `TASK_DIR` is the task
  directory's full path. The step pushes with a lease and keeps the pull request. Its
  `say` is your one line to the owner, as it is. Then `lem land next SLUG`: when it names the
  merge (the read of the resolution found nothing, and no call makes the request careful), the
  merge review of the tip before carried onto the new one, as `stages/land-again.md` says: start
  no merge agent. When it names `merge-review`, step 7, a fresh merge agent's read of the new tip.
  When the owner's approval or the merge agent's read held the task's place in the merge line and
  carried to the new tip, the task comes back by its first authority, before each task approved or
  cleared after it. On a careful request whose merge was his, his approval does not carry: his
  merge question goes again (`stages/land-owner.md`), and his new approval ranks by his first.

The server wakes the session once for each head that conflicts, and once more after the owner's
repair of that head ends with no commit. While another task holds the front of the merge line, the
wake of a task whose owner's approval stands, or whose merge agent's read says merge, waits until
that task holds the front, so that its run on the new base takes its turn
(`stages/land-owner.md`, step 8). At the front, the server's own run meets the conflict first, and
its one wake is the conflict's.
