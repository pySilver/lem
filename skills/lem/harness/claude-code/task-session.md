# Claude Code: a task's own session

A part of `../claude-code.md`, read when a session opens one (`open-task-session`), copies a talk,
or meets a wake-up that did not arrive.

## open-task-session

Two kinds: a task's own session, and the plan talk's pair that a lead opens under it.

## A task's own session

`lem session open SLUG` opens it, never a line of this file, so that its name, its place and one
session for each task hold the same way each time: run twice, it opens one, and prints the one
that runs with `already: true`. It writes `session.md` into the task directory and runs, in
agterm's own words:

```bash
agtermctl session new --after LAST --cwd DIR --name SLUG --no-select --command "LOGIN_SHELL -l -c 'LEM_PLUGIN_ROOT= CLAUDE_PLUGIN_ROOT= LEM_TASK=SLUG claude --append-system-prompt-file FILE --exclude-dynamic-system-prompt-sections \"Read TASK_DIR/session.md and follow it.\"'" --json
```

and never `agtermctl session select`. `LAST` is the last session of the task's workspace in
`agtermctl tree`, and `--workspace WS` takes the place of `--after LAST` when the workspace has
none (`adapters/terminal_agterm.py`, `AgtermTerminal.place_of`): the task's session goes after
the last session of its workspace, so the one the owner keeps first stays first, and it never
takes the focus, and only the owner's own act selects it. `DIR` is the
main checkout, also for a task with a worktree, which the session reaches by its path
(`owner-steps.md`, "A folder's trust"). A trial on 2026-11-21 (agterm 0.41.1 serving and 0.43.0
installed, Claude Code 2.1.330) showed:

- The session opened at the top level of the workspace and was not selected, and the selection
  stayed where it was.
- A probe on 2026-11-23 (agterm 0.41.1 serving) put `move --to bottom` after the workspace's last
  session and its companions, and `--to top` before the owner's first session. A companion,
  `session new --parent` or `session overlay open --companion` (`lem board`), went after the last
  companion of its session with no move.
- `session new` takes no environment, so `LEM_TASK` is in the launch line, and `ps eww`
  showed the variable in the Claude process. A builder inherits it.
- `LOGIN_SHELL` is the owner's login shell by absolute path (`dscl . -read /Users/NAME UserShell`):
  agterm starts the command with its own `PATH`, and only the login shell finds `claude` the way
  the owner's terminal does. The line passes no flag that widens the session's permissions.
- Claude Code showed its trust dialog for a folder it had never trusted, with "No, exit" selected
  first. Nothing of Lem answers it ("What the owner does himself", `owner-steps.md`).
- A session opened with a command leaves no shell when its agent ends: after `/exit` the session
  left agterm's tree at once. A task whose agent ended has no session, and the board says so.
- Each idle session posts agterm's "Claude is waiting for your input". One of the trial's two
  sessions closed 1.3 s after such a notice with no command of the trial's, most likely by a hand.

`FILE` is `system-prompts/RELEASE-DIGEST.md` in Lem's home folder, which `adapters/claude_texts.py`
writes: the header of `system-prompt.md` beside this file, filled with the release and the root of
the `lem` that opens the session, then `SKILL.md`, `../claude-code.md` and `prompts/session.md` of
that root, each below a line `===== PATH =====`. It names no task and no time, so every task session
of one release and one root shares its bytes and one cache entry; Claude Code puts it at the end of
the system prompt, and `--exclude-dynamic-system-prompt-sections` keeps the working folder, the
environment, the memory paths and the git status out of it, so a commit between two launches keeps
the cached prefix. The two flags come after `--model`, `--effort` and `--plugin-dir` (below), and
the first prompt stays the transcript's first `user` record whole, as `claude_transcript.LAUNCH`
reads it (the probe of 2026-12-11, Claude Code 2.1.346, print mode).

A launch writes the file only when
no file has that name (`kernel.files.publish`, a link one writer wins), and nothing of Lem removes
one (86,675 bytes for the texts of the task standing-texts-in-the-system-prompt, 2026-12-12): the
saved launch line of a task open across releases names its file. So a relaunch of agterm after
`brew upgrade`, which keeps Lem's home folder, starts Claude Code with the old release's file. The
header's steps come first: "First: is this the session that carries the task?" of
`prompts/session.md` closes a pane a newer session replaced, and when `lem version` gives another
`version` or `root` than the header names, the session goes on in its phase with its texts and
reads each other file of Lem under the `root` that `lem version` prints, since the old root may be
gone. An older release's line whose `--plugin-dir` names the folder of a removed release gets no
repair of Lem's.

Lem's plugin module (`hooks/mod/`) runs `/reload-plugins lem` once for each newer release in an
interactive session, when no turn runs and the prompt box is empty, never with `--force`. A reload
fires no SessionStart hook and unloads the old module, also when the new one fails (Claude Code
2.1.346, 2026-12-13), so a reload that does not take gets its one line from the app's
`corrections` hook, at the owner's first prompt from 60 s after the try (`hooks.reloads`), and no
second try. The texts in the system prompt stay those of the launch, since nothing rewrites its
file (above).

`lem session open` refuses with `claude-too-old` and the update line, before agterm opens a pane,
when `claude --version` of the first `claude` on the caller's `PATH` names a release below 2.1.98,
or none (`claude_launch.floor_refusal`, which `lem doctor`'s Claude Code row calls too); a Claude
Code that rejects a flag ends at once, and its pane, opened with no `--wait`, closes with the error.
2.1.98 added `--exclude-dynamic-system-prompt-sections` "to print mode" (`CHANGELOG.md` of
anthropics/claude-code, read 2026-12-12); that it takes both flags in an interactive session rests
on reasoning, since Lem ran them only on 2.1.346.

`lem session open` puts the model and the effort of `seats.session` on the launch line
(`claude/opus:high` when no file names the seat); a part that a named seat leaves out is the
owner's default of Claude Code. When the project has no enabled install of the plugin `lem@lem`, the
line adds `--plugin-dir` with the app's own data folder, which has the plugin's shape, so that the
task's session loads the plugin of the same build as the app. On a Homebrew install it names that
folder through Homebrew's `opt` link (`kernel.paths.lasting`), as the header's root and `lem
version`'s `root` do: Claude Code kept the linked `--plugin-dir` as given, and a live session's
hooks still answered after the link moved and its old folder was removed (Claude Code 2.1.346,
print mode, 2026-12-13). That holds where no Lem is installed: with an older Lem installed for the project, the `lem` on such a session's
`PATH` is the installed one (lem-scratch, Claude Code 2.1.330, 2026-11-21), so a clone is tried with
the installed plugin switched off. A launch with `--model` and `--effort` ran (the same day).
On a Mac whose switch in Lem's home folder says `main` (`lem use main`), the line always adds
`--plugin-dir` with the link `main/current` of Lem's home folder, also where the project enables
`lem@lem`, and puts `LEM_PLUGIN_COMMIT=COMMIT`, the full commit the link names at the launch,
beside `LEM_TASK`. Claude Code keeps the link as the plugin's root (Claude Code 2.1.346,
2026-12-11: a `claude -p --plugin-dir LINK` probe's hook printed the link as
`CLAUDE_PLUGIN_ROOT`), so the session's hooks follow each later move of the build, while the
texts it read at its start stay of that commit. Not run yet: a relaunch of agterm in its
rerun mode, which starts each session's command again: the agent then starts from its first
message, and `prompts/session.md` reads the state before anything else, so it goes on or stops.

A shape the owner runs in his own session (his `here` to the line of `stages/new.md`, "Open the
task") has no session of its own: `lem session open SLUG --why here` launches nothing, renames
nothing and moves nothing. That session has no `LEM_TASK` and runs on its own model, not on
`seats.session`. Its close puts the close on record at once, runs no `agtermctl session close`,
whatever its `--why` and `--when-unselected`, and its result says `kept`; from then on the session
carries the task no more, and the next phase opens a session of its own as above.

`lem session close SLUG [--session ID] --why ...` logs the close and then runs `agtermctl session
close --target ID --undoable`. An `ID` is refused unless Lem opened it for that task (an older one
counts). With `--why handoff` it refuses (`no-next-session`) while no session of the task
opened after the one it closes and the task is not `queued`. Before any record, it refuses
(`terminal`) a session with no `active` key in `agtermctl tree --json`, whose selection Lem cannot
tell. It refuses a session the owner has selected; with
`--when-unselected` it looks every 5 seconds (a guess) and closes it once he left it, so it runs in
the background; a wake of that session meanwhile ends the wait with no close (`closed: false`,
`woken: true`). `lem session list` gives the session that carries each task (its newest open, and no entry for a
task whose here shape let the owner's session go), and `lem session list SLUG` that task's entry
alone, refused (`no-task`, `no-session`) when there is no such task or no session carries
it: whether it lives, runs an
agent and is selected, the phase its task is in now (`phase`) and the one it opened in
(`opened_in`), `unanswered`, a wake-up still in its mailbox after 10 minutes, or one that no turn
followed when its signs read (never the guard's status message), and for a live session its signs of work from Claude Code's own files
(the harness's reader, `adapters/claude_signs.py`): `sign`, the time of the newest turn of its main thread or a subagent, `shell`,
whether a shell command of it runs, `signs`, whether the two could be read, `turn`, whether
the newest turn of its main thread runs (`runs`), ended (`ended`), or cannot be told (null),
`ended`, the time that turn ended (null while it runs or when it cannot be told), `limit`, the
plan's usage limit that ended that turn (Claude Code's 429 record: its moment, and the model its
words name or null; null for any other turn), `api_error`, whether an API error ended that turn,
the limit's or another, and `waits`, `next_try` and `wake_unread`: since when it waits for the
plan limit, its next try, and whether its wake line waits unread (null and false otherwise).

`lem session close-job [--session ID]` closes the session of a scheduled night, retro or scan,
which no task owns, at the end of a run that asks the owner nothing, with the same wait, `terminal` refusal and `--undoable`. In a repository it refuses the id of a task's session,
with the `lem session close` line; in any folder it refuses a session whose `foreground` in
`agtermctl tree --json` is not an agent's command with `/lem night`, `/lem night N`, `/lem retro`
or `/lem scan` as its last word: the job's script starts the agent with the prompt as its last argument, so an agent the owner
started and typed `/lem retro` into keeps its session. With no `AGTERM_SESSION_ID` and no
`--session` it refuses with "no session to close", and a session gone from agterm's tree is exit 0
with `"closed": false`. Not run yet in a session a real job opened.

## The compaction

Claude Code compacts at its own trigger, "at about 967K tokens by default" on a 1M window
(model-config page, read 2026-11-21). Lem sets none (the owner, 2026-12-07: "Lets not be
smarter than model providers here"). `lem doctor` names a leftover `[handoff]` table in
`~/.config/lem/machine.toml`, which loads and does nothing. Background commands and subagents
run on (context-window page, read 2026-11-21). Both hooks skip the transcript and give nothing
to a session without a task (no `LEM_TASK` and no here shape, below) or to a review round
(`LEM_REVIEW=1`, `review-tool.md`):

- `PreCompact` prints the summary's form, the headings of `handoff.md` including Constraints.
  Its output "becomes instructions for the compaction summary", 10,000 characters at most
  (the hooks reference, read 2026-11-21).
- `SessionStart` with the source `compact` gives the newest state and `handoff.md` when present.
  Run `lem task show SLUG` and `lem decisions list SLUG` before acting on either summary or
  handoff. The record wins every conflict, whatever the dates.

Both hooks ran in a compaction the owner's `/compact` started, in a landing session that waited for
a merge: the summary took the handoff's form, and the state came back after it (lem-scratch,
2026-11-21). Not run yet: a compaction at Claude Code's own trigger.

## The load fence

The plugin's third hook of a task's session is `PreToolUse` with the matcher
`Bash|Edit|Write|MultiEdit|NotebookEdit`, `lem-hook reach` through `hooks/run`, one process that
runs the reach rule ("The reach rule", below) and then, for a Bash call that rule lets through,
the load fence: each test run of a task's agent goes through `lem fence`, which
takes a place of the machine's count of test runs, `[load] slots` of `~/.config/lem/machine.toml`
(1 when the file names none; 0 is no count); the landings have a count of their own of the same
number, so a test run does not wait for a landing at the gate. It acts only with `LEM_TASK`,
which the launch line above sets and every builder and subagent of the session inherits, or in a
here shape: the open writes an empty file `here/AGTERM_SESSION_ID` in Lem's home, the release of
the session removes it, and the hooks then find the task from the open's agterm id and pane in
the task's `session-acts.jsonl`, since a here investigation runs tests too. Without either,
`hooks/run` exits before any Python starts, so the owner's own sessions run every command as
typed.

It reads `[checks] tests` from the team's file that counts for the main checkout, never the
task's branch, splits the Bash line into its parts at each unquoted `&&`, `||`, `;`, `&`, `|`,
parenthesis, `$(`, backquote and new line, and calls a part a test run when its words, past
leading `NAME=value` words and the wrapper words `timeout N`, `time` and `env NAME=VALUE`, begin
with an entry. A part that runs `lem` (`lem fence -- TEST`, `lem serial -- TEST`) is none: each
takes its place itself, and `lem serial` takes it before the serial lock, as a landing does.
With a test run in the line, the hook prints Claude Code's deny, whose reason reaches the agent
as the call's result: one line, the agent's own with `lem fence -- ` before each test part, so
`cd DIR && TEST | tail -5` comes back as `cd DIR && lem fence -- TEST | tail -5`, and
`timeout 900 TEST` as `lem fence -- timeout 900 TEST`. With `slots = 0` the hook holds no
command. The hook reads no load average and no `[load] start`. With no list, any other line or
any failure of the fence, it holds nothing, and the command runs. A test behind one literal
`bash -c`, `sh -c` or `zsh -c` (a command text with no `$`, no backquote and no here-document)
takes its place: the hook reads the text as a line of its own, and `bash -c 'TEST' 2>&1` comes
back as `lem fence -- bash -c 'TEST' 2>&1`. A command the list names as written (`make test`,
`./run-tests.sh`) takes its place too. A script, a wrapper with a file in place of `-c`, a text
with a `$` and a command the list does not name go past the hook, which opens no file; each take
of a place counts such runs in `places.log` (`outside`).
Each Bash call of a task's agent pays the hook's read of the team's file, usually two runs of git
that start together, `for-each-ref` and `cat-file --batch`. These cases start more, each after
the one before (`src/lem/hooks/git_files.py`): a `merge-base` for each branch it reads, origin's
default or the base its file names, whose local tip and origin's differ, to find the newer copy
(the one that contains the other, the local one when they diverge); a second `cat-file --batch`,
a scan of every branch's tip, when the newer copy of origin's default holds no team's file (with
no default named, the scan takes the first batch); an `ls-tree` for each commit in which git
answers that the file is missing, one a commit in each read, which the read of the default or the
base starts for an object of another type at the file's path too, and the scan only while no
branch but the checked-out one holds the file; the reads once more for a base that the default's
file names; and a `hash-object` when the checkout is on the base and its working file's bytes
differ from the newer copy's committed file, after an edit or with a local base older than
origin's, and none for a deletion. One more run adds about 10 ms from Python at a load of 42 on the owner's Mac
with 10 cores, and more at a higher load (2026-12-11, the docstring of `git_files.py`); all the
runs of one read have 2 s together, `GIT_WAIT`, past which the read gives up and the hook holds
nothing. The medians come from a throwaway repository with origin's default recorded, which meets
none of these cases: off the base 87 and 142 ms against 44 and 77 ms with no count, on the base
164 and 171 ms against 89 and 89 ms, each a median of 30 runs of `hooks/run` with the app's
bytecode compiled, as an install has it, at a load of 40 to 50 on the owner's Mac (2026-12-11);
Lem 0.4.28, whose read is at most two runs, took 68 and 124 ms against 41 and 75 ms off the base
and 144 and 161 ms against 80 and 94 ms on the base, in the same sets.

So a builder writes `lem fence -- ` before each test command from its first run, and is not denied:
the briefs say so. `lem fence -- COMMAND` waits in the gate's line, behind the test runs that wait
before it and no landing, for a free place of the test runs and its turn; it writes
one line on standard error with what it waits for and the runs before it, when that changes and
again every 5 minutes; then it takes the place, runs the command, whose output and exit are its
own, ends what the command left in its process group, and frees the place. Past 30 minutes it
stops the command's group, writes "lem fence: the test ran past its time limit of 30 minutes, so
Lem stopped it" (`lem serial` the same, under its name) and exits 124; a run inside Lem's own
checks has no limit. When a place is free it starts at once, in the foreground. When it may
wait, the agent runs it as a background command and
goes on with its task; a foreground call that waits longer than the tool's limit ends
before the test runs. A stop of the background command, a term or the end of any process above the
fence, ends the wait and takes it out of the line. At the end of a process above, it writes one
more line: the test did not run. So a fence started with a shell's `&` in a foreground call stops
when that call's shell exits, and says so. Not run yet: a deny in a live Claude Code session (the
hooks level runs `hooks/run` with an event and a stand-in load), and a stop by Claude Code's own
tool.

## The reach rule

The same hook holds what an agent of a task's session reaches, the session's own agent and each
agent it starts. Claude Code marks an agent the session started with the event's `agent_id`,
whatever its type; `agent_type` is no such mark, since `claude --agent NAME` gives it to the
session's own agent too (its hooks reference, read 2026-12-12; a probe of 2026-12-11 with Claude
Code 2.1.345 found `agent_id` and `agent_type` in a subagent's event and neither in the session's
own). The worktree is
`MAIN/.lem/worktrees/$LEM_TASK`, with `MAIN` from `CLAUDE_PROJECT_DIR`, else from the event's
`cwd`. The hook denies, with a reason that names the act and the step to take in its place:

- a command in the owner's name from any agent the session started, first and also when the
  rest of the rule fails: `lem land answer`, `lem land repair`, `lem ask took` and `lem task
  again` in any form, `lem criteria approve` with no `--small`, `--read` or `--alone`, and `lem
  land merge`, `lem decisions log` and `lem criteria change` with `--by owner`, `--typed` or
  `--reply`, wherever a word that names `lem` stands in the command
  (`.venv/bin/lem`, `uv run lem`, `python -m lem`) and past Lem's `--repo PATH` before the noun;
- a `git push`, a `gh pr merge` (`gh -R OWNER/NAME pr merge` too) and a `gh api` call that writes (a `POST`, `PUT`, `PATCH` or
  `DELETE`, a field that makes `gh` send a `POST`, or a GraphQL `mutation`), and any `git stash`,
  in every folder;
- an Edit, Write, MultiEdit or NotebookEdit of a file of the main checkout or of another worktree,
  and of `task.json`, a `.jsonl` or a `.lock` file in the task directory; a file outside the
  repository goes through;
- a git command that changes a repository in the main checkout, in another worktree, or in a
  place it cannot tell (`git -C "$WT"`); one in a folder of no checkout of the repository goes
  through, and the place of a bare git command is the event's `cwd`;
- a change of a branch that is not the task's, of a tag or of a worktree, wherever it runs, and a
  `fetch` whose refspec writes a local ref; a plain `fetch` goes through; a `switch` to another
  branch and a `checkout` of one count as a change of it, since the next commit moves it, and a
  `checkout` of files or of a commit, or with `--detach`, goes through;
- a rebase with `--update-refs` or `-c rebase.updateRefs=true`; and, when `git config --type=bool
  --get rebase.updateRefs` in the command's place says true, a `git rebase` with no
  `--no-update-refs` and a `git pull` with no `--no-rebase`, whose fix is `git fetch origin` then
  `git rebase --no-update-refs origin/BRANCH`;
- a line it cannot split (a quote that does not close) that names `git`, `gh` or `lem`.

It reads the code of `sh -c`, `bash -c`, `zsh -c`, `eval` and of a double-quoted word that holds
shell code (`git commit -m "$(cat <<'EOF' ...)"`) as a line of its own, in the folder its command
starts in, and reads past the shell's own words before a command (`if`, `then`, `do`, `!`, `{`). A file that a shell
command writes (`sed -i`, `cat >`) is not checked.

A fault of the guard (no app found, an exit that is not 0, an answer that is not one JSON object,
or an exception of the rule) is answered by a plain text
match of the event: a call whose event holds the key `"agent_id"` with a value, and that names a
command in the owner's name, is denied, a `git commit -m` that quotes one too, with `git commit -F
FILE` as the fix, and every other call goes through with a warning, `systemMessage` for the person
and `additionalContext` for the agent. The match reads Lem's noun past any number of words after
`lem`, and after a quoted path that ends in `lem`.
When Claude Code stops the hook at its time limit of 5 s (`timeout` in `hooks/hooks.json`), the
call goes through with no warning: that is the one case where a command in the owner's name from
an agent the session started is not refused. A `git rebase` or `git pull` line adds one `git
config` run of 2 s at most. Not run yet: the hook in a live session of Lem's own plugin, and a
deny in every permission mode.

## A wake-up

Nothing of a task's session watches GitHub or another task. The board's server runs `lem session
wake SLUG --why merged|conflict|refused|queue|owner|inbox|status` (`owner` after his approval on
the board, `inbox` after his reply in an Inbox thread whose session is gone,
`status` the guard's status message after 45 minutes with no sign of work, or with no event of the task when the signs do not read), which sends `agtermctl msg send "lem: SLUG WHY" --to
ID:left` (`ID:right` for a here shape typed in the right pane) to the task's live session, or opens one when none lives (never for `inbox` or `status`). `replaced`
is sent only by `lem session open SLUG --why stopped`, to the old session beside the fresh one. In the trial of 2026-11-21 the
idle agent took a turn within 15 s each time, five sends in two sessions, two of them after about
two minutes idle, with no `--socket` too (`agtermctl` finds the app's socket itself), and `ID:left`
reached a session with no split. The line arrived as `[agterm mailbox, not a peer chat message]
from outside agterm:` and its body, marked "NOT user input". So the session reads the files and
never the line. `lem: SLUG limit` the server's wait for the plan limit sends itself, with the same
`msg send` to `ID:left`, to a session in any window of this Mac's own sessions. A wake reaches an agent only through the mailbox chat's waiter, a hook of the
owner's home settings (`mailbox-chat.py claude-hook`): the mailbox chat is a required tool of Lem,
and `lem doctor`'s row for it says so. A turn that ended on an API error, the 429 of the plan
limit too, runs Claude Code's `StopFailure` hooks instead of its `Stop` hooks, so the waiter wakes
such a pane only with a `StopFailure` entry of `mailbox-chat.py claude-hook` in the owner's
settings: with it, two mails woke a pane after a 429 within a second each (the probe of
2026-12-11, Claude Code 2.1.345, task plan-limit-waits-and-wakes-in-place). Lem never writes that
entry; `lem doctor`'s row names it when it is missing, with the block to add, and fails until it
is there. Without it the mail waits in the pane's mailbox and the pane does not wake. A line reaches the agent only when its turn ends, since the
waiter keeps mail while a turn is busy (`mailbox-chat.py`, `Waiter.loop`, read 2026-11-22): a
`replaced` line ends no turn that runs, and the old pane closes itself when that turn ends. Mail is kept in memory only,
so a pane that was restarted has lost it; a wake nobody took shows on the board after 10 minutes,
except the status message, whose wait the guard itself ends. Not run yet: a wake after an hour idle.

## The session's transcript

`lem session talk SLUG --from TEXT [--leave TEXT ...]` copies the turns of the session it runs in,
the one where the owner typed the request, into the new task's `talk.md`, from the transcript
Claude Code keeps of it: the file `~/.claude/projects/*/ID.jsonl`, with `ID` from
`CLAUDE_CODE_SESSION_ID`, which Claude Code gives the Bash tool (`CLAUDE_CONFIG_DIR`, when it is
set, stands for `~/.claude`). Run it from that session, never from a builder's. The transcript
keeps the turns from before a compaction, so the copy is word for word after one too (495 owner
records before the first `compact_boundary` in one transcript of Lem's own repository, read
2026-11-19). One JSON record a line, read this way (40 transcripts of Lem's own repository,
Claude Code 2.1.328, 2026-11-19): an owner's turn is a `user` record whose `origin.kind` is
`human`, with no `isMeta` (the text a skill loads) and no `isCompactSummary`; a task's
notification, agterm's mail and a peer's message have another origin; a `/lem` line is a command
record (`<command-name>/lem:lem</command-name>` with its `<command-args>`), copied as `/lem ARGS`;
a message the owner sends while the agent works is an owner's turn too, where the agent got it:
an `attachment` record whose `attachment.type` is `queued_command`, with his words as `prompt`
and `origin.kind` `human`, and no `user` record (83 of his in Lem's own repository, Claude Code
2.1.325 to 2.1.336, 2026-11-14 to 2026-12-07); a message still queued is no turn;
a record with a `tool_result` and one with `isSidechain` (a subagent's) are no turn; the agent's
turn is the text blocks of the `assistant` records between two prompts. A transcript in which no
prompt has an origin is refused, since the owner's turns cannot then be told from the rest.
Untested: whether `CLAUDE_CODE_SESSION_ID` follows a `/clear`.

The proof of his word, `--typed SENTENCE` on a command in his name, reads the same turns of the
same transcript, but for Lem's launch line and brief, and for a turn that opens with the output of
a `!` shell line or of a local command. So a sentence he typed in another session, or wrote on a
page or in a reply, is not there. A subagent's shell carries its session's
`CLAUDE_CODE_SESSION_ID` (a probe on 2026-12-11 printed the parent's id in a subagent), so the
transcript cannot tell a subagent from its session, and "The reach rule" refuses a command in the
owner's name from every agent the session starts.
