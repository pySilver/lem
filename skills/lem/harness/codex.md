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
after an `&&` (Codex's text on escalation, rust-v0.172.0, read through ctx7 on 2026-12-11: a
command with a redirection, a substitution or a variable is not matched against the rules). Lem writes no file of his
Codex settings: where the rule is not there, `lem doctor` names it and the line that adds it.
Where the shell does not find `lem`, stop and tell the owner `brew install pySilver/tap/lem`.

## Outside the sandbox

Codex runs your shell commands in its sandbox. Three kinds of command need more than it gives:
run each in your own shell and ask Codex for its escalation, which auto mode grants (the ruling
"Lem assumes auto mode, in Claude Code and in Codex"; a Claude lead's shell command takes the same
path). Reasoned from Codex's default sandbox for a trusted folder, `workspace-write`, where the
network is off; not run yet.

- **The landing's review agent**, and so the review tool's round, which runs inside it: revmux
  starts agents of its own, which need the network and writes in the Codex home. You start that
  agent's process with the escalation (`spawn-builder` below), and the round runs outside the
  sandbox with it.
- **A `codex exec` line of yours**: an expert of `ask-experts`, and a Codex persona of
  `lem-panel`'s read, which need the network to reach the model.
- **A `git commit` of yours in the task's worktree**: Codex keeps `.git` read-only under a
  writable root.

The merge agent needs no escalation: `lem seat run` starts it, and the `lem` rule runs that
outside the sandbox (`ask-experts and ask-merger` below). A worker commits by itself, within the
write profile `lem seat run` gives it.

**The review tool on a Mac with no `claude`.** A round there takes a profile whose roster and
stages start no `claude`, as `revmux config` prints each profile. On the trial's Mac only
`codex-only` was one: each other profile, the full set `comprehensive` too, starts `claude` in an
agent or in its `synthesis` or `verify` stage (`revmux config`, 2026-12-11). A careful task gets
the full set, the profile the review tool's config names as its default
(`claude-code/review-tool.md`): on such a Mac that default must be a profile that runs there, or
the careful review cannot run.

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

- **SessionStart**: puts the session on the task's record (`sessions.jsonl`, with `agent` codex
  and the line's seat), says the one line when the plugin and the app are two versions, and after
  a compaction gives the task's record and its `handoff.md` back.
- **UserPromptSubmit**: the correction hook (`claude-code/correction-hook.md`). In Codex it reads
  the turn's origin in the rollout: a turn the mailbox recipe queued is Lem's, and only a turn
  typed in the terminal is the owner's.
- **PreToolUse** on the shell: the load fence (`claude-code/task-session.md`).

The plugin has no server and no hook that types into a pane. `lem session open` refuses a
Codex seat while Codex lists no trusted SessionStart hook of `lem@lem` (`codex-plugin-missing`,
`codex-hook-untrusted`) or while its version is not the app's (`codex-plugin-mismatch`); each
refusal names its fix.

## Lem's lines

Lem sends each of its lines (a wake, "task merged") to the session as agterm pane mail, as for a
Claude Code session (`agtermctl msg send`). The Codex side of the mailbox recipe hands the mail to
this thread with `codex queue`, which starts a turn of its own: Lem never types into the box where
the owner types. The rollout marks that turn as queued. The plan talk's mail between the defender
and the reviewer comes the same way, and stays between those two.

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

The command prints the worker's last text as its reply, and writes the reply into `REPORT` when
the worker wrote no report. Check the worker's commit in the task's worktree. Give a worker only
its own step.

**The landing's review agent** is no worker of `lem seat run`. It runs the review tool, and a
worker cannot: its write profile turns the network off, and its `codex exec` turns plugins off. It
runs on this session's own agent. Write the stage's one line and the four lines under it into
`BRIEF` in the task directory, and start it from your shell as a background process that asks for
its escalation (`Outside the sandbox` above), in the task's worktree:

```bash
codex exec --sandbox danger-full-access --disable hooks -m "MODEL" -c "model_reasoning_effort=EFFORT" -C "WORKTREE" -o "REPLY" - < "BRIEF" > "REPLY.log" 2>&1
```

`MODEL` and `EFFORT` are those of `lem seat show SLUG session`, each flag only when it prints
one. `--sandbox danger-full-access` (`codex exec --help`, codex-cli 0.176.0) runs it outside
Codex's sandbox: a sandbox inside yours could not start the review tool's own `codex exec` agents
(reasoned). Plugins stay on, so their skills load. `--disable hooks`, as on a worker's start:
with your launch line's `LEM_TASK`, Lem's SessionStart would record it as the task's newest
session (reasoned). `-o` (`--output-last-message`) writes its last text into `REPLY`, the reply
`stages/land.md` waits for. A non-zero exit or an empty `REPLY` is a review agent that did not
answer; `REPLY.log` says why. Not run yet: the trial below records it.

**A seat that failed.** When `lem seat run` exits 1 with `seat-run`, read its `why` for the kind
of `second-opinion.md` (`missing`, `login`, `tokens`, `usage-limit`, `model`). For one of them run
`lem seat failed SLUG ROLE --seat "LINE" --error KIND --said "ITS WORDS"`, with `LINE` the `seat`
that `lem seat show` printed. An investigator and a scout sit on the builder's seat: their
`ROLE` there is `builder`. It prints the fallback that stands in, whose seat the next `lem seat
run` takes, or `blocked: true`: then the task is blocked, and you take the block as the stage says.

The persona agents of a lead's read of its criteria start as `lem-panel` says, on this
session's family (`ask-experts` below).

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
(`claude-code/ask-owner.md`, "The page at the Mac"). Not run yet: the trial below records it.

Keep your turn while a command runs that the stage waits for. A queued line of Lem's waits for
your turn's end. While one runs, start no second of its kind. Stop a check run with `lem land
checks SLUG --stop`.

## fan-out

Several background processes at once, each as `run-in-background` says: a `lem seat run` for each
worker, or a `codex exec` for each reader.

## ask-experts and ask-merger

`claude-code/ask-experts.md`, with each `codex exec` line as a background process that asks for
its escalation (`Outside the sandbox` above). An entry whose `agent` is `claude` runs, as a
background process, `claude --print --restricted --strict-mcp-config --permission-prompts none
--tools Read,Glob,Grep --model "MODEL" --effort "EFFORT" --no-session-persistence < "BRIEF" >
"ANSWER" 2> "ANSWER.log"`, in `WORKTREE`, with `--model` and `--effort` only when the entry names them. Not run yet. An entry's
agent that is not on this Mac is not in the list: `lem experts brief` leaves it out.

The merge agent of `claude-code/ask-merger.md`, whatever its seat's agent, starts as a background
process with

```bash
lem seat run SLUG merger --brief BRIEF --report ANSWER
```

`BRIEF` and `ANSWER` being the files that `ask-merger.md` names. It runs the seat that `lem seat
show SLUG merger` prints, the fallback's after a `lem seat failed`, and writes the agent's reply
into `ANSWER` when the agent wrote none. An exit 1 with `seat-run` is an error of the agent: read
its kind in the `why`, as "A seat that failed" above says, and go on as `ask-merger.md` says for
that error. Any other non-zero exit, or an empty `ANSWER`, is a merge agent that did not answer.

The criteria read of `lem-panel` runs on this session's family: `lem cast run-dir SLUG` prints it
(`family` codex, and `seat`, this session's).

## open-task-session

- **A task's own session**: `lem session open SLUG`, on the agent its seat names.
- **The plan talk's pair**: `claude-code/plan-talk.md`. For a Codex defender, the pane's command
  is the `command` that `lem seat show SLUG planner` prints, Lem's one interactive Codex line.
- **The brainstorm's companion**: `claude-code/brainstorm.md`; its seat is Claude Code's only.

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
- **Compaction**: write the handoff the stage needs before the context runs low. Codex shows no
  PreCompact hook's output; its next SessionStart gives the record and `handoff.md` back.

## Install the Codex plugin

From a folder that holds a release of Lem and nothing else (its `.agents/plugins/marketplace.json`
names it whole):

```sh
codex plugin marketplace add .
codex plugin add lem@lem
codex plugin list --marketplace lem --json
```

Then open `/hooks` in the Codex CLI and trust Lem's hooks there: an install grants no trust. Add
the `lem` rule above to his Codex rules, and the mailbox recipe's Codex side. `lem doctor` names
each part that is missing.

## Checked

Codex CLI 0.175.0, 2026-12-10, in a private profile with a loopback model fixture: the installed
plugin ran SessionStart and UserPromptSubmit; a queued wake started another turn in the same idle
interactive session; the rollout told that wake from a turn typed in the terminal.

A task with a Codex lead in agterm: not run yet. Its trial writes here its date, the codex-cli
version and the agterm version (TRIAL: DATE, codex-cli VERSION, agterm VERSION).
