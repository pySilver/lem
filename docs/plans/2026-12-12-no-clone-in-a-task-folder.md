# No clone in a task folder

careful: yes, by the owner's word before the plan, and `lem probe remove` and `lem land clean` remove worktrees, which reaches the topic "Lem changes a developer's repository without his word: ... a removed worktree or branch".

## Acceptance criteria

Size: full, because it adds a `lem` command, a refusal of `lem session next` and a rule in the standing texts of every session.

1. A session that needs a second copy of the repository makes it with `lem probe add`, as a worktree under `.lem/worktrees/`, and never as a clone in a task's folder: for the landing of new-suite-from-the-merged-list, `lem probe add new-suite-from-the-merged-list --at a46b792c1` prints the path `.lem/worktrees/new-suite-from-the-merged-list.probe-1`, checked out at a46b792c1, and `.lem/state/tasks/new-suite-from-the-merged-list/` gets no folder with `.git`.
2. A probe's name is one that no task can have, and a probe changes nothing of any task while it stands.
   1. The task export-notes has its worktree at `.lem/worktrees/export-notes`.
   2. Its session runs `lem probe add export-notes`, which makes `.lem/worktrees/export-notes.probe-1`.
   3. `lem session list` and the board still show export-notes in the phase it had.
   4. `lem criteria red export-notes` removes its `export-notes.red-*` worktrees and leaves `export-notes.probe-1`.
3. `lem probe remove SLUG` removes each probe of that task, and nothing else: with `export-notes.probe-1`, `export-notes.probe-2` and `gift-note.probe-1` under `.lem/worktrees/`, `lem probe remove export-notes` removes the first two, and the worktree `export-notes`, the branch of export-notes and `gift-note.probe-1` stay.
4. A task's phase never ends with a probe of its own still there: while `.lem/worktrees/export-notes.probe-1` stands, `lem session next export-notes` refuses, and its fix is `lem probe remove export-notes`; `lem land clean export-notes` removes the task's probes with its worktree.
5. When a probe cannot be removed, the owner sees it at once in the session, never as a line in a handoff.
   1. A test server that the probe started still holds `.lem/worktrees/export-notes.probe-1`.
   2. `lem probe remove export-notes` refuses, and names `export-notes.probe-1` and why it stays.
   3. The session stops the server, the way it started it, and runs `lem probe remove export-notes` again.
   4. When the probe still stays, the session marks itself as waiting and says in one line what holds it. Its phase does not end.
6. The standing texts of every session and agent say where a probe's things go and that the probe leaves nothing behind: the copy of the repository through `lem probe`; each process or container stopped the way it was started; each scratch file gone; the outputs that a later step needs kept in the task directory, as today. `prompts/session.md` says it beside its rule on the task directory, and `prompts/investigator.md` keeps its "leave no scratch file, process or container behind" in the same words.

## How it works

```mermaid
flowchart TD
  A["A session needs a copy of the repository"] --> B["lem probe add: a worktree SLUG.probe-N under .lem/worktrees/"]
  B --> C["The session measures there, outputs go in the task directory"]
  C --> D["lem probe remove"]
  D --> E{"Removed?"}
  E -->|"yes"| F["The phase ends, nothing is left for the owner"]
  E -->|"no"| G["The session stops what holds it and removes again"]
  G --> H{"Removed?"}
  H -->|"yes"| F
  H -->|"no"| I["The session waits for the owner and says what holds it"]
```

What `lem probe remove` does with one probe:

```mermaid
flowchart TD
  A["A probe SLUG.probe-N stands"] --> B{"A process runs in it?"}
  B -->|"yes"| C["Refused: the probe, each process and its command, nothing removed"]
  B -->|"no"| D["git removes the worktree, its scratch files with it"]
  D --> E{"Did git remove it?"}
  E -->|"yes"| F["The probe is gone"]
  E -->|"no"| G["Refused: the probe and the words of git, the folder stays"]
```

## Tasks

1. **`lem probe add` and `lem probe remove`** (criteria 1, 2, 3, 5). Tests after: the command's
   module and its refusal decide where its cases belong. The new noun changes `shapes.tree()`, so
   `test_the_tree_is_the_one_tree_json_holds` in `tests/unit/cli/test_tree.py` fails after this
   task until `tests/unit/cli/tree.json` holds the noun and its verbs. That data file is the
   tester's, in its run after the build (rule 3 of `agents/lem-builder.md`: a builder edits no
   test): the builder's brief says so, and its report names the case `not run: tree.json is the
   tester's, run 2` (question 12 of the talk).
   - A new noun `probe` in `src/lem/cli/nouns.py`, with the verbs `add` and `remove` in
     `src/lem/cli/probe/` (as the other nouns with verbs), and the work in the app layer, a module
     of `src/lem/app/tasks/` (for example `probes.py`), within the import-linter layers.
   - `lem probe add SLUG [--at COMMIT]`: refuses a slug that is no task (`places.task_folder`,
     `tasks.read`), and a task that ended (`landed`, `answered` or `dropped`, the `ENDED` of
     `src/lem/model/landing/invariants.py`), with `--at` too: its cleanup ran or comes next, and
     `lem land clean` gives its stored result on a later call without a sweep (`clean_done.stored`
     in `clean.run`), so a probe made then would have nobody to remove it (question 7 of the
     talk). The add takes no lock against the cleanup: a probe the cleanup misses needs the
     record's move to `landed` (`lem land merged`) and the whole cleanup to fall between the
     add's read of the status and its `git worktree add`, a window of one git call (an
     unmeasured estimate), while the server's cleanup reads origin and the forge in a thread of its
     own (`src/lem/board/duties/clean.py`). The name is `SLUG.probe-N` beside the task's worktree, N one more than the
     highest `SLUG.probe-N` that stands (a slug holds no dot, so no task can have the name, the
     same reason as `SLUG.red-*` in `src/lem/app/landing/checks_red_places.py`). `git worktree add
     --detach PATH COMMIT`: no branch is made. COMMIT is `--at`, else the HEAD of the task's
     worktree when it is there, else origin's base of the task (`bases.chosen`). Then it runs
     `checks.setup` in the probe, with its log in the task folder as `probe-N-setup.log`, never
     over `setup.log` (`src/lem/app/tasks/setup.py` takes the log's name). A setup that fails
     refuses, says that the probe stays, and its fix is `lem probe remove SLUG --probe NAME` with
     that probe's name: two builders of one task can each hold a probe, and a fix of the whole
     task would remove the other's scratch (question 4 of the talk). The result
     prints `path` (absolute), `name`, `commit`, and the setup's commands with their exits.
   - `lem probe remove SLUG [--probe NAME]`: each `SLUG.probe-N` of the task, or the one named
     (a name that is no probe of this task is refused). For each probe: first a look, with psutil
     (already a dependency), for processes whose working folder or executable is inside the probe;
     one or more refuses for that probe, with its name, each process's pid and the name of its
     program (psutil's `name()`), never its arguments: a test server can take a token as an
     argument, and the refusal's words reach the server's log and the record (`said_of` in
     `src/lem/board/duties/seams.py`; `SKILL.md`, "No secret goes into a file"); and the fix "stop each process the way it was started, then run
     lem probe remove SLUG --probe NAME again", with that probe's name, whichever form the call
     had; nothing of that probe is removed. With none, `git worktree remove --force PATH` (one force:
     what is in a probe is scratch by the rule of criterion 6), which removes git's entry of that
     worktree with it. No `git worktree prune`: it acts on every worktree of the repository, and
     one whose folder is on a volume that is not mounted would lose its entry and its index
     (`src/lem/adapters/git_cli_worktrees.py`, its docstring), against criterion 3. A probe
     git does not remove (a locked one, an error) is refused with its name and git's words; no
     `shutil.rmtree`, no second `--force`. Every other probe is still tried, and the refusal names
     each probe that stays, each with its own fix by `--probe NAME`: no fix that a refusal of `lem probe` prints
     names the whole task. (The refusal of `lem session next` keeps the fix of criterion 4, `lem
     probe remove SLUG`: by step 1 of "A change of phase" no builder of the session runs.) The result names each probe removed. No probe at all is no refusal:
     the result says none stood.
   - Nothing else changes for a probe: `lem criteria red` globs `SLUG.red-*` only
     (`checks_red_places.py`), `Here.worktree` and the board read `.lem/worktrees/SLUG` by its
     exact slug (`src/lem/app/sessions/here.py`, `src/lem/board/views/gather.py`), and
     `merge_world.base_checkout` never takes a detached worktree for the base checkout. The builder
     checks that no other reader of `.lem/worktrees/` takes a probe for a task (one search, with
     three spellings), and says the result in its report.
   - One reader does: `removed_trees` in `src/lem/cli/uninstall/repos.py` keeps a folder of
     `.lem/worktrees/` only when its whole name is an open task's slug, so `lem uninstall` with
     `all` removes `export-notes.probe-1` of the open task export-notes, against its own preview
     ("The open task export-notes keeps its worktree", `preview.repository`) (question 11 of the
     talk). It keeps a folder whose name up to its first dot is an open task's slug: a probe, and
     a `SLUG.red-*` of a check that runs, the same way.
   - Files: `src/lem/cli/nouns.py`, `src/lem/cli/probe/` (new), `src/lem/app/tasks/probes.py`
     (new, or two modules where wemake's limits ask for it), `src/lem/app/tasks/setup.py`,
     `src/lem/cli/uninstall/repos.py`.
2. **The hand-over and the cleanup** (criterion 4). Tests after: they follow the shape of task 1's
   module. After task 1.
   - `lem session next SLUG` refuses while a probe of the task stands, in each of its forms (a
     change of phase, `--same`, `--update`), with the code `probe`, the names of the probes, and
     the fix `lem probe remove SLUG`. The check sits with the other checks of `hand_on` in
     `src/lem/app/sessions/handing.py`, after `hand_checks.at_work`, in
     `src/lem/app/sessions/hand_checks.py`; it also holds in `unread_handed`. It is the net, not
     the place of the removal: the removal is step 1 of "A change of phase" (task 3), before the
     record's move, so a probe that cannot go stops the session while the record still gives its
     phase (criterion 5.4). The refusal of `next` comes after the move, as every check of `next`
     does, and catches a session that skipped step 1: that session is still live, runs the fix,
     and runs `next` again (step 4). A session that dies between the move and `next` leaves its
     probe to the cleanup of the next bullet: the fresh session of the next phase is not told of
     it, and `lem land clean` removes it or puts its refusal on the record (question 5 of the
     talk).
   - The version guard lets `lem probe remove` answer in a session whose plugin is of another
     release, only while this pane still carries the task: for the head `["probe", "remove"]`,
     `refusal` in `src/lem/__main__.py` reads `guarded.seen` for the task and the pane first, and a
     pane that handed the task over (`carried_by`) or a task whose cleanup ran (`done`) gets the
     refusal with GONE or DONE, as for any other command; otherwise the command answers. A replaced
     pane so never removes the probe of the pane that took the task over (question 8 of the
     talk). The read of the task's files stays on the guard's path, for this one head. The
     steps of its refusal (`STEPS`) say, before the run of `lem session next SLUG --update`: "Run
     `lem probe remove SLUG` when this session made a probe; when it refuses, stop what holds the
     probe the way it was started, and run it again." Step 4 of `STEPS` names the refusal of
     `next --update` with the code `probe` as one whose fix the session runs itself, an exception
     to its rule that a fix naming another `lem` command is the owner's; so a probe of a builder
     that the session forgot never reaches the owner. Its module docstring names the command
     beside the reads. `lem probe remove` reads no task record: it needs only the slug
     (`places.task_folder`) and the folder of the worktrees, so it works where this release
     cannot read the task's record and `unread_handed` refuses for a probe (question 9 of the
     talk). `prompts/session.md`, "An update" (task 3), adds `lem probe remove SLUG` to its list
     of the commands that answer.
   - `lem land clean SLUG` removes the task's probes (task 1's removal) before its worktree, in
     `src/lem/app/landing/clean.py`, `act`, before `swept`. A probe that stays refuses the clean
     with task 1's refusal, and the cleanup stays due, as for any refusal of the clean; nothing is
     removed after it. The board's server takes the same path (`clean_server.py` calls `act`), so a
     landed task's probe goes with the server's cleanup too.
   - The code of the probe's refusal joins `KEPT` in `src/lem/app/landing/clean_server.py`, with
     its comment: a probe that a process holds at the server's cleanup waits for a person, like a
     worktree in use. So it goes on the record (`Landing.unclean`), and "Waits for you" shows it
     with the probe, its processes by pid and program, and the fix, at once; without it the
     refusal is only tried again and reaches the server's log alone, while `conflict.cleaned`
     wakes no session as long as the cleanup is due (question 6 of the talk). This is a layer over
     the decision that the cleanup removes the probes, which rests on criterion 4; it is the
     place the server already gives every cleanup refusal that waits for a person.
   - Files: `src/lem/app/sessions/hand_checks.py`, `src/lem/app/sessions/handing.py`,
     `src/lem/cli/version_guard.py`, `src/lem/__main__.py`, `src/lem/app/landing/clean.py`,
     `src/lem/app/landing/clean_server.py`.
3. **The standing texts** (criterion 6). No code; its proof is a real task. It runs beside task 1:
   the two touch no common file.
   - `skills/lem/prompts/session.md`, beside its paragraph on the task directory: a session or an
     agent that needs a second copy of the repository makes it with `lem probe add SLUG [--at
     COMMIT]`, a worktree beside the task's, never a clone or a copy in the task directory or in
     `/tmp`; the outputs a later step needs go in the task directory, as today; a `lem` command run
     in a probe acts on this checkout's state, as in the task's worktree, so a probe opens no task;
     before the phase ends, each process or container the probe started is stopped the way it was
     started, each scratch file is gone, and `lem probe remove SLUG` removes the probes; when it
     refuses, the session stops what it names and runs it again, and when the probe still stays,
     it marks itself as waiting (`mark-waiting`) and says in one line what holds it, and its phase
     does not end. "A change of phase", step 1 ("Wait for your own background work"), gains the
     probes: they are removed there, before step 2 moves the record. Step 4 names the refusal of
     `next` with the code `probe` among the refusals whose fix the session runs.
   - `skills/lem/prompts/investigator.md`: its two sentences stay word for word ("Leave no scratch
     file, process or container behind.", and the question's "any scratch you make (a script, a
     copy, a process) is gone before you report"); the copy is a probe of `lem probe add`, removed
     with `lem probe remove SLUG --probe NAME` before the report.
   - `agents/lem-builder.md`: rule 1's "Never touch ... another worktree" keeps its words and
     gains the one exception, a probe the builder made with `lem probe add`, which it removes by
     its name (`lem probe remove SLUG --probe NAME`) before it reports, with the same rule on
     processes, containers and scratch files. `agents/lem-tester.md` and `agents/lem-writer.md`:
     the same rule, one sentence each, where each says where it works.
   - `skills/lem/stages/build.md`, step 2: one line in the list of what a builder's brief names,
     "a second copy of the repository only through `lem probe add SLUG`, removed by its name with
     `lem probe remove SLUG --probe NAME` before the report, with each process, container and
     scratch file of it", which the tester's and the writer's briefs take with the lines of step 2.
     A project's own builder (`harness/claude-code.md`, "spawn-builder") reads the brief and not
     Lem's agent file (question 10 of the talk).
   - `skills/lem/prompts/small.md` and `skills/lem/prompts/scout.md`, when either tells its agent
     where scratch or a copy goes; else no change.
   - Each text keeps its voice and stays inside its soft word limit in
     `tests/unit/texts/word_limits.toml` (twice its line at most).
   - Files: `skills/lem/prompts/session.md`, `skills/lem/prompts/investigator.md`,
     `skills/lem/stages/build.md`, `agents/lem-builder.md`, `agents/lem-tester.md`, `agents/lem-writer.md`, and maybe
     `skills/lem/prompts/small.md` and `skills/lem/prompts/scout.md`.
4. **Documentation**: `docs/settings.md`, line 367, says that `.lem/worktrees/` holds "the
   worktrees of the tasks"; it also holds a task's probes, `SLUG.probe-N`, which `lem probe
   remove` and the task's cleanup remove. The writer reads `docs/update.md`, lines 118 and 141
   (`lem uninstall` keeps `.lem/worktrees/`), and changes them only when the probes make them
   false.

## Decisions of the plan

Each is logged with `--by lead` in `lem decisions list no-clone-in-a-task-folder`. The grilling's
obstacles (`cards.md`) are answered here; the owner's Yes kept the criteria as written, so each
answer keeps them.

- **Obstacle 1, the refusal after the move and after an update**: `next` refuses in each form, and
  the version guard lets `lem probe remove` answer. The removal itself is step 1 of "A change of
  phase", before the record's move, and the refusal is the net behind it (question 5 of the talk).
  Rests on: criterion 4 needs the refusal; criterion 5.4 needs the phase to stay while a probe
  stays, which only a removal before the move gives; after the record's move a session that skipped
  step 1 is still live and can run the fix; after an update, only the old
  session knows what its probe holds, and without the guard's exception its probe would come to the
  owner, which criterion 5 forbids.
- **Obstacle 2, a running server and a forced removal**: a look for processes before the removal,
  and no delete of a folder git did not remove. Rests on: criterion 5.2 needs a refusal, and on
  macOS git removes a folder a server still runs in (Fable's read of `checks_red_places.py:62-70`);
  `removed` of the red check deletes a folder git refused, which a probe's removal must not copy.
  The look reads the working folder and the executable of each process, not its open files: a
  test server started in the probe runs with its folder there, and a read of every open file of
  every process costs a look each time (an unmeasured estimate).
- **Obstacle 3, a worktree shares the state**: the probe stays a worktree (criterion 1 and his pick
  in `directions.md`), and the texts say that a `lem` command in it acts on this checkout's state
  and that a probe opens no task. Rests on: a clone (Lem's read on the card) changes an approved
  criterion, which his Yes did not take.
- **Obstacle 4, two builders**: `lem probe remove SLUG` removes every probe (criterion 3), and
  `--probe NAME` removes one; a builder removes only its own, by name. One line in the brief of
  `stages/build.md`, step 2, which the tester's and the writer's briefs copy: a project's own
  builder replaces `agents/lem-builder.md` and never reads its rule 1, and the refusal of `next`
  finds only a probe, never a clone in the task folder (question 10 of the talk). The brief is
  Lem's text that every builder reads, Lem's or a project's.
- **Obstacle 5, the setup**: `lem probe add` runs `checks.setup` (Lem's read on the card), its log
  as `probe-N-setup.log`. Rests on: the probe of 2026-12-11 ran the landing level, which needs the
  setup, and a probe never writes over the task's own `setup.log`.
- **The default commit**: the HEAD of the task's worktree, else origin's base; always detached, so
  no branch is made and `lem land clean`'s deletion of a branch never meets a probe.

## Not verified

- The probe of a real measurement: the criteria's example (new-suite-from-the-merged-list at
  a46b792c1) is not run on this machine; the tests use a throwaway repository.
- Whether the process look finds a server that changed its working folder after its start: such a
  server is not found, git removes the probe, and the server runs on in a deleted folder.
