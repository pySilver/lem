# Codex CLI

You run in the Codex CLI, in a pane of agterm. This file answers `README.md` beside it.

It is the core, read once per session. Where a capability's commands (`lem`, `agtermctl`, the
mailbox chat) are the same in both agents, this file names the part of `claude-code/` that gives
them: read that part at the first use of what it answers, once, and take each tool of Claude
Code's it names as this table says.

| Claude Code's tool | In Codex |
| --- | --- |
| the `Bash` tool | your shell tool |
| the `Bash` tool with `run_in_background` | `run-in-background` below |
| the `Agent` tool, a subagent | `spawn-builder`, `fan-out` and `ask-experts` below |
| the `Read` tool on a path | a read of that file with your shell tool |
| `TaskStop` with a task's name | a stop of the background process you started, by its id |
| `$CLAUDE_CODE_SESSION_ID` | `$CODEX_THREAD_ID`, this thread's id |

## lem

`lem` is the command of Lem's app, on the `PATH` of your shell: Homebrew's `lem`, or a
checkout's `.venv/bin/lem` after `uv sync`. Codex runs each `lem` command by the developer's
rule `prefix_rule(pattern=["lem"], decision="allow")`, outside its sandbox, so a `lem` command
writes Lem's state and reaches agterm's socket. The rule matches a plain call: run each `lem`
call alone, never inside `$(...)`, with a redirection or a `NAME=value` before it, before a pipe or
after an `&&` (Codex's text on escalation, rust-v0.172.0, read 2026-12-11). Lem writes no file
of his Codex settings: where the rule is not there, `lem doctor` names it and the line that adds
it.
Where the shell does not find `lem`, stop and tell the owner `brew install pySilver/tap/lem`.

## Outside the sandbox

Codex runs your shell commands in its sandbox, with no network. Two kinds need more: run each in
your own shell with Codex's escalation, which auto mode's automatic review grants or refuses,
asking nobody (the ruling "Lem assumes auto mode, in Claude Code and in Codex"). Never send a
refused command again in another form.

- **The review tool's round**, in the review agent: revmux's agents need the network and the
  Codex home. Granted with `--codex-sandbox read-only` (`spawn-builder` below); a review agent as
  `codex exec --sandbox danger-full-access --disable hooks` was refused twice.
- **A `git commit` of yours in the task's worktree**: Codex keeps `.git` read-only. Granted.

The review agent, the experts and a Codex persona of `lem-panel` are subagents, which the review
does not judge; a `codex exec` expert with the escalation was refused. The merge agent runs under
the `lem` rule, and a worker commits within its write profile (the trial below, 2026-12-11).

**Review without `claude`** needs a profile free of it through `synthesis` and `verify`
(only `codex-only` on the trial Mac, `revmux config`, 2026-12-11). For full coverage use the
default unless the session names another profile. Check every lens, model and effort
(`claude-code/review-tool.md`).

## The launch and the plugin

`lem session open SLUG` opens a task's session whose seat names Codex with this line, in an
agterm tab of the main checkout:

```
LEM_HOOK_BIN=HOOK LEM_PLUGIN_ROOT=PLUGIN LEM_AGENT=codex LEM_TASK=SLUG LEM_SEAT=SEAT codex --no-daemon --cd MAIN --model MODEL -c model_reasoning_effort=EFFORT "Read BRIEF and follow it."
```

`--no-daemon` keeps the session off Codex's shared daemon: the mailbox recipe refuses a Codex the
daemon runs (`is_codex_daemon` in its `mailbox-chat.py`), so that session would get none of Lem's
lines. The line names no sandbox and no approval policy: his own Codex settings decide them,
and Lem assumes that he runs Codex in auto mode, as in Claude Code. A permission prompt stops
the task until he answers it.

Lem's Codex plugin, `lem@lem` (`.codex-plugin/plugin.json`), brings the skills and three hooks
(`hooks/codex.json`), each run by Lem's app:

- **SessionStart**: starts the board server, puts the session on the task's record
  (`sessions.jsonl`, with `agent` codex and the line's seat), and after a compaction gives the
  newest state and any `handoff.md` back. A subagent of the session puts no line there (the trial
  below).
- **UserPromptSubmit**: the correction hook (`claude-code/correction-hook.md`). In Codex it reads
  the turn's origin in the rollout: a turn the mailbox recipe queued is Lem's, and only a turn
  typed in the terminal is the owner's.
- **PreToolUse** on the shell and `apply_patch`: the reach rule and load fence
  (`claude-code/task-session.md`).

The plugin has no server, no module and no hook that types into a pane. Codex has no plugin
reload (codex-cli 0.177.3, 2026-12-13): a new release waits for a session's next phase.
`lem session open` refuses a Codex seat while Codex skips Lem's SessionStart or PreToolUse
`reach` hook (`codex-plugin-missing`, `codex-hook-untrusted`, `codex-reach-hook-off`).

## Lem's lines

Lem sends each of its lines (a wake, "task merged") to the session as agterm pane mail, as for a
Claude Code session (`agtermctl msg send`). The Codex side of the mailbox recipe hands the mail to
this thread with `codex queue`, which starts a turn of its own: Lem never types into the box where
the owner types. The rollout marks that turn as queued. The plan talk's mail between the
defender and the reviewer comes the same way, and stays between those two.

## load-skill

A skill this repository ships, `lem-NAME`: read `SKILL_DIR/../lem-NAME/SKILL.md` with your shell
tool, where `SKILL_DIR` is the `lem` skill's folder, and do what it says. The question gate is
`lem-gate`, the persona panel `lem-panel`, the review tool `claude-code/review-tool.md`, the
tracker `claude-code/tracker.md`. Codex loads no `.claude/rules/`: before you change a path, run
`lem rules` on it and read each file it prints. A brief names those files for its agent too.

## spawn-builder

Every worker starts with `lem seat run`, with `run-in-background`:

```bash
lem seat run SLUG ROLE --brief FILE --report REPORT
```

`ROLE` is `builder`, `tester` or `writer`, `investigator` (a builder in the task's worktree,
which `stages/investigate.md` makes before it starts), or `scout` (a builder that reads, in the
main checkout, before the task has a worktree). Write the brief in the task directory, and give
the report file the stage names as `REPORT`. Lem puts the role's standing rules before the brief
(`agents/lem-ROLE.md`, the builder's for an investigator and a scout, or the project's own
`.claude/agents/lem-ROLE.md` while the seat is Lem's default) and starts the seat `lem seat show
SLUG ROLE` prints, the builder's for an investigator and a scout:

- a Codex worker runs `codex exec` in the task's worktree with a write profile on the command
  line: the worktree, its own git folders and the task directory. It commits there by itself.
- a Claude worker runs `claude -p` in the worktree with the developer's `CLAUDE.md`, skills,
  plugins and hooks.

The command prints the worker's last text as its reply, and writes the reply into `REPORT` unless
the worker wrote it in its run. Check the worker's commit in the task's worktree. Give a worker
only its own step.

**The landing's review agent** is no worker of `lem seat run`. It runs the review tool, and a
worker cannot: its write profile turns the network off, and its `codex exec` turns plugins off. It
is a subagent of yours, on your model and plugins, and it cannot ask the owner. Start it with
`spawn_agent`: `task_name: "review"`, `agent_type: "default"`, `fork_turns: "none"` (a fresh
agent), and as `message` the lines of `stages/land.md`, step 5, with any `Review limits:`,
early read too. Use `wait_agent` with a timeout under a minute and other work between waits.
Take its last message as the reply and close it. Its round
(`claude-code/review-tool.md`) is one shell call in the background with the escalation, as the
trial's ran (lem-scratch, 2026-12-11, codex-cli 0.177.1, revmux v0.4.1):

```bash
LEM_REVIEW=1 revmux --task SLUG --run RUN --profile PROFILE --codex-sandbox read-only --workdir "WORKTREE" --tasks-dir "TASK_DIR/reviews" --no-tui > "OUTPUT" 2> "LOG"
```

Keep `LEM_REVIEW=1` on every round, an early read too. Its agents inherit `LEM_TASK` for the
guards. The compaction hooks give them no handoff or decision command. The trial ran without
that mark in a subagent that had all the lead's turns.

**A worker's seat that failed.** On a `seat-run` refusal whose `why` names an error of
`claude-code/second-opinion.md`, apply "The fallback check" there with the current limits
in Constraints. Run `lem seat failed SLUG ROLE --seat "LINE" --error KIND --said "ITS WORDS"`
with its `--only-fallback` under a limit. Use the seat you opened for `LINE`. A scout's or
investigator's `ROLE` is `builder` here and in `lem seat show`; its retry keeps its own role
(`lem seat run SLUG scout ...` or `investigator`). Take `blocked: true` as `prompts/session.md`
says for a worker's block. Otherwise check the stand-in against the current limits
(`SKILL.md`) before you retry the worker on it.

## run-in-background

Codex has no notice when a command ends. Start the command as a background process of your shell
tool (`unified_exec`, stable and on in `codex features list` of codex-cli 0.176.0): keep its id,
go on with the work that does not need it, and look at it again while your turn goes on, with a
short wait for its output each time. Never run it in one call that blocks until it ends. Each
look returns to you, and a message the owner types while your turn runs joins the turn there
(`steer`, which codex-cli 0.176.0 lists as removed and on: no longer a switch). Read its end as
the stage says: the one JSON document, its `result` on exit 0 and its `refusal` on exit 1.

So while `lem ask page SLUG ID` waits, his typed answer reaches you at your next look: run `lem
ask took SLUG` with it, which closes the page, and the page command ends
(`claude-code/ask-owner.md`, "The page at the Mac"); the trial below showed it twice.

Keep your turn while a command runs that the stage waits for. A queued line of Lem's waits for
your turn's end. While one runs, start no second of its kind. Stop a check run with `lem land
checks SLUG --stop`.

## fan-out

Several at once, each as `run-in-background` says: a `lem seat run` for each worker as a
background process, or a subagent for each reader (`ask-experts` below).

## ask-experts and ask-merger

`claude-code/ask-experts.md`, with one change for an entry whose `agent` is `codex`: in place of
its `codex exec` line it is a subagent of yours, all at one moment: `spawn_agent` with
`task_name: "expert_NAME"`, `agent_type: "default"`, `fork_turns: "none"`, `model` and
`reasoning_effort` the entry's (each only when named), and the whole text of `BRIEF` as
`message`. Wait for each as for the review agent; write its last message word for word into its
`ANSWER` file and record it as that part says. Its brief keeps it reading, as for Claude Code's
`Plan` agent. The grilling's agents and a Codex seat of `lem-panel` start the same way. A probe
on the trial's Mac ran such an expert on `gpt-6.2-astra` with no question (2026-12-11).

An entry whose `agent` is `claude` runs, as a
background process, `claude --print --restricted --strict-mcp-config --permission-prompts none
--tools Read,Glob,Grep --add-dir "MAIN" --add-dir "ROOT" --model "MODEL" --effort "EFFORT"
--no-session-persistence < "BRIEF" > "ANSWER" 2> "ANSWER.log"`, in `WORKTREE`, with `--model` and
`--effort` only when the entry names them. Its file tools read only there and in each
`--add-dir`: `MAIN`, the main checkout (the task folder, the experts' folder); `ROOT`, the `root`
of `lem version`; and for an expert one more `--add-dir` per path of `files` in the question's
`record.json` outside `MAIN`, its folder. Not run yet. An entry's agent that is not on this Mac
is not in the list: `lem experts brief` leaves it out.

The merge agent of `claude-code/ask-merger.md`, whatever its seat's agent, starts as a background
process with

```bash
lem seat run SLUG merger --brief BRIEF --report ANSWER
```

`BRIEF` and `ANSWER` being the files that `ask-merger.md` names, which says what its exits mean.

The criteria read of `lem-panel` runs on this session's family: `lem cast run-dir SLUG` prints it
(`family` codex, and `seat`, this session's).

## open-task-session

- **A task's own session**: `lem session open SLUG`, on the agent its seat names.
- **The plan talk's pair**: `claude-code/plan-talk.md`. For a Codex defender, the pane's command
  is the `command` that `lem seat show SLUG planner` prints, Lem's one interactive Codex line.
- **The brainstorm's companion**: `claude-code/brainstorm.md`. For a Codex seat, the pane's
  command is the `command` that `lem seat show SLUG brainstorm` prints, Lem's one interactive
  Codex line, and for a Codex fallback its `fallback_command`.

## second-opinion

`claude-code/second-opinion.md`: the reviewer in the other pane of the pair, and its mail.

## The owner and the terminal

- **ask-owner and inbox-reply**: `claude-code/ask-owner.md`. The Inbox files this session's
  questions under its thread (`CODEX_THREAD_ID`), so his reply comes back into it.
- **A session's own id**: `AGTERM_SESSION_ID`, as in `claude-code.md`.
- **mark-waiting**: the `agtermctl session status` lines of `claude-code.md`. Codex runs no Stop
  hook of Lem's, so another status hook may set the session `active` while a page waits.
- **show-page**: `claude-code/show-page.md`.
- **take-screenshot**: `claude-code/take-screenshot.md`.
- **start-nap**: absent. A nap needs a fresh agent that writes in one folder and runs no command,
  and a Codex shell seat cannot hold that. Skip the nap, and log the missing capability.
- **The session's transcript**: `lem session talk` reads this thread's rollout. When Lem cannot
  tell who typed the first turn, ask the owner to say his request again in this session.
- **A here shape** reads `CODEX_THREAD_ID`'s rollout and refuses the shared daemon's threads
  (`codex-daemon`), which carry another pane's agterm ids: start `codex --no-daemon`. A refused
  task opens its own session.
- **Compaction**: Codex decides when. It shows no PreCompact output. In the task's session,
  keep the handoff as `SKILL.md` says when a choice, limit or failure calls for it. After
  compaction SessionStart gives the newest state and the handoff when present.
  Run `lem task show SLUG` and `lem decisions list SLUG` first. The record wins every conflict.

## Install the Codex plugin

Run the line of `lem doctor`'s row `Lem for Codex`: the marketplace at the tag of the release
that `lem version` names, then `codex plugin add lem@lem`. Then open `/hooks` in the Codex CLI and trust Lem's hooks there: an install grants no trust. Add
the `lem` rule above to his Codex rules, and the mailbox recipe's Codex side. `lem doctor` names
each part that is missing.

## Checked

Codex CLI 0.175.0, 2026-12-10, a private profile with a loopback model: the plugin ran
SessionStart and UserPromptSubmit, and a queued wake started a turn that the rollout told from a
typed one.

A Codex lead in agterm: 2026-12-11, codex-cli 0.177.1, agterm 0.46.1, a Mac with no
`claude`, every seat on Codex, auto mode. A fast-track task (pySilver/lem-scratch#36) and a
standard-track task (#37) reached green pull requests, both merged: the launch line, workers and
merge agents by `lem seat run`, a builder's commit and its refused write to the main checkout,
Lem's lines and two Inbox answers as queued turns, two answers typed during pages, and review
subagents for one read and for a round. Not shown: the correction hook in a live lead, the board
server's move of a page to the Inbox, and the `PATH` in a plan talk's panes.
