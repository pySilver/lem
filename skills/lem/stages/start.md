# The start of the build

Every start of a task's build goes this way: the owner's yes to the criteria, a complete request,
the fast track's builder, a queued task whose turn came (the board's server opens or wakes its
session), his word to build a plan he read, and a task he resumed. The investigator of a bug or a question takes steps 1 and 2.

1. **May it start?** After an interview and his yes, ask step 7 of "The request" (`stages/new.md`)
   first: a task that needs the result of another task that has not ended (not landed, answered
   or dropped) is `queued` behind it as that step says, and this session hands over and closes
   there. A dropped task is no task to queue behind again: what a task started past a dropped task
   still needs is planned inside it. Then `lem task may-start SLUG`. No count of tasks
   stops a start. On exit 1 for a task queued after a task that has not ended, it stays
   `queued`: write `handoff.md` and close this session as step 7 of "The request" says; the board's
   server opens it again when that task is `landed` or `answered` and no checks or test runs wait on this machine, or wakes it when it still runs.
   For a task that runs with the owner, his order (`order` in `lem task show SLUG`) holds it until
   the task before it is landed or answered, or his word removes the order ("His word to build").
   If the task before it was dropped, tell him in one line that it waits for "start SLUG now" or
   `/lem drop SLUG`, and on his word do what "His word to build" says. In an autonomous task, the
   refusal `after-dropped-decide` sends the session to step 7 of "The request" to decide.
   A task in `landing`,
   `open`, `landed`, `answered` or `dropped`, or one he parked, gets no lead at all, and the step
   says so: it is no task to queue.
2. **The worktree.** When the task has one, use it. When it has none, make it at the path in the
   brief: from the task's branch when that branch exists (a task whose worktree was removed, a request a
   resume made from a task the release stop of an older Lem blocked), otherwise from the settings' base branch. Use the project's own worktree script
   when `AGENTS.md` names one, since it sets up what a plain worktree lacks (a test database, an
   environment), and give it the base as origin has it after `git fetch origin BASE`; otherwise
   `lem task worktree SLUG --branch BRANCH`, which takes a branch that exists as
   it is when the task's record names it, refuses one that the record does not name (the owner's
   own work), and starts a new one from origin's base branch after a fetch, not from the local base
   branch, which may be days old; when origin does not answer, it starts from the local one and
   says so in one line. It runs the settings' `checks.setup` in a new worktree (Lem runs it
   again after each rebase, merge or sync that brings commits of the base in), and the folder for
   worktrees is one that git ignores. The worktree is in the checkout, not in the task's
   state directory, which is in the main checkout's state folder (`.lem/state/`): the state has
   to outlive the worktree.
3. **The state**: `lem task move SLUG building`. The type, the track and each careful topic are
   on the record already, from the read of step 8 of "The request", which printed the first line;
   a move prints no `say` of its own. On the fast track the move comes after his answer to the
   one line of step 4, which waits on record while the task is still `shaping` or `queued`. For a
   task that came from a ticket, the tracker then marks the ticket as started (its "start"),
   unless the ticket is there already.
4. **Who builds.**
   - *The fast track*: first its one line, here, the one place where every fast-track builder
     starts (from "The request", from a queued task, from an investigation), so that each path
     asks it once, before the move of step 3. Put it on record first, with the type and its
     reason of the read before (`lem task show SLUG`), so that his row of "Waits for you" and a
     bare `/lem` show it, and Lem's guard of a stopped session, which watches a task in
     `building` with no hold, does not take his silence for a stopped session:

     ```bash
     lem task read SLUG --type TYPE --why "WHY" --track small --then fast --wait request --question "I read this as one plain change, not careful: the fast track. Go? (y / n / careful)"
     ```

     It prints no `say`. Then ask it in this session, in the terminal, with this session marked as
     waiting for him (`mark-waiting`); a session that takes the task up with this hold on record
     (`hold_line` of `lem task show SLUG`) asks it again with no new read:

     "I read this as one plain change, not careful: the fast track. Go? (y / n / careful)"

     Ask nothing, and put nothing on record, when the record holds his answer already: a decision
     of his on `whether the task is careful` in `lem decisions list SLUG` (his answer to this line
     before, or to the approval line of "The fast track", step 1, in `stages/new.md`). With his
     careful word on record before the line (`owner_careful` in `lem task show SLUG`, his "make it
     careful" after the first line), ask nothing either: say in one line "SLUG: careful by your
     word. One agent, the full review, then your merge.", then the move of step 3, and start the
     builder. Each answer is logged as his, so that the pull request lists it with his decisions;
     after "y" or "careful", the read again with no `--wait` lifts the hold (the read above without
     its last two options; its `say` was said already, so say nothing of it), then the move of
     step 3:
     - "y": `lem decisions log SLUG --by owner --what "the track" --chose "fast track" --why "HIS
       ANSWER" --typed "HIS ANSWER"`, his answer as he typed it, which is the proof of his word,
       and `--what "whether the task is careful" --chose "not careful"` the same way; then the
       read again, the move, and the builder starts;
     - "careful": the track as for "y", and `--what "whether the task is careful" --chose "careful
       until its merge"`, which marks the task careful until its merge (`stages/correct.md`, "His
       careful word"): the one builder stays, the change gets the full review, and its pull
       request is not green, so its merge is his. Say so in one line; then the read again, the
       move, and the builder starts;
     - "n": the standard track, as `stages/correct.md`, "His word for the standard track", says,
       with no builder: its interview asks careful and the stop after the plan first. The task is
       still in its shape, so its read for the standard track takes no move before it.
     An autonomous task asks nothing here: it takes the fast track and not careful, each logged
     with `--by lem` in place of `--by owner`, and puts no hold on record; then the move of step
     3, and its builder starts.

     In a session that opened because `here` (the owner's own session, which runs the shape),
     the builder runs in a new session: once his answer is on record and the read again lifted the
     hold, or the record held his answer or his careful word already, take no move and start no
     builder. Hand the task over as `prompts/session.md` says under "A change of phase", with
     `handoff.md` from `shape` and `lem session next SLUG`: the task's record gives the phase
     `fast` now, and the new session takes this step again, finds his answer on record, asks
     nothing, then the move of step 3 and the builder. His "n" hands nothing over: the interview
     runs on here.

     The builder: `spawn-builder` with one line, `Read TASK_DIRECTORY/brief.md and follow
     it.`, and as it starts, `lem task span SLUG small start`. Its reply wakes this session
     ("The fast track" of
     `stages/new.md`, step 3).
   - *After his yes to an interview's criteria, in the shape's session*: hand the task to a fresh
     lead, as `prompts/session.md` says under "A change of phase": the build is a phase of its own.
     Only an interview's session hands over here.
   - *In a session whose phase is the build, or on the standard track from a complete request*:
     you are the lead, but in a session that opened because `here`, which hands the task to a lead
     in a new session first (step 8 of "The request"). Mark its start, `lem task span SLUG lead start --by builder`, then read `brief.md` and
     follow it. A lead that stopped for his yes after the
     personas' read (`stages/plan.md`, step 1) goes on as the lead after it: it builds on, and
     hands nothing over.

## His word to build

His word to build is for a task whose state is `planned`, whose lead stopped at the plan for the
owner to read. In that task's session it names no task: his "build it", "yes, build it", or a bare
"yes" or "go", and `/lem build` typed from habit. Elsewhere his words name the task, or a path to
its plan file. `lem task build SLUG` moves it to `building` and clears the record's `plan_only` in
the same write, so that a lead which takes `stages/plan.md` step 3 again does not stop at the plan
a second time; the task's brief does not change. Typed in the task's own session, go on as its
lead. Typed elsewhere, `lem session open SLUG --why owner`, and say its `say`; when it prints
`already: true`, the task's session still waits for his word: say its name, and that "build it"
there starts it. A path to a plan file names its task too: the file's name is the settings'
`paths.plan_file` (`YYYY-MM-DD-<slug>.md` unless they say otherwise), and the slug is the task's:
`lem task build PLAN-FILE` takes the path as it is.
His word to build with no task named, outside a task's session, lists the tasks in that state
(`lem task build`). One such task gets the one question in one line, its name first ("Build
export-notes-in-order? (y/n)"), and nothing runs before his yes. Two or more are a fixed choice,
each with its ask and its plan's path, so it stays in the terminal: ask which one.

His "start SLUG now", or his "build SLUG" for a queued task, in any session, removes the order
of a task `queued` by his order (`order` in `lem task show SLUG`), and starts a task queued
behind a task that was dropped, by his order or by a need, without that task's result. Behind a task that has not ended
and behind a dropped one alike, run `lem task start SLUG --words "HIS WORDS"`, with his words as
he typed them: it records his words and takes the task out of the queue, its order and the task
it waited for. Then `lem session wake SLUG --why owner`: it
wakes the task's session when one runs, also when you are that session, and opens one when none
does. A close of step 7 of "The request" that still waits for him to leave the session then ends
with no close (`lem session close` gives up on a session woken after it started), so that the
session is not closed under its work. Typed in the task's own session, go on at once as
`prompts/session.md` says for a queued task whose wait ended; the wake's line that comes back
changes nothing. Typed elsewhere, say the wake's `say`, which names the task's session: it opens
with no focus, and never takes it, also when it asks him a question.
