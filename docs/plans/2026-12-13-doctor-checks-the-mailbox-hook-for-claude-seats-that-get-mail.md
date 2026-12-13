# lem doctor checks the mailbox hook for each Claude Code seat that gets mail

careful: no. The change makes `lem doctor` read the mailbox waiter in `~/.claude/settings.json` in one more case and corrects a docs page; I read it against each topic: it writes no file of the developer's (the row only decodes the file, and criterion 1 keeps it unchanged), installs no hook, touches no record, landing step, setting or ruling, and the mailbox chat stays required as the ruling says.

## Acceptance criteria

Size: full, because an autonomous task takes the standard track; the change is one part of `lem doctor` and a section of the install page.

1. When the task session runs on Codex and the planner or reviewer runs on Claude Code, with no fallback on another agent, `lem doctor` shows a required row for the Claude Code mailbox hook. The row fails when `~/.claude/settings.json` lacks the hook on any of `SessionStart`, `Stop`, `UserPromptSubmit` or `StopFailure`; it names the roles on Claude Code that need it and why (without it they do not wake for the plan talk's messages), gives the block of each missing event, and leaves the file unchanged.
   1. The project's `.lem/settings.toml` says `session = "codex/gpt-6.3-astra:high"` under `[seats]` and names no planner, reviewer or fallback, so each is Lem's default, `claude/opus:high`.
   2. `~/.claude/settings.json` has the `mailbox-chat.py claude-hook` waiter on `SessionStart`, `Stop` and `UserPromptSubmit`, and not on `StopFailure`.
   3. `lem doctor` shows the Claude Code mailbox hook row as required and not found; its text names the planner and the reviewer and why they need it, names `StopFailure` and gives the block of that event.
   4. The settings file is byte for byte the same after the run.
   5. With the waiter on all four events, the row is found.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/doctor/test_mailbox_stop_failure.py` in `tests/unit/settings/doctor/test_mailbox_stop_failure.py`
2. The Claude Code mailbox hook row is only recommended, a warning that does not fail `lem doctor`, when every planner or reviewer on Claude Code has a fallback on another agent whose program is on this Mac's PATH; otherwise it is required, and the row says which of the two applies on this Mac.
   1. The project of criterion 1 adds `fallback = "codex/gpt-6.3-astra:high"`, and `codex` is on the PATH.
   2. The waiter is missing on `StopFailure`.
   3. `lem doctor` shows the Claude Code mailbox hook row as recommended and not found, says that the fallback on Codex covers the planner and the reviewer on this Mac, and does not fail for that row.
   4. With the fallback at Lem's default, `claude/opus:high`, the same Mac shows the row as required: a fallback on Claude Code meets the same missing hook.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/doctor/test_mailbox_stop_failure.py` in `tests/unit/settings/doctor/test_mailbox_stop_failure.py`
3. On every Mac and in every project, even one where all of Lem's agents run on Codex, `lem doctor` marks the mailbox program `mailbox-chat.py` as required when it is not on the PATH, and the row says in one line what the program is and how to install it.
   1. The project of criterion 2, with its Codex fallback, on a Mac with no `mailbox-chat.py`: the `mailbox-chat` row is required and not found.
   2. A project with every seat on Codex, on a Mac with no `mailbox-chat.py`: the `mailbox-chat` row is required and not found.
   - no test: caught by test_a_mac_with_only_codex_and_every_seat_on_codex_has_no_missing_claude_code_row in `tests/unit/settings/doctor/test_codex_seats.py`, run with `.venv/bin/python -I -B tests --level unit tests/unit/settings/doctor/test_codex_seats.py`
4. A project with every seat on Codex gets no Claude Code mailbox hook row: on a Mac with `mailbox-chat.py` on the PATH and no `~/.claude/settings.json`, `lem doctor` shows no row of that hook, and the `mailbox-chat` row is found.
   - no test: the base already shows no Claude Code mailbox hook row in an all-Codex project, so a test passes on the base; an extra row would only ask more of the developer, writes nothing and bends no ruling, so it reaches no topic
5. The install page says that with Lem's default settings, where the task session, the planner and the reviewer run on Claude Code, you add the Claude Code mailbox hook to your own `~/.claude/settings.json` yourself, shows the block to paste, and says the hook is only recommended when the task session runs on Codex and each planner or reviewer on Claude Code has a fallback on another agent whose program is on the PATH; it no longer says that `lem doctor` checks only the mailbox program when the task session runs on Codex.
   - no test: a docs page, which reaches no topic and no compatibility rule; the writer built it and looked at it at five widths (`reports/02-install-page.md`)

## How it works

Which mailbox rows `lem doctor` shows, by the project's seats. Each "required" turns "recommended" when each seat that needs the part has a fallback on another agent whose program is on the PATH, but for the program and a Claude Code session, which never do.

```mermaid
flowchart TD
  A["lem doctor reads the project's seats"] --> P["The mailbox-chat program row: required in every project"]
  A --> B{"Where does the task session run?"}
  B -->|"Claude Code"| C["The mailbox-chat row also reads the Claude Code hook: required"]
  B -->|"Codex"| D{"Does a planner or reviewer run on Claude Code?"}
  D -->|"yes"| E["A Claude Code mailbox hook row: required, or recommended under a fallback on another agent"]
  D -->|"no"| F["No Claude Code hook row"]
```

## Tasks

1. **The Claude Code hook row for a Codex session** (criteria 1 to 4). In `src/lem/cli/doctor/active.py`, `codex_session_parts` keeps the program row of `mailbox-chat` as it is (required, `tool_row` of `tool_words.MAILBOX`), and adds a Claude Code mailbox hook row when `needs.need(CLAUDE, seated.GETS_MAIL)` is not None, with that need. Its text names the roles on Claude Code that need it (the planner, the reviewer, or both) and why: without it they do not wake for the plan talk's messages. When a fallback on another agent covers them on this Mac, so that the row is recommended, its text says so; when not, it says that no such fallback covers them. In `src/lem/cli/doctor/mailbox.py`, the hook's read (the settings file, `disableAllHooks`, the four `EVENTS`, the block of each missing event) becomes a function of its own that the new row and `mailbox_row` share, so that the Claude Code session's `mailbox-chat` row keeps its words and its behavior. The program row of a Codex session gets text of its own: today it keeps `MAILBOX.without_it`, which sends the developer to the Claude Code hook and to a detail with the block that this row never gives (`src/lem/cli/doctor/tool_words.py`, `MAILBOX`; `src/lem/cli/doctor/tools.py`, `tool_row`). For criterion 3, a missing program's row, in a Claude Code session and in a Codex session, says in one line what `mailbox-chat.py` is (agterm's two-agent mailbox chat recipe) and how to install it (the recipe's setup link), as `codex_mailbox.mailbox_rows` words its own missing program. The row writes nothing. The docstrings of both modules and of `codex_session_parts` say the new case. The task removes the backlog item it fixes, `docs/backlog/lem-doctor-checks-no-claude-code-mailbox-hook-for-a-claude-reviewer-of-a-codex-session.md`, in its commit: the criteria cover its whole run. Tests after: the row's name and the function it calls come from the code's shape.
2. **The install page** (criterion 5), the writer's. `docs/install.md`, "The StopFailure hook": the sentence "When `seats.session` names Codex, `lem doctor` does not read this file: it looks only for `mailbox-chat.py` on your `PATH`" becomes false; the section says that with Lem's default settings (the task session, the planner and the reviewer on Claude Code) the developer adds the hook to his own `~/.claude/settings.json` himself, keeps the block to paste, and says that the hook is only recommended when the task session runs on Codex and each planner or reviewer on Claude Code has a fallback on another agent whose program is on the PATH, so a fallback on Claude Code does not count. It gives no steps to remove the hook (decision 7). Read `docs/codex.md` and the "Set up Codex" steps of `docs/install.md` for a sentence the change makes false, and keep each page in ASD-STE100.

## Decisions

- The Claude Code session keeps its one `mailbox-chat` row, which checks the program and the hook together: that session has no stand-in, so both are required there, and a split would change rows nobody asked to change. A Codex session shows the program and the hook as two rows, since a stand-in can make the hook recommended while the program stays required (the owner's ask: "Keep the mailbox program required").
- The checks the ask names ("Use a temporary home for the checks. Check a Codex lead with a Claude Code reviewer. Check a project with all seats on Codex.") are runs of `lem doctor` from the worktree's `.venv` with `HOME` set to a temporary folder, the builder's proof in its report; whether a criterion also gets a test is the tester's, by rule 2 of "The rules of a test".

## Not verified

- The wake of a real Claude Code reviewer pane by the hook: the task changes what `lem doctor` reports, not the recipe's hook.
