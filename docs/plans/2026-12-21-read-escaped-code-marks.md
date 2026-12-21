# Read escaped code marks inside double quotes as plain text

careful: yes, because "Lem changes a developer's repository without his word" and "A decision that is the owner's is taken without him": the task changes what Lem's command hook reads as shell code inside a double-quoted word, and a misread there lets a `git push` or a `lem land merge --by owner` hidden in quotes pass a builder's reach rule unread.

## Acceptance criteria

Size: full, because the change touches the reader of the hook that guards a builder's git commands and the commands in the owner's name.

1. When a backtick inside a double-quoted argument has a backslash in front of it, the hook treats it as plain text and lets the command run, so ``lem decisions log SLUG --chose "names \`codex resume\`" --why "W"`` runs on the first try and the decision reads ``names `codex resume` ``.
   - no test: loud: on the base, the hook refuses the call with "Lem cannot read the line (a quote that does not close)"

2. When a dollar sign inside double quotes has a backslash in front of it, the hook treats it as plain text, so `lem task move SLUG building --line "the cost line reads \$(5) now"` runs on the first try and the line reads `the cost line reads $(5) now`.
   - no test: loud: on the base, a builder's `lem task move SLUG building --line "\$(git push) is the next step"` in the main checkout is refused as a git change, and after the change it runs

3. Shell code inside double quotes still counts as shell code, even when the same argument also has an escaped backtick, so the hook finds the `git push` in ``echo "names \`x\` and $(git push)"`` and in ``echo "names \`x\` and `git push`"``, and refuses a builder that runs either one in the main checkout, as it refuses `echo "$(git push)"` today.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_shell_parts.py` in `tests/unit/hooks/test_shell_parts.py`

4. A run of backslashes before a backtick or a dollar sign works as it does in Bash (an even number leaves the mark live, an odd number makes it plain text), so the hook finds `git push` in ``echo "\\`git push`"`` and finds no command in ``echo "\\\`git push\`"``.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_shell_parts.py` in `tests/unit/hooks/test_shell_parts.py`

5. Single quotes and an unclosed quote work as they do before this change: ``echo 'names \`x\`'`` holds no code, and `` lem task move SLUG building --line "names \`x\` `` (no closing quote) is still refused with the message that Lem cannot read the command.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_shell_parts.py` in `tests/unit/hooks/test_shell_parts.py`

6. The backlog no longer holds `docs/backlog/lem-s-command-hook-refuses-an-escaped-backtick-inside-double-quotes.md`, which this change fixes.
   - no test: loud: `git ls-files docs/backlog` does not list the file

## How it works

Inside a double-quoted word, each mark is read in its order:

```mermaid
flowchart TD
  A["A backtick or a dollar sign before an open bracket, inside double quotes"] --> B{"How many backslashes stand right before it?"}
  B -->|"none, or an even number"| C["The mark is live: the text is shell code, read as a line of its own"]
  B -->|"an odd number"| D["The mark is plain text: no shell code"]
```

## Rules and their places

**Inside a double-quoted word, a backtick or a `$(` is shell code only when no odd run of backslashes stands right before it, as Bash reads it.**

The search: `QUOTED_CODE`, `code_of`, `OPENED`, `"$("` and `` "`" `` in `src/lem/hooks/`, and the readers one layer up. Places:

- `src/lem/hooks/shell_parts.py`, `QUOTED_CODE` and `code_of` (with `closed`): the one place that finds shell code inside a double-quoted word. Task 1.
- `src/lem/hooks/reach_bash.py`, `commands`: reads the code lines `read` gives; no change.
- `src/lem/hooks/test_runs.py`, `test_start` through `shell_parts.parts`: takes no parts from a line whose quoted word holds code; it takes the parts of a line with only escaped marks after the change, as it does for any plain line; no change.

No other reader of double-quoted shell code is in `src/lem/hooks/` (the other backtick handling in `src/lem` reads Markdown, not shell).

## Tasks

1. `shell_parts` finds shell code inside a double-quoted word only at a backtick or a `$(` with no odd run of backslashes right before it: the start of the code, the end of a backtick span and the word's test for code all follow that one rule, for criteria 1 to 5. Tests first: the table of criteria 3 to 5 is a list of lines and the code each gives, which a red row tells the builder to make. Files: `src/lem/hooks/shell_parts.py`, the new `tests/unit/hooks/test_shell_parts.py` (the tester's), and the removal of the backlog item (criterion 6). The builder runs the decision text of the report, a criterion's text (`lem decisions criterion SLUG --changed 1 --was "..." --now "..." --why "..."`) and a state line, each with escaped marks and with inert words, through `shell_parts.read` and the hook's dispatcher, and quotes the results in its report.

## Decisions

- The change stays inside `shell_parts`'s search for code. `value_of`, which unquotes a word with `shlex.split`, keeps a backslash before a backtick inside double quotes (`names \`x\`` comes out with its backslashes), unlike Bash. No rule of the hook reads the text of such a word (the owner-word rule reads words like `--by owner` and `--typed`), so the ask's "keep the change local to that cause" holds, and that difference stays.
- A backtick span inside double quotes keeps its reading of today: the text between two live backticks is one line of code. Bash's own escapes inside the span are not followed, as they are not today.

## What it will not verify

- A live hook in a running Claude Code session: the builder runs the hook's dispatcher with the event a session sends, which is what the hook runs.
