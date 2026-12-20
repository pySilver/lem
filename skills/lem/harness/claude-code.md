# Claude Code

You run in Claude Code. This file answers `README.md` beside it. It is the core, what every phase
needs, read once per session; each other capability and role has a part of its own in
`claude-code/` beside this file, which a session reads at the first use of that capability, once:

| Part | Answers |
| --- | --- |
| `claude-code/ask-owner.md` | `ask-owner` (an ask, a line or a page, his answer), and `inbox-reply` |
| `claude-code/review-tool.md` | the review tool |
| `claude-code/tracker.md` | the tracker |
| `claude-code/task-session.md` | `open-task-session` for a task's own session: its launch, the compaction, the load fence, the reach rule, a wake-up, the session's transcript (`lem session talk`) |
| `claude-code/plan-talk.md` | `open-task-session` for the plan talk's pair |
| `claude-code/brainstorm.md` | `open-task-session` for the brainstorm's companion: its open on the seat, its start read on its screen, its waiting mark, its close |
| `claude-code/second-opinion.md` | `second-opinion`: the reviewer's pane, and `reviewer-guard.json` beside it, the guard of a Claude Code reviewer |
| `claude-code/ask-experts.md` | `ask-experts`, for the experts and for the grilling of the criteria |
| `claude-code/ask-merger.md` | `ask-merger` |
| `claude-code/show-page.md` | `show-page`, and the board |
| `claude-code/take-screenshot.md` | `take-screenshot` |
| `claude-code/start-nap.md` | `start-nap` |
| `claude-code/correction-hook.md` | the correction hook |
| `claude-code/onboarding.md` | what only `/lem init` needs |
| `claude-code/owner-steps.md` | what the owner does himself: a folder's trust, agterm's keymap |

## lem

`lem` is the command of Lem's app, the package `lem` installed with a Python of its own
(Homebrew's `lem`, or a checkout's `.venv/bin/lem` after `uv sync`), on the Bash tool's `PATH`.
Use auto mode. The developer can run `/auto-mode-setup` and check Recently blocked in `/permissions`. Run each `lem` call alone and read what it prints. A refusal needs its own
result, so keep the call out of
`$(...)`, before a pipe or after an `&&`. Where the shell does not find it (`command not found`),
Lem's app is not installed, or its folder is not on the `PATH`: stop, and tell the owner the install
command, `brew install pySilver/tap/lem`. The plugin has no Python of its own.

## load-skill

A skill this repository ships, `lem-NAME`: the `Read` tool on `SKILL_DIR/../lem-NAME/SKILL.md`,
and then do what it says. In that file a `SKILL_DIR` that the file names as its own directory is
the folder of that file (`lem-linear` names the `lem` skill's). The `Skill` tool refuses these
skills: each has `disable-model-invocation: true`, so that it starts only for Lem and puts no
description in a session's list of skills. Do not try it on one first: its refusal tells
the agent not to follow the skill by other means (Claude Code 2.1.326, seen 2026-11-17), and the
read by its path is the one way these skills are meant to start. A skill of another tool (the
review tool) is the `Skill` tool. Do not load a skill whose instructions are already in context.

- the question gate: the `lem-gate` skill of this repository.
- the persona panel: the `lem-panel` skill of this repository. It finds the cast and the profile
  through the project's settings.
- the rules folder. Claude Code loads `.claude/rules/` by itself: a file with a `paths:` list
  when a matching file is read, the others in every session. Codex and the review tool's agents
  load nothing by themselves, so a brief, a review request and a review round name the files
  `lem rules` prints, which reads the `paths:` lists with the glob forms of Claude Code's page on
  that folder (read 2026-11-15) and finds rule files in subfolders and through links as that page
  says Claude Code does. For a review round, the files go into the review context the
  `revmux:revmux` skill writes, as paths to read first. A linked file in the rules folder is
  loaded, a linked rule with a `paths:` line when a matching file is read, and an `@` import line
  inside a rules file is not expanded, so a rules file cannot stand in for a moved one (Claude Code
  2.1.325, 2026-11-14).

## spawn-builder

The `Agent` tool with `subagent_type: "lem-builder"` when the session lists an agent of that
name, and with `subagent_type: "lem:lem-builder"` otherwise: Claude Code puts the name of the
plugin, `lem`, before its agent's, and the plain name then answers "Agent type 'lem-builder' not
found" (Claude Code 2.1.325, 2026-11-15). There is no fallback to another agent type: when the
session lists neither name, Lem's plugin is not installed here; say so, name `lem doctor`, and
stop.

Lem brings that agent, `agents/lem-builder.md` in Lem's repository. Its body holds the builder's
standing rules, so a brief stays short; its frontmatter sets the model and the effort, because a
subagent on another model than the session's does not take the session's effort. The
frontmatter of the builder, the tester and the writer also sets `experimental: {cacheTtl: "1h"}`,
which gives that agent a prompt cache of one hour in place of the five minutes every subagent
gets, also on a subscription (Claude Code's page on prompt caching, read 2026-12-12; from Claude
Code 2.1.248): a test run under `lem fence` often waits longer than that at the gate, and 628
cache misses of builders, testers and writers came after such a wait, whose median was 13.9
minutes (lem, 2026-11-27 to 2026-12-12). A developer's own `subagentPromptCacheTtl` or
`CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL` still wins over the key (that page; the variable set to
`5m` won in Claude Code 2.1.346, 2026-12-12).

A project that wants another builder keeps a file named `lem-builder.md` in its own
`.claude/agents/`: that agent is `lem-builder`, which the rule above picks first, and no setting
of Lem's is involved.

The tester and the writer start the same way: `subagent_type: "lem-tester"` when the session lists
an agent of that name, else `"lem:lem-tester"`, and `"lem-writer"`, else `"lem:lem-writer"`. Lem
brings both, `agents/lem-tester.md` and `agents/lem-writer.md`, and a project's own
`lem-tester.md` or `lem-writer.md` in its `.claude/agents/` replaces Lem's. When the session lists
neither name of one of them, say so, name `lem doctor`, whose rows "lem-tester agent" and
"lem-writer agent" give the fix, and stop.

**A seat from the settings.** Before the first builder of a task, read `lem seat show SLUG
builder`, and before the tester or the writer, `lem seat show SLUG tester` or `writer`; the
investigator and the scout sit on the builder's seat. Its `source` decides the start. When it is
`Lem's default`, start the agent as above. When a file of the settings names the seat, on any
agent and so also `claude/sonnet:low`, or a stand-in holds it, write the brief in the task
directory and run, with `run-in-background`:

```bash
lem seat run SLUG ROLE --brief FILE --report REPORT
```

For a tester with a probe in its brief, add `--probe NAME`. The tester can also edit
that probe. The lead removes it.

`ROLE` is `builder`, `tester`, `writer`, `investigator` (in the task's worktree) or `scout` (it
reads in the main checkout, before the task has a worktree), and `REPORT` the report file the
stage names. Lem starts the seat's agent, model and effort with the role's standing rules before
the brief: a Codex worker writes in the task's worktree, its git folders, the task
directory and the tester's named probe. It commits in the task's worktree.
A Claude worker keeps the developer's `CLAUDE.md`,
skills, plugins and hooks. It prints the agent's last text as the reply, and writes the reply
into `REPORT` unless the agent wrote that file in its run. A persona of a lead's read of its
criteria stays on the `Agent` tool (`lem-panel`). So does the landing's review agent of `stages/land.md`, which is no
worker of a seat: it starts as above, with `lem-builder` (else `lem:lem-builder`), whatever `lem
seat show SLUG builder` prints, because it runs the review tool, which a worker of `lem seat run`
cannot: a Codex worker has no network and no plugins, and a Claude worker's shell runs in a
sandbox that writes the worktree, its git folder, the task directory and any named tester probe.

**A worker's seat that failed.** When `lem seat run` exits 1 with `seat-run` and its `why`
holds an error of `claude-code/second-opinion.md` (`missing`, `login`, `tokens`, `usage-limit`,
`model`), apply "The fallback check" there with the worker's current limits in Constraints.
Run `lem seat failed SLUG ROLE --seat "LINE" --error KIND --said "ITS WORDS"` with its
`--only-fallback` under a limit. Use the `seat` you opened for `LINE`. An investigator's or
a scout's `ROLE` is `builder` here and in `lem seat show`; its retry keeps its own role
(`lem seat run SLUG scout ...` or `investigator`). Take `blocked: true` as
`prompts/session.md` says for a worker's block. Otherwise check the stand-in against
the current limits (`SKILL.md`) before you retry the worker on it.

The brief gives the task's worktree as an absolute path; do not pass `isolation: "worktree"`.
Agents run in the background and you are told when one ends: never predict a builder's report,
and never poll for it. A builder's end reaches you twice, as its message and then as a
notification that points at that message: act on the first only.

Claude Code may refuse a builder the write of its report file, with "Subagents should return
findings as text, not write report files" (Claude Code 2.1.325, 2026-11-15). So a builder never
counts on that write, and never takes another tool to get the file written, which goes around a
guard: when the write is refused, its reply is the whole report, and the one who started it
writes the file from the reply, as the stage files say.

The lead is the task's session itself, so each builder of a plan is a subagent of that session,
one level down. The persona agents of a lead's read of its acceptance criteria start the same way.
These are builders too, each with its brief: the scout of an interview (`prompts/scout.md`), the
investigator of a bug or a question (`prompts/investigator.md`) and the fast track's one builder
(`prompts/small.md`), each started from the task's session, where its reply comes; and the
reviewer of the proposals (`prompts/proposals.md`), started from the retro's session, which no
task owns. A builder has no pane of its own, so no reviewer sits beside it and the owner cannot
type to it; for that reason a careful or large plan gets a pair for its talk, which needs the
reviewer's pane and the mailbox.

## run-in-background

The `Bash` tool with `run_in_background`, on the plain command as the stage gives it:
`lem land run SLUG` for a landing's start, base and checks, `lem land checks SLUG` for checks the
session runs by itself, `lem land round SLUG ...` for a review round (`claude-code/review-tool.md`,
with `agst` before it when `agst` is on the `PATH`), `lem session wait SLUG --until STATE,...` for
the end of another session's work (it looks every 10 seconds, a guess; it also ends when that
task's session is gone from agterm's tree, with `"gone": true`, its `session`, the task's `status`
and a `say` that names `lem session open SLUG --why dead`; with `--companion ID` it ends too when
that companion is gone, with `"gone": true` and its `companion`; its other ends print
`"gone": false`), the `lem session close` line that `lem session next` prints, and
`lem session close-job`, the last step of a scheduled night, and of a scheduled retro or scan
that sent the owner no review to answer, which waits while the owner has its session selected
(its JSON says `closed`, false for a session gone from agterm's tree; its refusal, on exit 1, names whose the session is, or says "no session to close" with no
agterm session). Keep the name of each background task you started, and while one runs start no
second of its kind.

The tool names the background task and tells you when the command exits, also while the session
waits between two of the owner's messages: the Bash tool's description in Claude Code 2.1.328
(read 2026-11-19) says that it "re-invokes you when it exits", and the end of a background
`codex exec` woke an idle session on 2026-11-19. Then read the output file it named: the
command's one JSON document, its `result` on exit 0, its `refusal` (`code`, `why`, `fix`) on
exit 1. The tool's limit of 10 minutes (600000 ms, the same description) is the foreground's, so
a longer check suite runs to its end here.

A background command that an earlier session started is not yours, and its end wakes that session
only. To stop a watch or a wait of yours, when the owner says so, the `TaskStop` tool with its
name; a watch then ends with exit 1 and says that it was stopped. Stop the checks with
`lem land checks SLUG --stop`, never with `TaskStop` alone: that ends the shell and may leave the
script's process running with its lock, while `--stop` reaches it by the process id the lock
names, also from another session.

## fan-out

Several `Agent` calls in one message. The `Workflow` tool only when the owner asked for one.

## A task session's system prompt

`lem session open` launches a task's own session with three texts at the end of its system
prompt (`claude-code/task-session.md`): `SKILL.md`, this file and `prompts/session.md`, of the
release whose `lem` opened it. The header of `claude-code/system-prompt.md` comes above them and
names that release, its root and `SKILL_DIR`; each text sits below a line that names its path
under the root. A session that holds them reads none of them with the `Read` tool, and takes the
header's steps before theirs. The plan talk's pair gets none of them: its launch is its own
(`claude-code/plan-talk.md`).

## A session's own id

`AGTERM_SESSION_ID`, which agterm sets in each session's environment: `printenv AGTERM_SESSION_ID`
with the Bash tool prints it. It is the id `lem session open` logged, which `lem session list`
gives as `session`; compare the two with no regard to case.

## mark-waiting

`agtermctl session status blocked --blink --auto-reset --target "$AGTERM_SESSION_ID"`: the sidebar
marks the session, and the mark goes back to idle once the owner visits it (the options of
`agtermctl session status --help`, read 2026-11-21). Run (lem, 2026-11-23): other status hooks set
the session `active` again at the end of its turn. `lem ask page` marks the session `blocked` when
its page opens, and writes the page's small file under the session's agterm id; while that page's
program runs (for a talk's page, the task's Inbox thread, the `lem ask page` itself), the plugin's
Stop hook (`stop`) reads the file and sets the session `blocked` again. The file goes when the page
ends. With no page, the same hook sets the session `blocked` again, only over `active` or
`completed`, while a line of its own waits in its terminal: a line of an open, or a task's line or
its hold of a request or an order, placed in its session, of this agterm session, pane and
conversation. An `idle` mark, the owner's visit, stays; a line answered, withdrawn or moved to his
Inbox marks nothing. Run with a fake `agtermctl` only (lem, 2026-12-20).

Its reverse, for an answer from the Inbox while the owner never visited the session
(`inbox-reply`): `agtermctl session status idle --target "$AGTERM_SESSION_ID"` (the states of the
same help, read 2026-11-22). Not run yet.

## Auto mode

In auto mode the classifier refuses these to the agent also after the owner's yes (mybaze,
2026-11-07): a push to another repository than the session's own, the registration of a hook that
sends prompts to an outside service, and the install of a scheduler, whose login agent counts as
persistence. When the classifier refuses a step, give the owner the exact command on one line and
go on; never send the step again in another form. It blocked the merge agent's merge,
`lem land merge SLUG --by merger`, in one task's session and let it through in another
(pySilver/lem-scratch#12, 2026-11-21), so no step rests on that call: the board's server runs it.
