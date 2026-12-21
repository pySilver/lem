# Claude Code: second-opinion

A part of `../claude-code.md`, read when a session opens the reviewer's pane.

## second-opinion

The reviewer is a second agent in the split pane of the session that asks (the pair of a plan
talk, for a careful or large plan); the owner reads both panes. Its seat is the one that `lem seat
show SLUG reviewer` prints, and no other: the seat in use for the task, parsed as `lem
settings show` gives one, with its `agent` (`claude` or `codex`), its `model`, its `effort`,
`seat`, the line as written, and `from`. `from` is `stand-in` while a stand-in holds that seat for
the task, else the path of the file the seat comes from (the repository's `.lem/settings.local.toml`,
its `.lem/settings.toml`, or `~/.config/lem/settings.toml`), or `Lem's default`, which is
`claude/opus:high`. A reviewer's seat always names all three parts. The effort is the one of its pane for the plan
talk, which is the one thing this pane opens for. Keep the `seat` you opened: a failure names it.

The owner sets the seat in his own words ("use AGENT/MODEL:EFFORT as the reviewer here"), for
one repository on this machine or for each repository on it that names none (`commands.md`, "What
his plain words reach"). Never change the seat by yourself, and never write a file of the
settings.

**When the reviewer's agent gives an error**, these are the kinds of `lem seat failed`:

- `missing`: the program is not on this Mac, `command not found: codex` (or `claude`) on the
  pane's screen;
- `login`: the agent's own message that it has no login;
- `tokens`: its message that it has no tokens;
- `usage-limit`: its message that it reached a usage limit;
- `model`: its message that it does not know the model.

You see it on the pane's screen, `agtermctl session text --pane-id TOKEN --target
"$AGTERM_SESSION_ID" --socket "$AGTERM_SOCKET"` (`--pane right` in place of `--pane-id TOKEN`
until a first open gives the token, step 1), at the open of step 2 and whenever you read the
pane, or in a reply. The words change with each release of Codex and Claude Code, so the KIND is
your read of them. A slow reviewer is no error: wait for it, however long its turn takes, and
it gets no row in "Waits for you". An agent that ended with words of another kind gets no
stand-in: open the same seat once more at step 2; after a second such end, mark the session as
waiting for the owner (`mark-waiting`) first, then say it in one line, the last text of your
turn.

**When the reviewer's agent waits at a prompt that only the owner answers**, such as Codex's
"Trust this folder?" or "Hooks need review: N hooks are new or changed", that is no error and no
step that waits for his word in the defender's pane. Run, with `run-in-background`:

```bash
lem seat prompt SLUG reviewer --pane-id TOKEN --said "WORDS"
```

`TOKEN` is the reviewer pane's stable token (step 1), and `WORDS` the prompt's words as one line
of its screen shows them, such as `Hooks need review`. The command reads that pane's visible
screen and its program by the token, and writes nothing into any pane. While the words show, it
holds the task for the owner's step: the row in "Waits for you", and his Inbox's note when the
Inbox is on, names the task, the pane and the prompt, and is the one notice. The defender takes
its `end` by `prompts/defender.md`, step 5: the end wakes a defender whose agent hears of a
command's end, and one whose agent hears of none, as on Codex, keeps its turn until the command
ends. Never type into that pane, answer,
hide or go around the prompt, replace the reviewer, or change a trust or a setting of the agent,
in any file. The three cases stay apart:

- a reviewer that works slowly and shows no prompt gets no row, and the talk waits for it;
- a reviewer whose agent ended at the prompt or after it loses its row (`gone`), and the defender
  opens the same seat once more, as for any agent that ended;
- a prompt that still waits keeps its row for as long as it waits: nothing times it out.

**The fallback check.** Before `lem seat failed`, the defender reads `talk-brief.md`
again for the reviewer's current limits. The task's session takes the limits of the seat
that failed from Constraints, for either pane, a worker or the merger. With a limit on
the seat, model or effort, read
`result.seats.fallback` of `lem settings show`. When it fits, add `--only-fallback "SEAT"`
to the failure command, with the fallback's exact `seat`. When it is null or breaks a
limit, add `--only-fallback none`. If the settings now name a different fallback, the
command blocks the task for a retry. With no limit, use the command as it stands.

For the reviewer run

```bash
lem seat failed SLUG reviewer --seat "LINE" --error KIND --said "ITS WORDS"
```

`LINE` is the `seat` you opened, as `lem seat show` printed it, and `ITS WORDS` the agent's own
line of the error. The command alone decides, and you take what it prints:

- a seat to open: close the pane (`agtermctl session split close --target "$AGTERM_SESSION_ID"
  --socket "$AGTERM_SOCKET"`), say its `say` in one line, and open that seat at step 2. It is the
  fallback seat, which stands in for the reviewer from now on: the next `lem seat show SLUG
  reviewer` prints it too.
- `blocked: true`: the task is `blocked` with the seat and the error, and "Waits for you" shows
  it. Close the pane, say its `say` in one line, and stop: the talk ends with the block, and the
  owner's "go on" tries the seat again.

Every report names the seat and its `from`: a `from` that is the path of `.lem/settings.local.toml`
or of `~/.config/lem/settings.toml` says that the reviewer is this machine's choice, and `stand-in` that it stood in
for the seat that failed. The report says "same family" when it is.

1. **Is a reviewer there?** `mailbox-chat.py status` names the other pane's stable token as
   `peerPane`, and what serves it as `receiver`: `claude`, `codex` or `none`. Keep the token:
   after the first open, each read of the reviewer's pane and each type into it goes by
   `--pane-id TOKEN`, never by a side, since a swap of the panes moves the sides. Before any open,
   type or restart, also at a defender's start again, read that pane:
   - first the task's hold: when `hold_line` of `lem task show SLUG` opens with "waits for the
     owner's step: the reviewer's agent waits at its prompt", a defender before you left the
     reviewer at its prompt. Run `lem seat prompt` with the words in that line's first quotes and
     the token, whatever the pane shows (`--pane-id none` when the session has no split, so no
     token), and take its end by `prompts/defender.md`, step 5;
   - then its screen, `agtermctl session text --pane-id TOKEN --target "$AGTERM_SESSION_ID"
     --socket "$AGTERM_SOCKET"`, and its program in `agtermctl tree --json`: of the session's
     `surfaces`, the one whose `paneID` is TOKEN gives its side by its `kind`, and its program is
     the session's `foreground` for `left` and its `splitForeground` for `right`. A prompt of the
     agent that only the owner answers is `lem seat prompt`, never an open, a type or a restart.
     An agent that runs with no prompt while `receiver` says `none` is a slow start: wait for it.
     An agent that `receiver` names is ready for step 3. A pane gone, or a shell after an agent
     ran there, is an agent that ended: the same seat once more at step 2, or `lem seat failed`
     when its screen shows one of the errors above. Only no split, or a shell where no agent ran
     yet, is opened at step 2.
2. **Open the seat** when step 1 says so. Before each start, a
   stand-in's too, read `talk-brief.md` again. Check the seat, model and effort that
   `lem seat show SLUG reviewer` now prints against the current `Limits:` there.
   When the seat breaks a limit, leave it closed. Name the seat and the limit as a step
   for the owner (`prompts/defender.md`, step 5). On his word to retry, follow `SKILL.md`
   for an excluded stand-in (`lem seat again SLUG --stand-in reviewer`), then read the
   brief and the seat again. Open only a seat that fits:
   - `agtermctl session split on --target "$AGTERM_SESSION_ID" --socket "$AGTERM_SOCKET"`, when
     there is no split;
   - write the launch line to a file and type it into the right pane with
     `agtermctl session type --stdin --pane right --target "$AGTERM_SESSION_ID" --socket "$AGTERM_SOCKET" < FILE`.
     That is the first open, before a token is known. The same seat once more, in a pane that
     still holds the token, takes `--pane-id TOKEN` in place of `--pane right`, so that a swap of
     the panes never types into the defender's own pane; when no pane holds the token, the split
     is gone, and the open is a first open again.
     The line starts the agent with the reviewer's brief, `prompts/reviewer.md` in this skill's
     directory, by absolute path:
     - Codex: `codex --no-daemon -m "MODEL" -c "model_reasoning_effort=EFFORT" -a never -c 'default_permissions="lem_review"' -c "permissions.lem_review.filesystem={\":root\"=\"read\",\"/tmp/mailbox-chat-$AGTERM_PANE_ID.txt\"=\"write\"}" "$(cat "PATH/prompts/reviewer.md")"`.
       A Codex pane receives mail only after its first prompt, and the brief is that prompt.
       `$AGTERM_PANE_ID` stays as written: the reviewer pane's own shell expands it to its id.
       The profile `lem_review` reads the whole machine and writes one file, the reviewer's
       mailbox reply file `/tmp/mailbox-chat-<pane>.txt`, which the Codex mailbox recipe writes
       before `mailbox-chat.py say --file`; a bare `-s read-only` refuses that file and stops the
       talk (codex-cli 0.169.0, 2026-11-21), and `-a never` keeps a refused write from going to an
       approval reviewer of the developer's own Codex configuration. In two plan talks in agterm
       (codex-cli 0.169.0, 2026-11-22) Codex refused the reviewer's writes to the plan and to a
       file beside its reply file, took `/tmp` for `/private/tmp` by itself, and sent the reply.
       The profile does not hold a command that the developer's own Codex rules allow (an `allow`
       prefix rule in `~/.codex/rules/`): it runs outside the sandbox, by Codex's design and by
       his word for every Codex session, and the mailbox's own send is such a command.
       The profile lives on this line only: Lem writes no file of the developer's Codex settings.
     - Claude Code: `claude --model "MODEL" --effort "EFFORT" --settings "PATH/harness/claude-code/reviewer-guard.json" --append-system-prompt "$(cat "PATH/prompts/reviewer.md")" "You are the reviewer. Wait for the first message. Write each answer into a file under /tmp, then send it with mailbox-chat.py say --file PATH as a shell command of its own, with nothing before or after it."`
       The `PATH` after `--file` in the first prompt stays as written: the reviewer puts its own
       file there. The guard, `harness/claude-code/reviewer-guard.json` in this skill's
       directory, takes the file tools away (`Edit`, `Write`, `NotebookEdit` under
       `permissions.deny`) and runs every shell command in Claude Code's sandbox, with no retry
       outside it. Auto mode still checks each command. The
       sandbox refuses a write in the home folder (`denyWrite` of `~`), in the working directory
       (the deny rule `Edit(./**)`, since a `.` in `denyWrite` of a settings file means that
       file's own folder) and to every Unix socket, agterm's too; it writes `/private/tmp`
       (an `allowWrite` of `/tmp` opened nothing on macOS) and its own temp folder. The one send,
       `mailbox-chat.py say --file PATH`, runs outside the sandbox and reaches agterm; joined to
       another command in one shell call it stays inside and cannot, so the first prompt asks for
       it as a shell command of its own. In two plan talks in agterm and `claude -p` probe runs
       (Claude Code 2.1.330, 2026-11-23) Claude Code refused the reviewer's writes to the plan, to
       a second worktree and to the home folder, and the same under `bypassPermissions`, and the
       reply reached the defender; the talk that tried the writes had one more sentence in its
       first prompt, which asked for them. The guard does not hold what the developer's own
       Claude Code settings open: an `excludedCommands` entry runs outside the sandbox, an
       `allowUnixSockets` grant of agterm's socket lets a sandboxed command start a session with
       any command, and a write grant outside the home folder stays writable; nor a repository
       under `/tmp`. The guard lives on this line only: Lem writes no file of the developer's
       Claude Code settings.
     Keep the quotes around each value you put in: a skill's folder with a space splits a bare
     path, and zsh stops a bare model such as `opus[1m]` with "no matches found".
     `MODEL` and `EFFORT` are the `model` and the `effort` that `lem seat show SLUG reviewer`
     printed.
   - read the model and the effort back from the pane's status line, and name those in the
     report, never the ones you asked for. When the status line shows no model or no effort (a
     status line of the owner's own may hide them), the report says `unread` for each, never the
     seat's value.
   - read `agtermctl tree --json` and confirm that the reviewer pane's program is that agent: the
     session's `splitForeground` after a first open, the program of the token's side (step 1)
     after the same seat once more; then `mailbox-chat.py status` again, and keep its `peerPane`
     as the token. A pane whose agent is gone, or whose screen shows one of the errors above, is
     a seat that failed: run `lem seat failed` as above.
   - Codex asks "Trust this folder?" the first time it starts in a repository, and "Hooks need
     review: N hooks are new or changed" when a hook it runs is new or changed, Lem's own after an
     update of Lem too (`hooks/codex.json`). Each prompt that only the owner answers, of Codex or
     of Claude Code, saves his answer in his own configuration, so it is his: run `lem seat
     prompt` as above, and never type into the pane. `mailbox-chat.py status` says `codex` once
     the pane listens.
   Under agterm's Live sessions mode, `agtermctl session restart --pane-id TOKEN --command LINE`
   starts the same line without typing; in the other restore modes it is refused.
3. **Send the request** through the `mailbox-chat` skill: the plan's path, the directory to work
   in, the task it belongs to, the owner's `directions.md` by its absolute path when the task
   directory has it, and the rule files that cover it (`lem rules`, with the plan's files or
   `--range`). A message that names git goes from a file, never a heredoc.
4. **The reply arrives in this pane by itself.** Never poll for it, and check every claim it makes
   about the code with your own read before you act on it.
   A reply that may not be whole ("so far", a numbered point with no end) is answered in the same
   turn: accept or dispute its points and ask whether
   more follows. End the turn to wait only when the reviewer said that more follows.
5. **A reviewer is fresh for each review.** Before the next one, `agtermctl session split close`
   on this session ends the pane and its agent, and step 2 opens a new one. The dispute of a
   review's points and the check of the fixes it asked for belong to that review and stay in its
   pane. A plan talk is one review: every turn of it goes to the same pane, but for a reviewer that
   failed, whose stand-in opens in that pane again and goes on from the talk's turns so far
   (`stages/talk.md`).
   A new pane is not always a new Codex. With agterm's cookbook recipe for Codex session resume
   installed, a `codex` typed in a session continues that session's conversation: its wrapper
   keeps the session's Codex thread in `~/.codex/agterm/SESSION-ID` (the id in lower case), and
   every pane opened after it continues that thread (2026-11-14). So before the launch of step
   2, remove that file when it is there; after the launch, the pane's status line must show a
   context near zero. A reviewer that carries the last review reads the next one
   with it.

Say in the report which family reviewed. Two agents of one family agree more easily than two of
different ones; the report says "same family" when that was the case.

Not run yet: a reviewer that gives one of these errors in a real talk, and either line in a
pane whose login shell is not fish. Both lines ran in fish only, and their status lines showed
the seat's model and effort (Codex 2026-11-22, Claude Code 2026-11-23).
