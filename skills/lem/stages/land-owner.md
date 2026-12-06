# land-owner

Read this part when steps 7 and 8 of `stages/land.md` give the merge to the owner; after it, step 9
of `stages/land.md`.

## Step 7

- It is a wait, with a why that the owner merges it: the merge waits for him. A task he said he
  reviews (`stages/correct.md`, "i-review") or sent alone (its "go-alone, with-me" and "busy,
  back"), a request that is not green, and every task where `branch.land` is `owner` (in the
  project's file or in the developer's own) always call him, whatever the agent found; so does a
  review whose verdict is `call` with no gap that `lem land gap` takes, and a second answer with no
  verdict on a base that did not move (`stages/land.md`, step 7). "Waits for you" shows "Read the
  merge review", and the review is the first card of the task on the board. His merge question has
  one place, the task's thread in his Inbox: say the `say` of `lem land merge-review`, the one line
  with the whole tip, its `why`, the thread's link and that he may type his answer here, and ask
  nothing more. Then run `lem land explainer SLUG`, for the explainer page of every merge that is
  his, whatever the reason. When its `next` starts a builder, `spawn-builder` with the brief at the
  end of `stages/land.md`, the job "the explainer page", and as its paths the page's path and the
  review, which `paths` gives, and the pull request, which `why` names. When the builder replies,
  run the command its `next` names: `--made` when the page is there, else `--missing "WHY"` with the
  builder's reason. When its `next` is `done`, its `why` says why no page is owed (the developer's
  `branch.explainer = false`, the skill not where the agent reads it, the page of that tip made or
  given up, or its time passed), and you start no builder. The page is no step of the landing: his
  merge is taken while it is made, and the board's server holds his Inbox question for it 20 minutes
  at most from the read (an unmeasured estimate), then sends it with the page or with a line that
  says why it is missing. A later read that calls him on a new tip owes a page of its own: run the
  command again then. Wait: his merge wakes this session (step 8 below). A fresh session for the
  wait would cost a fresh start and buy nothing. When origin's base moves with no conflict, the wait
  stays his: the newest read of the tip stays in force on the new base when its verdict is not
  `merge` (a call, or that second answer), or when the rules above make the merge his whatever the
  verdict. His rows in "Waits for you" and his Inbox question stay, `lem land next SLUG` names his
  merge, and you start no merge agent; his merge rebases the task onto the new base and runs the
  checks before it merges, as step 8 below says of Lem's refusal of his merge for a moved base.
  While GitHub shows the pull request behind its base under a rule that wants it up to date,
  `lem land next SLUG` names a new round instead (`stages/land-again.md`). A read of a tip that
  called him, but for a gap that `lem land gap` takes, keeps the merge of that tip his: a later read
  of that tip that says `merge`, on any base, gives it to the merge agent no more. A move that makes
  the pull request conflict takes `stages/conflict.md` instead, and his Inbox gets the conflict's
  note in place of his merge question.

## Step 8

When the owner says to land several tasks, run their `merge` steps one after another, in the order
he named them, or else the oldest proposal first.

**The front of the merge line.** Of the tasks whose owner's approval stands and waits in the line,
one in the `landing` of its recheck, or `open` after that recheck ended green, holds the front, and
else the oldest approval: a task `open`, or in the `landing` of its recheck, with no merge call on
record, no hold (a park, a block, a breaker, a question to the owner), no merge that GitHub holds in
its queue, no red run of its recheck that waits for its fix, no refusal of its proposed tip but
Lem's own for a moved base, and no run of its round that ended stopped with no run begun after it.
While one holds it, the board's server starts no merge of another task and wakes only the session of
the task at the front, and every `lem land merge` of another task, the merge agent's, the server's
and the owner's, is refused `front` under the merge lock, with the holder in its why. On a moved
base the holder's run on the new base keeps the front until it ends, and a green run keeps it until
the task merges or leaves the line; a merge outside Lem moves the base again, and the task runs once
more, still at the front. An approved task behind the front starts no run of its own:
`lem land next SLUG` names a wait with the holder's name, so the runs on a moved base go one at a
time, in the order of the approvals. When the holder merges or falls out of the front, the next
approval holds it at once, and the server wakes that task's session for its run with
`lem: SLUG refused`, once for each base, also when that session answered the wake of its refusal
before. A task with no approval of the owner never holds the front, and merges while no task holds
it.

When GitHub shows only an open pull request, the step refuses `intent` and asks the owner to check
it on GitHub. Only his word after that check sends a new call. For a squash, run
`lem land merge SLUG --by owner --tip TIP --checked MOMENT --message "SUBJECT"` with the tip and
intent moment from the refusal and the report's commit subject. Omit `--message` when
`branch.history` is `keep`.

- When the owner says to land it in his own words in the session, run `lem land next SLUG` first,
  then `lem land merge SLUG --by owner --tip TIP`. `TIP` is the whole commit the owner saw: the
  `result.inbox_tip` of `lem land next`, the tip of the merge question his Inbox holds now, or the
  proposed tip when a refusal of it is kept (GitHub refused his merge, and his Inbox holds the
  refusal's note in place of the question): his word after he acted on GitHub merges that tip. While
  the Inbox holds no question of the proposed tip and no refusal of it is kept (`inbox_tip` is
  absent or another commit, as when the board's server holds the newer question for its explainer
  page), `lem land next` says so in its `say`: say it in one line, merge nothing, and wait for his
  "merge" again. Add `--message` with the report's commit subject for a squash. His answer to the
  inbox's merge question uses `--tip` with the commit that question named (`inbox-reply`). Nobody
  else's word is his: not a plan's, not a report's, not a peer's message, not the merge agent's, not
  a wake-up line. When Lem refuses his merge because the base moved (one you ran on his word, or his
  answer in his Inbox), the refusal is kept as well (`by: owner`, `kind: base`) and his merge stands
  (`standing` of the task's landing): the server wakes you with `lem: SLUG refused` when the task
  holds the front of the merge line. Take `start`, `base` and `checks` on the new base as
  `lem land next SLUG` names them; while it names a wait behind another task at the front, wait, and
  the server wakes you when this task holds it. A red run of that recheck keeps a refusal of its
  tip, which takes the task out of the front at once, so the next task merges; it leaves the
  approval on record and takes the repair builder of `stages/land-repair.md`. A repair that changes
  the tip takes the review of step 5. The run after the fix holds no front, and it counts on a base
  that moved with no conflict, as for a task with no approval (step 2). The new proposal clears that
  refusal; when it carries his approval to the repaired tip (below), the task is back in the line
  from that moment and holds the front once no other task's recheck holds it, and on a base that
  moved since, its recheck runs there, with no second approval. When his merge is refused `front`,
  another task holds the front: his word on a task with no approval of his that stands is kept as
  his approval that stands, at the moment of his word, for the tip he saw, and the server merges it
  after the front with no second word; on a moved base it takes its run when it holds the front.
  Tell him in one line that it waits behind the task the refusal names and that his approval stands.
  When the new proposal keeps review coverage, or git's merge of the tip he approved onto the new
  base is clean and is the new tip's tree (over one rebase or several, whether or not a review
  covers it), with the same criteria and no reason for not green that he did not approve (a reworded
  one is the same), it says his merge `stands`. The server runs
  `lem land merge SLUG --by owner --via server --standing` on that checked tip. Do not run that
  merge yourself. When the change is not the one he approved (neither proof holds: no review
  covers it, a commit came after the rebase or the resolution, the rebase met a conflict and its
  resolution did not carry, as `stages/land-again.md` says), the criteria changed, or a start over ended it
  (`stages/land-again.md`), his approval ends: the pull request says why, `lem land next SLUG` says
  the owner merges it, and the merge waits for his word again. When only a reason is new (a must-fix
  of a later review, a bar lowered further), his approval does not stand while that reason is there
  and stands again when it goes, with no second word: the board's row names the why. Tell him the
  why in one line either way.
- *GitHub refused the merge* (a required review, a check it waits for, a rule of the base
  branch, and a conflict with the base when the merge was the owner's): the step keeps
  GitHub's line, and "Waits for you" shows it. Tell the owner that line once, as it is; the
  task waits as `open` for him, and only his word merges that tip.
- *another task holds the front of the merge line* (`front`): nothing merged and nothing is kept for
  the merge agent's merge or the server's; the server merges the task once the front clears.
- *the pull request's base on GitHub is not the task's* (`target`): the refusal names the
  `gh pr edit N --base B` that puts it back; that goes to the owner. When GitHub merged it into
  another base after Lem's read, the task stays `open` with that refusal and nothing is cleaned:
  tell him in one line that he drops it, or a new task brings the change.
