# night

`/lem night` runs with nobody at the terminal, started by a scheduled job. It opens items of the
backlog, each in its own session, which runs it without the owner to its pull request: "night
execution is just a fun thing to build something while nobody's looking and its actually got to be
a PR to merge, not a plan" (2026-11-18). Nothing asks him. It does no task's work. For a night that
proposes, read its part below first.

1. **The brake.** Count the pull requests of earlier nights that wait for the owner's merge: the
   `pull_requests` of `lem waiting` whose `night` is not null. With two or more, open
   nothing, and write the night report with why: a request nobody reads ages as the base moves.
   Then read `lem task list`: with a task there `building` with no `hold`, open nothing, and
   write the night report with its name ("no point to start a new task then", the owner,
   2026-12-07). Any other task, held or not `building`, does not stop it.
2. **The candidates.** The items in the folder `lem path backlog` prints: one file each, with `worth`,
   `where` and `added` between two `---` lines, then a title and prose. Never a tracker's
   ticket: which ticket comes next is a person's call. Never an item his Keep in a review wrote
   either, whose head names its `proposals`: it waits for the owner's start (the ruling on Lem's
   agreed paths). Leave out an item that is decided against (`worth: no`); one that a branch,
   a worktree, an open plan or a task already holds; one that asks for a choice and states no
   defect or job; and one in reach of a topic (`flow.topics` in `lem settings show`) or in doubt, read as step 1 of `stages/request.md` reads an ask: a careful
   change needs the owner and the plan talk. Give the rest a track as that step does for an ask, and order
   them: the fast track first, then the others by how much they change, and within one track
   `worth: yes` first. Take the first one, or N when the job's line is `/lem night N`
   (the scheduled job's line is the owner's): "one a time" (the owner, 2026-12-07).
3. **One at a time, each without the owner.** In that order, open the next task as "Open the task"
   of `stages/new.md` does, with no talk, no focus and no line of where the shape runs (no `lem
   session place`): `lem task
   open SLUG --ask PATH --item PATH --night YYYY-MM-DD` with the item's path and the night's date, and `lem session open SLUG
   --why night`. The mark makes it the night's: it runs without the owner until it ends, and no
   word of his changes that (`stages/correct.md`, "A word to go alone"). Its
   session takes the path "The request" (`stages/request.md`) chooses, as a task of the night does there; its brief carries `request by: someone
   else`, since nobody at the terminal read the item, so its criteria are approved with `--alone`
   on both tracks (the fast track's with `lem criteria approve SLUG --file TASK_DIR/criteria.md
   --alone`), and its pull request is not green for them: the merge agent calls the owner.
4. **Wait until it stops, then the next.** `run-in-background` with `lem session wait SLUG --until
   open,held,blocked,step,landed,dropped,answered`; its end wakes this session. `step` is a hold
   for a step of the owner's, such as a prompt of a plan talk's reviewer that only he answers:
   leave that task and its branch as they are, and go on with the next item. When it ends with
   `"gone": true`, open its session again once, `lem session open SLUG --why
   night`, and wait again; when it is gone a second time, name the task in the report and go on
   with the next item. When a `lem session open` of step 3 or of this step refuses with the code
   `plan-limit`, a task session on this machine waits for the plan limit, and Lem opens no
   session by itself until the wait ends: open nothing more, and end with the report, which names
   the task that got no session. The ladder decides each
   choice, as by day; a breaker (`stages/breaker.md`) holds its task for the morning, and the
   report names its document. Before each next item, read `lem task list` again: with a task
   `building` with no `hold`, open nothing more and end with the report; the night's own task
   gone twice does not stop it. The
   night ends when the last one is `open`, `held`, `blocked`, held for his step, or ended.
5. **The night report**, `night/YYYY-MM-DD.md` in the folder `lem path state` prints,
   written when the night ends and again at each stop before it:
   - each item that became a task: its path, the task, and its pull request with green or each
     reason it is not, or where the task stands;
   - each task `held` or `blocked`, with the step it waits on, from its state;
   - each item left out, with why: decided against, kept by his Keep, held by another branch, a
     choice, a topic in reach (the topic in his words), or past the night's count;
   - the brake, or the task `building` the night waited for, when one stopped it;
   - the wait for the plan limit, with the refusal's why, when it stopped the night;
   - for a night that proposes, the names of its proposals, each with its move.
6. **The end.** `run-in-background` with `lem session close-job`, after the last write of the
   report. It closes the session once the owner is not looking at it. A refusal says
   that the session is the owner's (no job started its agent for this run) or a task's: say its
   line, and the session stays open. Two answers say that there is nothing to close, and the run
   ends: exit 0 with `"closed": false`, "the session ID is no longer in agterm's tree", and the
   refusal "no session to close", for a run with no agterm session (a `claude -p` from a plain
   shell).

In the morning a bare `/lem` lists the night's pull requests among the others, each marked as of
the night, with this report (`stages/status.md`).

## A night that proposes

Where the project's own `AGENTS.md` says that its night proposes, the night does the search that
file names, and each thing it finds is a proposal, never a change: no branch, no worktree and no
commit for it, and no file that git tracks changes. The morning's retro hands the proposals to its
reviewer (`stages/learn.md`, "retro"), and what passes waits as an open finding of the
repository's review, with no item. The night's findings reach the owner in the next retro's
review, which asks Keep or Drop on the most harmful open findings, the night's among them; the
review's next message carries the night's told file. The night reads no earlier proposal before
it proposes: the reviewer's rule 1 refutes a change that is decided or waits already, and passes
again a change the owner kept whose item is gone, as a finding that came back.
The night sends nothing itself, since no verdict is
there yet, and runs neither `lem proposals review` nor `lem proposals tell`. The night adds its run to the day's file, with the night's date, also when it found
nothing, on stdin as a quoted heredoc:

```bash
lem proposals add --kind night --date 2026-11-24 --file - <<'JSON'
{"read": "the whole test suite, run twice in the main checkout", "proposals": [
  {"area": "tests", "move": "The refund check waits for its event, not for one second", "body": "the file, the change, and the run that failed: its output and its time", "source": "the first run of the suite this night", "where": "tests/test_refunds.py:test_refund_event"}
]}
JSON
```

The input has the form of the retro's (`stages/learn.md`, "retro", step 4): `read`, and each
proposal with exactly `area`, `move`, `body`, `source` and `where`. The command writes
`night/YYYY-MM-DD.json` in the state folder, or adds after a run already there, and its result's
`names` gives each proposal's name (`night of 2026-11-24 #1`). Unless that file lets the night open a task, steps 1
to 4 do not run, and the report holds the proposals' names alone.
