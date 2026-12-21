# Read escaped code marks inside double quotes as plain text

careful: yes, because "Lem changes a developer's repository without his word" and "A decision that is the owner's is taken without him": the task changes what Lem's command hook reads as shell code inside a double-quoted word, and a misread there lets a `git push` or a `lem land merge --by owner` hidden in quotes pass a builder's reach rule unread.

## Acceptance criteria

Size: full, because the change touches the reader of the hook that guards a builder's git commands and the commands in the owner's name.

1. When a backtick inside a double-quoted argument has a backslash in front of it, the hook treats it as plain text and lets the command run, so ``lem decisions log SLUG --chose "names \`codex resume\`" --why "W"`` runs on the first try and the decision reads ``names `codex resume` ``.
   - no test: loud: on the base, the hook refuses the call with "Lem cannot read the line (a quote that does not close)"

2. When a dollar sign inside double quotes has a backslash in front of it, the hook treats it as plain text, so `lem task move SLUG building --line "the cost line reads \$(5) now"` runs on the first try and the line reads `the cost line reads $(5) now`.
   - no test: loud: on the base, a builder's `lem task move SLUG building --line "\$(git push) is the next step"` in the main checkout is refused as a git change, and after the change it runs

3. Shell code inside double quotes still counts as shell code, even when the same argument also has an escaped backtick, so the hook finds the `git push` in ``echo "names \`x\` and $(git push)"`` and in ``echo "names \`x\` and `git push`"``, and refuses a builder that runs either one in the main checkout, as it refuses `echo "$(git push)"` today.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_reach.py` in `tests/unit/hooks/test_reach.py`

4. A run of backslashes before a backtick or a dollar sign works as it does in Bash (an even number leaves the mark live, an odd number makes it plain text), so the hook finds `git push` in ``echo "\\`git push`"`` and finds no command in ``echo "\\\`git push\`"``.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_reach.py` in `tests/unit/hooks/test_reach.py`

5. Single quotes and an unclosed quote work as they do before this change: ``echo 'names \`x\`'`` holds no code, and `` lem task move SLUG building --line "names \`x\` `` (no closing quote) is still refused with the message that Lem cannot read the command.
   - no test: loud: the change reads only a double-quoted word (`QUOTED_CODE`, `code_of` and the double-quoted part of `value_of`), so a single-quoted word keeps its reading, and an unclosed quote stays a ValueError that the hook refuses with "Lem cannot read the line"; both give the base's result, so no row can fail before the change (rule 5 of the tester's rules)

6. The backlog no longer holds `docs/backlog/lem-s-command-hook-refuses-an-escaped-backtick-inside-double-quotes.md`, which this change fixes.
   - no test: loud: `git ls-files docs/backlog` does not list the file

## How it works

Inside a double-quoted word, each mark is read in its order:

```mermaid
flowchart TD
  A["A backtick or a dollar sign before an open bracket, inside double quotes"] --> B{"How many backslashes stand right before it?"}
  B -->|"none, or an even number"| C["The mark is live: the text is shell code, read as a line of its own"]
  B -->|"an odd number"| D["The mark is plain text: no shell code"]
  C --> E["Every live mark of the word gives its code, each a line of its own: each $( up to the ) that closes it, and each live backtick span; the text between them is no code"]
  D --> F["The word's value has the mark without the one backslash, as Bash gives it to the command"]
  F --> G["A second shell (bash -c, eval) reads that value, so a backtick that was plain here is live there"]
```

## Rules and their places

**Inside a double-quoted word, a backtick or a `$(` is shell code only when no odd run of backslashes stands right before it, as Bash reads it.**

**A double-quoted word gives its command what Bash gives: a `\$` or a `` \` `` inside double quotes becomes `$` or `` ` ``, with no backslash.** (Added in the talk, question 2.)

The search: `QUOTED_CODE`, `code_of`, `OPENED`, `"$("`, `` "`" ``, `value_of`, `unquoted` and `shlex` in `src/lem/hooks/`, and the readers one layer up. Places:

- `src/lem/hooks/shell_parts.py`, `QUOTED_CODE` and `code_of` (with `ended`, `closing` and `followed`): the one place that finds shell code inside a double-quoted word. Task 1.
- `src/lem/hooks/shell_parts.py`, `value_of`: the one place that unquotes a word, for `unquoted` (every word of a part) and `end_line` (the end word of a here-document). Task 1, for the second rule.
- `src/lem/hooks/reach_bash.py`, `commands`: reads the code lines `read` gives; no change.
- `src/lem/hooks/reach_bash.py`, `refusal` and `UNREAD`: a `ValueError` of `read` is the refusal of a line Lem cannot read; its text names a `$(...)` whose end Lem cannot tell beside a quote that does not close (review 3).
- `src/lem/hooks/reach_bash.py`, `inner` and `shell_code`: read the value of the word after `bash -c` and the words after `eval` as a line of their own, so they take the second rule from `value_of`; no change.
- `src/lem/hooks/test_runs.py`, `test_start` through `shell_parts.parts`: takes no parts from a line whose quoted word holds code; it takes the parts of a line with only escaped marks after the change, as it does for any plain line; no change.
- `src/lem/hooks/reach_owner.py`, `in_his_name` and `matched`: read words such as `--by owner`, `--typed` and `--reply`, and no text of a quoted value; no change.

No other reader of double-quoted shell code is in `src/lem/hooks/` (the other backtick handling in `src/lem` reads Markdown, not shell; `shlex` in `test_runs.py` splits the settings' test entries, and the `shlex` of `src/lem` outside the hooks quotes Lem's own commands, no agent's line).

## Tasks

1. `shell_parts` finds shell code inside a double-quoted word only at a backtick or a `$(` with no odd run of backslashes right before it: the start of the code, the end of a backtick span and the word's test for code all follow that one rule, for criteria 1 to 5. `code_of` gives the code of every live mark of the word, in its order: each live `$(` outside every backtick span up to the `)` that closes it, and each live backtick span outside every `$(...)` text, each as a line of its own, which the hook reads from the folder of the word's command; the text between them is no code (review 1, must-fixes 1 and 2; review 2, must-fixes 1 and 2; review 3, must-fixes 1 and 2). A word with both no longer drops a backtick span before its `$(`, and a backtick inside the `$(...)` text is read only when that text is read as a line of its own: a backticked command in a commit message's here-document, `git commit -m "$(cat <<'EOF' ...)"`, stays text, as today. `value_of` gives a double-quoted `\$` and `` \` `` as `$` and `` ` ``, as Bash gives them to the command, so that `bash -c` and `eval` (`reach_bash.inner`) read the live mark the next shell reads.

   Tests first, with no new test function (the suite is at `BUDGET`, 1,181 of 1,181 at 48c732737, by `tests/budget.py`): the tester adds rows to the `refused` list of `test_criterion_13_a_git_change_runs_only_in_the_tasks_worktree_on_its_own_refs` in `tests/unit/hooks/test_reach.py` (rule 4 of the tester's rules, an existing case first), each a builder's line in the main checkout that the hook must refuse as a git change, with the task's worktree in its reason. Each row fails on the base:
   - ``echo "names \`x\` and `git commit -m x`"`` (criterion 3): the base reads `xgit commit -m x` and lets it run.
   - ``echo "`git commit -m x` and $(true)"`` (criterion 3, the word with both): the base reads only `true` and lets it run.
   - ``echo "\\\`a\` and \\`git commit -m x`"`` (criterion 4, an odd run and an even run in one word): the base reads `agit commit -m x` and lets it run; a rule that takes any backslash as an escape lets it run too.
   - ``bash -c "echo \`git commit -m x\`"`` and ``eval "echo \`git commit -m x\`"`` (criterion 3, the code a second shell reads): the base refuses them as a line it cannot read, with no worktree in the reason; a change of `code_of` alone lets them run.

   The examples of criteria 3 and 4 that the base already reads right (``echo "names \`x\` and $(git push)"``, ``echo "\\`git push`"``) and criterion 5 get no row: no row can fail on the base (rule 5 of the tester's rules).

   Files: `src/lem/hooks/shell_parts.py`, `tests/unit/hooks/test_reach.py` (the tester's), and the removal of the backlog item (criterion 6). The builder runs, through `shell_parts.read` and the hook's dispatcher with a builder's event in the main checkout, each with escaped marks and inert words, and quotes the results in its report: the decision of the report, `lem decisions log SLUG --what W --chose "names \`codex resume\`" --why W --by lead`; a criterion's text, `lem decisions criterion SLUG --changed 1 --was "names \`x\`" --now "names \`y\`" --why W --by lead`; and two state lines, `lem task move SLUG building --line "names \`codex resume\`"` (the request's "Done when": escaped backticks in each of the three) and `lem task move SLUG building --line "the cost line reads \$(5) now"` (criterion 2). It runs none of them as a `lem` call, which would write a record; it shows the value each argument has with Bash's own `printf '%s\n'` of the same quoted word, and with `value_of`.

## Decisions

- The change stays inside `shell_parts`, and `value_of` is a part of it: it unquotes a double-quoted `\$` and `` \` `` as Bash does, and `shlex.split` keeps the rest of its work (`\\` and `\"`, which it already unquotes). Its value is what `reach_bash.inner` reads after `bash -c` and `eval`; with the backslash kept, a backtick that the outer read finds plain is plain in the inner read too, while the next shell runs it (the talk, question 2). A `\` before a new line inside double quotes keeps its reading of today.
- A backtick span inside double quotes keeps its reading of today: the text between two live backticks is one line of code. Bash's own escapes inside the span are not followed, as they are not today.
- Each `$(...)` ends at the `)` that closes it, as Bash finds it: past quotes, comments, here-document bodies, backtick spans and inner brackets (review 2, must-fixes 1 and 2). So an escaped `\$(` after a live `$(` is text, and ``"$(printf one) and \$(printf two)"`` reads one `printf`, as Bash runs it; the talk's question 3 kept the over-read of the end at the last `)`, which this replaces. A `$(...)` with no `)` that closes it runs to the end of its double-quoted token, all read as code. Where a `case`, a `$'...'` or a `${...}` with more than plain text (`${x:-)}`) stands in the `$(...)` text before the `)` found, also when a backslash and a new line split it (`ca\` and `se` on the next line), Lem cannot tell the end, and the hook refuses the line as one it cannot read when it names `git`, `gh` or `lem`, as it refuses a quote that does not close: no second read beside the exact one, and no grammar of the shell's keywords (review 3, must-fixes 1 and 2, the owner's repair note; review 4, must-fix 1). A plain `${NAME}` keeps the exact read. A double quote inside a quoted `$(...)` still ends the token for Lem's tokens while Bash reads on. So once a mark of a line runs to the end of its token, each later double-quoted token of the line is read also from its first live `$(` to its last `)`, as one line, as the base read it (review 6, must-fix 1): `"$(echo "a"; $(true); git commit -m x)"` gives `git commit -m x`. The code after the inner quote that no later `$(` holds stays unread, as on the base (`"$(cd "/main" && git push)"`, review 4, r4.1): a `worth: later` item, since a refusal of it refused ordinary lines that the base read, such as `"$(git rev-parse "HEAD")"` (review 5, must-fix 3).

## What it will not verify

- A live hook in a running Claude Code session: the builder runs the hook's dispatcher with the event a session sends, which is what the hook runs.

## Plan talk

Who argued the plan:

- the reviewer: Codex, GPT 6.3 Astra at high, as its pane's status line showed (the seat `codex/gpt-6.3-astra:high`, from `.lem/settings.local.toml`); another family than the defender's.
- the defender: Claude Code, Opus 5.5 at high, as its pane's status line showed.

The list, as the reviewer gave it (no question 1: both paragraphs of the say-back agreed with the criteria and the code):

2. `value_of` keeps the backslash of a double-quoted `` \` ``, so `reach_bash.inner` misses the live backtick that `bash -c` and `eval` run once `code_of` stops reading the outer one (`src/lem/hooks/reach_bash.py`, `inner`). **Settled**, repaired in a668b8e39 by a changed decision: `value_of` unquotes a double-quoted `\$` and `` \` `` as Bash does; the reviewer's later point (the place line says `reach_owner` reads no quoted text, while `reach.faulted` gives `matched` the raw event) was refuted: `faulted` calls no `shell_parts` function, so the change cannot reach it. Settled by the two, not checked by the review.
3. A word with live code reads only its first `$(` to its last `)` and drops its backtick spans (`"`git push` and $(true)"` reads only `true`), and an escaped `\$(` after a live `$(` is over-read (`shell_parts.py`, `code_of`, `closed`). **A design choice.** The repair in a668b8e39 (every live backtick span is a line of code) held: the reviewer showed that it reads backticks inside the `$(...)` text, such as `` `printf two` `` in single quotes, and probe5 showed it reads a backticked `git push` in a here-document commit message, `git commit -m "$(cat <<'EOF' ...)"`, which the base skips, so a builder's own commit is refused. Position of the repair: read every live span, which finds the missed code (cite: probe4 on the base). Position of the reviewer: the repair gives false refusals of quoted text inside `$(...)`, and the kept `\$(` over-read goes against criterion 2 when the word has live code (cite: `code_of`, `tokens`, and the here-document case of `test_criterion_13`). It went to `stages/plan.md`, step 5, with a third option: read each live backtick span only outside the `$(...)` text. The gate judged it checkable by a probe of `reach_bash.commands` on five lines, and the probe (`probe_options_q3.py` in the task directory, `code_of` replaced in memory) showed that option the best on every line: it finds `` `git push` `` before a `$(`, which the base misses, reads no backtick in a commit message's here-document or in single quotes inside `$(...)`, which the repair's first form read, and finds `git push` in `"$(echo `git push`)"`; the `\$(` over-read is the same in all three. Task 1 holds that option (decision 10, by the gate).
4. A new table function puts the suite over `BUDGET`, 1,181 of 1,181 (`tests/budget.py`). **Settled**, repaired in a668b8e39: the tests are rows of the `refused` list of `test_criterion_13`, with no new function. Settled by the two, not checked by the review.
5. Rows of criteria 4 and 5 cannot fail on the base, and a table of code cannot show the open-quote refusal (`agents/lem-tester.md`, rules 2 and 5). **Settled**, repaired in a668b8e39: task 1 names each row with its failure on the base, and criterion 5 has a loud no-test line. Settled by the two, not checked by the review.
6. The calls of criterion 1 and task 1 lack required options of `lem decisions log` and `lem decisions criterion`. **A design choice.** The repair in a668b8e39 (complete calls, run through the hook only) closed the options; the reviewer then held that `task.md`'s "Done when" asks for escaped backticks in the state line too, while task 1's state line has only `\$`. Position of the defender: the approved criteria are the contract, and criterion 2 names the state line with `\$(5)` (cite: the lem skill, the criteria are "the contract in plain language"). Position of the reviewer: `skills/lem/stages/plan-criteria.md` takes one example per rule from `task.md`, and `REVIEW.md` checks the acceptance case against the request, so the builder's probe should hold a state line with escaped backticks too. It went to `stages/plan.md`, step 5: the gate judged it checkable by `task.md`'s "Done when" and `REVIEW.md`'s "Check the acceptance case against the original request", and the reversed option is in task 1: a second state line with escaped backticks (decision 9, by the gate).

Mechanisms the repairs added:

- `value_of` unquotes `\$` and `` \` `` inside double quotes (question 2): it changed decision 1, which rested only on the planner's choice; the reviewer's word: at the cause.
- `code_of` reads each live backtick span outside the `$(...)` text (question 3): it changed task 1's reading of a word with both marks, from existing code; the reviewer's word on the repair's first form (every live span): at the cause; it then held a second time, and the ladder's gate took the form outside the `$(...)` text.

Raised after the first turn, not argued: none. Additions refused as unpriced: none.

What changed in the plan, by question and by task (a668b8e39):

- question 2: task 1 and "Decisions", decision 1 (`value_of`); "Rules and their places", a second rule and the places `value_of`, `reach_bash.inner` and `shell_code`, and `reach_owner`; "How it works", the value and the second shell.
- question 3: task 1 (`code_of` reads each live mark, a backtick span only outside the `$(...)` text, by the gate's pick); "Decisions", the kept over-read of `\$(`; "How it works", every live mark.
- question 4: criteria 3 and 4's test lines and task 1: rows of `test_criterion_13` in `tests/unit/hooks/test_reach.py`.
- question 5: task 1's rows, each with its failure on the base; criterion 5's no-test line.
- question 6: task 1's builder check with complete calls, through the hook only.
