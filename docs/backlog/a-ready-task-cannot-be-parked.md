---
worth: later
where: src/lem/model/task/holds.py:park_refusal
added: 2026-11-28
---
# A ready task cannot be parked

On the Mac mini, in the workspace `two-mac-trial`, the task `two-mac-jump` was `ready`, and its
landing could not reach GitHub. The owner wanted to put it aside. `lem task park two-mac-jump`
refuses a task in `ready` ("its build is done: its landing goes on, or the owner drops it"), so
the owner dropped it, with the line "the owner stopped the trial here: the landing cannot reach
GitHub and has no checks, and a ready task cannot be parked".

What a reader would get wrong: the drop is no way back. A drop keeps a branch with commits of its
own (`stages/correct.md`), but `/lem resume` goes on from a dropped task only when a breaker waited
or the release stop held it. This one had neither, so `dropped` in `src/lem/app/tasks/resume.py`
refuses it ("was dropped with no breaker that waits and its handoff beside it, so there is no talk
to go back to") and names a new ask
(`test_a_dropped_task_with_no_breaker_that_waits_is_refused_with_its_ask`). The built work comes
back only by hand.

The refusal of the park is the stated rule of `park_refusal` and of `stages/park.md`, and the rule
already has the way out: `park_refusal` looks at the hold before the status, so a `ready` task
that a hold keeps still (the owner's wait, a breaker, a block) is parked and resumed. This task had
no hold. GitHub's answer that it knows no such repository is the refusal `unknown-repo`
(`src/lem/adapters/forge_gh_origin.py`), and a refusal of the landing writes no hold: only
`no-checks` writes a block (`src/lem/app/landing/start.py`).

Options:

- (a) Nothing: the owner drops such a task, and a new ask builds it again or names the old branch.
  Cost: the build, a second time.
- (b) A forge that does not know the repository blocks the landing, as the ruling "a machine
  failure is `blocked`" says, and the task is then parked and resumed by the rules of today. Cost:
  one more refusal that writes a block, and its journey case beside
  `tests/journeys/landing/test_no_github.py`.
- (c) `/lem resume` of a dropped task with commits of its own and no breaker goes on from its
  branch as a new request, as it does from a release stop (`goes_on.as_request`). Cost: a second
  way into the resume, for every dropped task that has a branch.
- (d) `park_refusal` takes a plain `ready` task. Cost: the rule "its landing goes on, or the owner
  drops it" goes, and a parked task may hold a landing that began.

Recommendation: (b). The unknown that settles the `later`: whether a built task whose landing
cannot go on is met outside this trial, on a machine that reaches GitHub. One such task settles it.

Seen by the owner in the two-Mac trial, 2026-11-28. Read again on 2026-11-30 in a maintaining
session, with Astra: the first reason, that the drop "keeps the branch for `/lem resume`", did not
hold for a task with no breaker.
