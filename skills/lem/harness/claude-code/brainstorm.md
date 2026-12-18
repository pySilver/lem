# Claude Code: the brainstorm's companion

A part of `../claude-code.md`, read when a task's session opens the brainstorm
(`open-task-session`, `stages/brainstorm.md`).

## The brainstorm's companion

A companion session of the task's session, `SLUG · brainstorm`, which runs the agent of its seat,
Claude Code or Codex, with `brainstorm-brief.md` named in its first prompt; its agent follows
`lem-brainstorm`, and the owner talks with it there.

1. **Find it first.** In `agtermctl tree --json --socket "$AGTERM_SOCKET"`, a node named `SLUG ·
   brainstorm` is the brainstorm that runs: keep its id and open none. Never open a second one for
   a task. The stage then waits on it (step 4 of `stages/brainstorm.md`), with no new start read.
2. **Open it**:

   ```bash
   agtermctl session new --parent "$AGTERM_SESSION_ID" --cwd "MAIN" --name "SLUG · brainstorm" --no-select \
     --command "LOGIN_SHELL -l -c 'LEM_PLUGIN_COMMIT= claude --model \"MODEL\" --effort \"EFFORT\" --plugin-dir \"PLUGIN\" \"Read BRIEF and follow it.\"'" --socket "$AGTERM_SOCKET"
   ```

   `LOGIN_SHELL`, `MAIN` and `PLUGIN`, the empty `LEM_PLUGIN_COMMIT=`, the quotes of the line and
   a path that breaks it are as `plan-talk.md` says for the pair, step 1. `MODEL` and `EFFORT`
   are the `model` and the `effort` that `lem seat show SLUG brainstorm` prints; on the fallback,
   the parts of its `fallback` line, `AGENT/MODEL:EFFORT`. The settings refuse a brainstorm seat
   or a fallback that is not written whole, so both parts are there. `BRIEF` is the absolute path
   of `brainstorm-brief.md` in the task directory.

   When the seat's `agent` is `codex`, the inner command is the `command` that `lem seat show SLUG
   brainstorm` prints, Lem's one interactive Codex line (`codex --no-daemon`, the seat's model and
   effort, and `BRIEF` in its first prompt), with each `"` of it written `\"`:

   ```bash
   agtermctl session new --parent "$AGTERM_SESSION_ID" --cwd "MAIN" --name "SLUG · brainstorm" --no-select \
     --command "LOGIN_SHELL -l -c 'COMMAND'" --socket "$AGTERM_SOCKET"
   ```

   `COMMAND` is that `command`, as `codex --no-daemon --model gpt-6.3-astra -c
   model_reasoning_effort=high \"Read BRIEF and follow it.\"` for the seat
   `codex/gpt-6.3-astra:high`. The line has no `LEM_PLUGIN_COMMIT=` and no `--plugin-dir`: Codex
   loads its installed plugin, as `plan-talk.md`, step 1, says for a Codex defender. On the
   fallback, its agent is the part of its `fallback` line before the `/`: on `codex`, `COMMAND`
   is the `fallback_command` that `lem seat show` prints, and on `claude`, the first command
   above takes the fallback's `MODEL` and `EFFORT`. Keep the first prompt as the line gives it:
   Lem reads the task from it, for the proof of the owner's typed word in the companion.

   The command prints the new session's id: keep it, since every step below and the stage's wait
   take it.
3. **Read its start**, once its first turn ended or a bound passed:

   ```bash
   agtermctl session wait --target ID --until completed --until blocked --timeout 120 --socket "$AGTERM_SOCKET"
   ```

   The 120 seconds are a guess, not measured. Exit 0 is the end of its first turn, and 124 the
   bound with the turn still running. Then read its screen, `agtermctl session text --target ID
   --socket "$AGTERM_SOCKET"`, for an error of the kinds of `second-opinion.md` (`missing`,
   `login`, `tokens`, `usage-limit`, `model`) in the last lines the agent wrote, Claude Code's or
   Codex's words (`command not found: codex` is `missing`): Claude Code with a model it cannot use
   stays open and shows the error, so a live agent is no start. An error is a start that failed,
   with its kind and its words, and no error is a start, also at the bound.
   Exit 2 is a node that left the tree at once: the command failed. Open it again with `--wait`
   after `--no-select`, read its screen for the error, and close it (step 5).
4. **Mark it waiting**, after a start and only once its first turn ended: after exit 124, first
   wait for that end with no bound, `agtermctl session wait --target ID --until completed --until
   blocked --socket "$AGTERM_SOCKET"`, with `run_in_background`, since the turn may outlast the
   Bash tool's limit of 10 minutes. Then:

   ```bash
   agtermctl session status blocked --blink --auto-reset --target ID --socket "$AGTERM_SOCKET"
   ```

   It is `mark-waiting` of `../claude-code.md` on the companion's id: the companion's own turn-end
   hooks set it active again, so the mark comes after its turn, and no turn of the companion runs
   before his answer. On Claude Code, the ways page, the task's Inbox thread over the companion,
   keeps the mark through the plugin's Stop hook, since `lem ask page` runs in the companion and
   writes its file, with its own process, under the companion's id. Codex runs no Stop hook of
   Lem's (`../codex.md`, "mark-waiting"), so on a Codex companion another status hook may set it
   `active` again while the ways page waits for him; the stage's line to him still names the
   companion.
   Codex asks "Trust this folder?" the first time it starts in a folder, and the answer is the
   owner's: when the screen at exit 124 shows that question, do not type into the pane. Mark the
   companion waiting and say the stage's line (step 4 of `stages/brainstorm.md`) before the wait
   with no bound, since he answers it in the companion; after that wait, mark it again and say no
   second line.
5. **Close it** once the stage has the pick, when no start came, and when the task is dropped:
   `agtermctl session close --target ID --socket "$AGTERM_SOCKET"`, the id from step 1 or 2. One
   that is gone from the tree needs no close.

Run from a task's session in agterm, on the seat (a probe of codex-brainstorm-seat, 2026-12-17,
codex-cli 0.178.0, Claude Code 2.1.352): steps 1 to 5 on Codex (`codex/gpt-6.3-astra:high`) and on
Claude Code (`claude/fable:high`), each with a brief of one line. Both first turns ended inside the
120 seconds, the mark still read `blocked` five seconds later, and the close left no node. Not run
yet: a companion opened on the fallback (only `lem seat show` printed its `fallback_command`); a
start that failed; Codex's trust question, since `MAIN` was a folder Codex trusted already; the
Claude Code line with `--plugin-dir`, since `lem session plugin-dir` printed none; and a whole
brainstorm, with the ways page and the owner's pick.
