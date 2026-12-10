# Codex CLI

Run `lem` from the app on the session's PATH. In a development checkout use its
`.venv/bin/lem`. The plugin supplies the skills and hooks. The app supplies the
commands, task records and worktree. Read the capability only when its stage needs it.

## Skills and roles

- **load-skill.** Read the sibling skill's `SKILL.md` from the installed plugin. Use the
  project rules that `lem rules` lists for the affected paths.
- **The question gate** uses `lem-gate`. **The persona panel** uses `lem-panel` with
  the project's cast. **The tracker** uses the skill that the project's settings name.
- **The review tool.** Use the project's configured revmux profile and lenses. Start it in the main
  checkout so it reads the project's review configuration. Pass `--workdir WORKTREE`
  and `--tasks-dir TASK_DIR/reviews`. Use a profile whose roster can run on this
  machine and covers the lenses the stage needs. Read the findings on exit 0 or 1.
  A higher exit code means the round failed. A tool the stage requires must be available before that stage can finish.

## Codex permissions

The Codex lead uses the `workspace-write` sandbox. Read the selected seat with
`lem seat show SLUG ROLE`. The command uses files. A write to the task record needs access to
its directory under the main checkout, even when Codex works in a linked worktree.

The terminal owns the sessions. Opening a task session, opening the plan talk's pair and
showing a page need the terminal's socket. When Codex cannot reach it, request native approval
for the individual Lem command. Give the full command, task and brief or page path where
applicable. Keep the approval specific to that action. A trusted SessionStart hook registers
the lead. Shell commands use the shell's own permissions.

`lem land next SLUG` fetches the base when it needs the current ref. Its update to
`FETCH_HEAD` or the remote-tracking ref can need native approval. Retry the individual
command with that approval when the sandbox refuses its Git write.

A child seat needs its native profile and access to its model provider.
If the sandbox blocks them, request approval for the specific seat and brief,
for example `lem seat run SLUG reviewer --brief FILE`. Lem applies the role's
access to the child. If native policy denies the action, report the blocked stage.

Checked with Codex CLI 0.175.0 on 2026-12-10. A sandboxed lead read its seat and review
record. A separate call ran a one-turn reviewer in the task's worktree. The native agents
used a local model fixture.
[Codex approvals](https://developers.openai.com/codex/agent-approvals-security/)

## Seats

- **spawn-builder.** Put the assigned step and the absolute path to the task's worktree
  in the brief. Run `lem seat run SLUG builder --brief FILE`. Lem puts the standing rules of
  `agents/lem-builder.md` before the brief, or the project's own `.claude/agents/lem-builder.md`
  when the seat is Lem's default. For a Codex builder, put "The brief" of `worker-commit.md` at
  the end of its brief. Take the agent's final text from the response. If it names a Git
  metadata refusal, take the step in `worker-commit.md`. Check its commit in the task's
  worktree. Give a builder only its own step.
- **The tester and the writer.** Write the role's brief in the task directory. Run
  `lem seat run SLUG tester --brief FILE` or `lem seat run SLUG writer --brief FILE`.
  Each command reads that role's standing rules from the plugin, uses its configured seat
  and returns its report. The lead checks the commit in the task worktree. A Codex worker
  takes `worker-commit.md` as the builder does.
- **open-task-session.** Run `lem session open SLUG` for the task. Lem chooses its
  configured session seat. A Codex lead uses the installed Codex plugin and its
  reviewed SessionStart hook. Codex receives the task's model and effort when the seat
  names them. Each session has a native thread ID and a task brief.
- **The plan talk and second-opinion.** In agterm, use the procedures of
  `claude-code/plan-talk.md` and `claude-code/second-opinion.md`. Their `agtermctl` and
  `mailbox-chat` commands are the same in Codex. A one-turn review uses
  `lem seat run SLUG reviewer --brief FILE`.
- **ask-merger.** Run `lem seat run SLUG merger --brief FILE`. Save the final text in
  the answer file the landing stage named. The merger's opinion needs a read-only seat.
- **fan-out and ask-experts.** Use the agents, models, effort and answer paths that the
  stage's brief names. Start independent experts in parallel. Give each expert a fresh
  read-only session. A Codex expert uses `codex exec --sandbox read-only --ephemeral`,
  with `--cd` for its worktree, `--model` for its model, and
  `-c model_reasoning_effort=EFFORT` for its effort. Supply its brief on standard input.
  Use `--output-last-message ANSWER` for its exact reply. An expert on a different
  harness needs that harness. Report a seat failure to the stage's fallback rule.
- **run-in-background.** Start the command in the session's command tool. Keep its process
  ID and read its actual exit status. A Codex CLI with no completion notification must
  wait on the process before it ends the turn, or give the wait to a supported worker.
- **start-nap.** A nap needs a fresh agent that can write inside one folder and cannot run
  commands. A normal Codex shell seat cannot enforce that permission set. Skip the nap on
  that seat and record the missing capability.

## The owner and the terminal

- **ask-owner and inbox-reply.** Use `lem ask` as the stage directs. A task question has
  one open location. Use `lem ask page SLUG ID` to show the question in its terminal.
  Read the answer for that question. A closed page or an unreadable answer supplies no
  decision. Use the Plannotator Inbox for an unattended question when it is available.
- **mark-waiting and show-page.** The question command sets the waiting mark. Use the
  procedures of `claude-code/show-page.md` for a report and for the board.
- **take-screenshot.** Use the project's browser test tool at the CSS size and device
  scale the brief requests. Save the PNG in the assigned path. Report a browser or
  application that the seat cannot reach.
- **The session talk.** Use `lem session talk` in the Codex CLI thread where the owner
  asked. Lem reads the rollout for that native ID. The first turn can also come from a CLI
  argument. If Lem cannot verify its origin, have the owner repeat the request in the same
  open session. Keep the original request in the task record.
- **Compaction.** Save the handoff the stage needs before context runs low. Codex ignores
  plain output from PreCompact hooks. Its next SessionStart hook restores the task's
  record and saved handoff after compaction.

## Install the Codex plugin

Add a clean release checkout or the app's packaged plugin directory as a local marketplace.
The marketplace entry includes its whole source directory. Use a directory that contains
only distributable files. From the directory that holds the marketplace, run:

```sh
codex plugin marketplace add .
codex plugin add lem@lem
codex plugin list --marketplace lem --json
```

Open `/hooks` in the Codex CLI. Review Lem's hooks there. A plugin installation does not
grant hook trust. A session can start after Codex reports the root SessionStart hook as
enabled and trusted. A project that disables it needs a configuration change there.

Checked with Codex CLI 0.175.0, 2026-12-10, in a private profile with a loopback model
fixture. The installed plugin ran SessionStart and UserPromptSubmit. A queued wake
started another turn in the same idle interactive session. The native rollout distinguished
that wake from text typed into the terminal.
