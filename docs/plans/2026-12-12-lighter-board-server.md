# The board server does the same work at under a tenth of a core

careful: yes, because the cut changes what the duties read before they record a merge, remove a landed task's worktree and wake or open a session (the topics "Lem changes a developer's repository without his word: a push, a merge, a removed worktree or branch" and "A task's record is lost or wrong"), and the owner called the task careful (decision 2).

## Acceptance criteria

Size: full, because the cut reaches several loops of the board server and the duties that merge, clean up and wake sessions.

1. The board server takes under 0.1 core on a day's average, its own CPU and the CPU of the processes it starts together, with twice today's tasks.
   1. The developer's Mac runs `lem serve run` with about 450 task folders and 36 live task sessions.
   2. One hour of the server is measured the way the report of 2026-12-12 measured it (`proc_pid_rusage`, its own time and its reaped children's).
   3. The hour reads under 360 s of CPU in total, where today's rate (0.77 cores) would read about 2,770 s.
   - no test: a measurement, not a rule: task 5 measures the hour with the kit of task 1, and the report gives its numbers and the commands that made them.
2. Where the server's CPU goes is on record before the change and after it: the task's report names each loop or duty that costs the most, with its share, measured the same way both times.
   - no test: a measurement: tasks 1 and 5 write the two profiles with one kit, and the report holds both.
3. A change shows on the board within 5 s, and nearly at once where the build can: a new commit on the branch of task `export-notes-in-order` at 12:00:00 is on its card by 12:00:05, and so is a commit on `main` that changes `.lem/settings.toml`.
   - no test: no period of the watch changes (decision 1), and task 5 times both cases on the measured server; a timing case would rest on a step under one second.
4. A card still opens at once: a click on a task's card shows its panel in under 250 ms, as the card plan of 2026-11-29 asks.
   - no test: task 5 times the click on the measured server at the load's size; a timing case would rest on a step under one second.
5. Each duty of the server acts at the same times as today: a pull request merged on GitHub at 12:00:00 is recorded as landed at the first duty tick after it, as today, and the cleanup of its worktree, the wake of its session and the move of questions to the Inbox while the Mac is away each start at the tick they start today.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/duties/test_same_times.py` in `tests/unit/board/duties/test_same_times.py`
6. The guard never opens a second session on a task whose session works.
   1. Task `export-notes-in-order` is `building`, and its session runs a shell command.
   2. The guard reads the session's signs at its tick, as fresh as today.
   3. It sends no `status` wake and opens no fresh session for that task.
   4. A session with no sign of work for 45 minutes still gets its `status` wake, and a fresh session 10 minutes later, as today.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_guard_fresh_signs.py` in `tests/unit/sessions/test_guard_fresh_signs.py`

## How it works

Today the server has five loops (`board/life.py`, `turns_of`), and no period changes:

| Loop | Period | What a run reads today |
| --- | --- | --- |
| The duties (`board/duties/runner.py`) | 20 s | for each workspace, nine duties; seven of them parse every `task.json` again (`survey.records`), and the merge duty reads every record through `tasks.every`, and the guard asks agterm twice for each guarded task (`guard_look.facts_of`, `seen.look`) |
| The watch of the boards (`board/pages/observations.py`) | 1 s, its live facts every 2 s | the stamps of the watched files and one `git for-each-ref`; every `task.json` again when any stamp moved; every 2 s two `agtermctl tree` calls, the signs of each live session and the merge bases |
| The Inbox look (`addons/inbox/schedule.py`) | 10 s | two `ioreg` runs and the signs of the live sessions |
| The look at its install (`board/handover.py`) | 5 s | a few files |
| The stream of each open tab (`board/stream.py`) | 0.5 s | the stamps of the open task's files and one `git` for its tip |

The cost that grows fastest is the signs read. `signs.own_transcripts` calls `harness.transcripts(slug)`, which reads every task's `sessions.jsonl` and the first prompt of every transcript they name, to keep the ones of one task (`adapters/harness_claude.py`). The watch does that for each live session every 2 s, and the guard for each guarded task every 20 s. So its work is tasks times sessions: today 221 files and 1,140 lines for each of 18 sessions; at the load, about 450 files for each of 36 sessions, four times today. `transcripts_by_task` already gives the same answer for every task in one pass.

The cut keeps every fact as fresh as today. A fact is kept from one run to the next only while the stamps of every file it was read from stay the same, and a fact that a duty acts on is read fresh at the act:

```mermaid
flowchart TD
  R["A loop needs a fact"] --> S{"Did a file it was read from change since the last read?"}
  S -->|"no"| K["Use the fact kept from the last read"]
  S -->|"yes, or never read"| N["Read it again, and keep it with the files' stamps"]
  K --> A{"Will a duty act on it: a merge, a cleanup, a wake, an open?"}
  N --> A
  A -->|"yes"| F["The act reads it fresh, as today"]
  A -->|"no"| D["The board draws it"]
```

## How it holds the load

At about 450 task folders and 36 live sessions, the signs read no longer reads every `sessions.jsonl` once for each session: one map of transcripts to tasks is kept, and read again only where the stamp of a `sessions.jsonl` or of a transcript moves. Its cost then grows with the sessions, and stays the same as the tasks grow. The other reads that run once for each task at each tick (the records the duties parse seven times, the two agterm calls of the guard for each task) become one read of each file whose stamp moved, and one `agtermctl tree` call for each look in place of two, at the moment each look runs today. No look at agterm is kept or shared, since a terminal's tree has no stamp (decision 2): each guarded task keeps its own look, so the guard's calls of agterm still grow with the guarded tasks, at half of today's count. Task 1's profile weighs that cost against the rest. The stamps themselves stay a read of every watched file each second; at 450 folders that is about 1,350 `stat` calls a second, an unmeasured estimate, which task 1's profile weighs. The kit of task 1 builds the load as a copy of today's state with each task folder twice, so the measured hour runs at the load's size.

## Tasks

1. **The kit and the profile before** (criteria 1, 2). A kit in the task directory (`measure/`) that runs a board server of a given commit in a stand-in world at the load's size, measures one hour of it as the report of 2026-12-12 did (`proc_pid_rusage`, its own CPU and its reaped children's, the probe `rusage.py` of `load-over-forty-on-this-mac`'s `load-probe/`), and splits the CPU by loop, by duty and by the name of each process the server starts. It runs on `main` (1d26d3571) first: a short profile of 10 minutes that orders the cuts, then the hour, written to `profile-before.md` in the task directory with the commands that made each number. The world (decision 4): a clone of the checkout in the task directory whose `origin` is a local bare clone, so that no look and no merge reaches GitHub; a state folder copied from the main checkout's with each task folder twice, under a second slug, where each copy is a task of its own: its record names its own slug (`store/task_file.py` `read` refuses a record whose slug is not its folder's), and its `sessions.jsonl` names copies of its transcripts whose first prompt names the copy's slug, so that the harness's rule counts them for the copy and not for the original (`harness_claude.transcripts_by_task`, `claude_transcript.task_named`); the load holds 36 sessions whose signs read reaches a process and a transcript's tail (`claude_signs.signs_of`), the same 36 through both hours, by a means that opens no session in the owner's terminal; the kit counts, for each minute of each hour, the sessions whose signs read reached a process, and an hour with a minute under 36 is void and runs again; a home of its own whose workspace list names that clone alone; a port of its own; the real `agtermctl` for its reads behind a stand-in on the server's `PATH` that refuses and logs every act; a stand-in `plannotator` on the same `PATH` that answers `inbox status` as not running and logs each call, so that no withdrawal, no away move and no weekly digest reaches the owner's Inbox (`addons/inbox/door.py` `status` finds the Inbox by the `PATH`; `asks_port.ServerInbox.send`, `moves.py`, `workspace.tick`'s `before.steps`); in the copied records, no ask owes an effect and no page names a process id, so that no stop signals a process of the owner's (`app/asks/due.py` `run` stops a page by its pid, `adapters/plannotator_stop.py` `stop` signals its group); the real Claude transcripts and process table, read only. Before the hour starts, the builder checks that no path in a copied record names a folder outside the clone and no copied ask holds a pid or an owed effect, and the report lists every act and every call the stand-ins refused. The Inbox's own calls are not in the hour, and the report says so. One open tab on the board through the hour. No code change in the repository. No mark of the tests: it changes no code.
2. **One map of transcripts for every signs read** (criteria 1, 6). The signs read of a session takes its task's transcripts from one map of transcripts to tasks (`transcripts_by_task`'s rule), kept by the stamps of every file it reads (decision 2): the session lines while the stamp of every `sessions.jsonl` stays, and the task each transcript's first prompt names while that transcript's own stamp stays. So a first prompt that lands after the first read, in a fork logged under another task, moves the transcript's stamp and is read (the hook logs a transcript before its prompt is checked, `hooks/session.py`, and `claude_transcript.task_named` gives None until the prompt is there). The tail of each transcript, its process and its pane are read fresh at each read, as today. The watch, the guard, the Inbox look and `lem session list` all take it. Files: `adapters/harness_claude.py`, `app/sessions/signs.py`, the callers that `transcripts(` has. Tests after: the shape of the kept map decides where the guard's test of criterion 6 feeds its files.
3. **The duties read each file once in a tick** (criteria 1, 5). The duties of one workspace's tick share one read of the records, kept by stamps (decision 2): before each duty, the stamp of every `task.json` is read again, and a record whose stamp moved is parsed again, whoever wrote it (a duty of this tick, a merge thread of an earlier tick that ended between two duties, `merge_run.py`, or a session). So each duty reads every record as fresh as its own `survey.records` reads it today, and a landing that the forge duty or a merge thread records is the clean duty's to read in that tick, as today. The shared read gives each caller what it reads today: the readable and the unread records of `survey.records` to the forge, text, clean, conflict, queue, sync and guard duties, and the refusal of an unread record of `store/tasks.py` `every` to the merge duty (`merge.looked`). No look at agterm is shared between duties or kept from one task to the next, since a terminal's tree has no stamp (decision 2): the queue, the sync and the guard each keep their own `wakes.known`, so that a failed read in one duty costs no later duty its act, and each guarded task keeps its own look (`guard_look.facts_of`), at the moment it runs today. One look reads one `agtermctl tree`, not two: `seen.look` takes the sessions and their programs from one read of the tree (today `agterm_sessions.sessions` and `foregrounds` each call `nodes`), so the watch's live read and every look of the duties make half of today's calls. Files: `board/duties/` (`runner.py`, `context.py`, `forge.py`, `text.py`, `clean.py`, `merge.py`, `conflict.py`, `queue.py`, `sync.py`, `guard.py`), `store/survey.py`, `adapters/agterm_sessions.py`, `ports/terminal.py`, `app/sessions/seen.py`, and the terminal's stand-ins of the tests. Tests after: the shape of the shared read decides where the case of criterion 5 holds it.
4. **The watch and the streams read only what moved** (criteria 1, 3, 4). The watch parses again only the records whose `task.json` moved, not every record when a `sessions.jsonl` moves; its live read takes the look of one `agtermctl tree` that task 3 makes; and any other cost of the watch, the Inbox look or a tab's stream that task 1's profile puts among the largest is cut the same way, by a stamp that proves the fact unchanged. No period changes. Files: `board/pages/kept.py`, `board/pages/snapshot.py`, `board/watched.py`, and what the profile names. Tests after: the same reason as task 3.
5. **The profile after** (criteria 1 to 4). The kit of task 1 on the branch's last commit: the hour, the split by loop and duty, the time a new commit on a task's branch and a settings commit on `main` take to reach the board's stream, and the time of a click on a card at the load's size, written to `profile-after.md`, with both profiles side by side for the report. No mark of the tests: it changes no code.

Tasks 2 to 4 are built in the order of task 1's short profile, the costliest first. When the profile after reads 360 s or more in the hour, the lead gives the largest cost left to one more builder, in a task of its own, before the landing; when no cut that keeps today's times reaches it, that is the breaker (no option keeps the criteria he approved).

## Decisions

1. **No period changes.** The duties stay at 20 s, the watch at 1 s with its live facts at 2 s, the Inbox look at 10 s and a stream at 0.5 s. It rests on the owner's "The same times" for the duties' effects and his "yes, but aim to nearly realtime" for the board (`directions.md`): the cut is in the cost of each run.
2. **A kept fact is proved unchanged by its files' stamps, or read again.** No fact is kept for a time span. It rests on criterion 6's "as fresh as today" and on the one failure of `task.md`, a cut that keeps an old fact too long.
3. **An act reads its fact fresh.** A shared read serves the reading and the drawing; the guard's open, a wake and a cleanup keep their check under the task's lock. It rests on criteria 5 and 6 and on the re-check that `app/sessions/guard_steps.py` makes today before an open.
4. **The hour is measured in a stand-in world, not on the owner's server.** A server of the branch beside his would merge, clean up and wake his tasks a second time (`board/duties/runner.py` runs every duty on every workspace of its list), so the kit gives the measured server a home, a workspace list, a clone and a terminal whose acts are refused. The cost of a refused act is not in the hour; the report counts the refused acts, and none of them is a cost that changes.
5. **"At the first duty tick after it, as today" reads as today's time.** Today a merge on GitHub is seen at the first look at the forge, every 180 s (`board/duties/forge_look.py`), and is recorded at the duty tick of that look; the cut keeps that time and changes no look at the forge. It rests on the owner's "The same times" and on grilling obstacles 1 (Fable) and 1 (Astra).

## What this plan does not verify

- A day's average on the owner's Mac: the hour runs in the stand-in world on this Mac, whose load changes the wall time but not the CPU time a run takes. His own server shows the day after a release.
- More than one open tab: each tab adds one stream; one tab is measured, and the profile gives the cost of one, so the report can say what each more tab costs.
- An hour with a merge: the stand-in world merges nothing, since its forge is a local bare clone; a merge's thread is work criterion 5 keeps, not work this task cuts.
