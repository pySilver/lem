# Read escaped code marks inside double quotes as plain text

careful: yes, because "Lem changes a developer's repository without his word" and "A decision that is the owner's is taken without him": the task changes what Lem's command hook reads as shell code inside a double-quoted word, and a misread there lets a `git push` or a `lem land merge --by owner` hidden in quotes pass a builder's reach rule unread.

## Acceptance criteria

Size: full, because the change touches the reader of the hook that guards a builder's git commands and the commands in the owner's name.

1. When a backtick inside a double-quoted argument has a backslash in front of it, the hook treats it as plain text and lets the command run, so ``lem decisions log SLUG --what W --chose "names \`codex resume\`" --why "W" --by lead`` runs on the first try and the decision reads ``names `codex resume` ``.
   - no test: loud: on the base, the hook refuses the call with "Lem cannot read the line (a quote that does not close)"

2. When a dollar sign inside double quotes has a backslash in front of it, the hook treats it as plain text, so `lem task move SLUG building --line "the cost line reads \$(5) now"` runs on the first try and the line reads `the cost line reads $(5) now`.
   - no test: loud: on the base, a builder's `lem task move SLUG building --line "\$(git push) is the next step"` in the main checkout is refused as a git change, and after the change it runs

3. Real shell code inside double quotes keeps the reading it has on main: a line with a live backtick or a live `$(` anywhere gives the same code and the same refusal as on main, and only the value of a word changes, where a backslash before a backtick or a dollar sign inside double quotes is taken out as Bash takes it out, so the hook finds the `git push` in ``echo "names \`x\` and $(git push)"`` and refuses a builder that runs it in the main checkout, as it refuses `echo "$(git push)"` today, and ``echo "names \`x\` and `git push`"`` gets the reading of main too, which finds no command in it: a known limitation of main that this change keeps.
   - no test: the change keeps the code and the refusal; the suite holds them: a line with a live mark goes to the reader of the base, and both examples give the same git commands and the same refusal on the base and at the tip (`reach_bash.commands`, `reach_bash.refusal`), with only the echo's word read with no backslash before its backticks, so no row can fail before the change (rule 5 of the tester's rules); the rows `cd-main-then-quoted-substitution`, `live-mark-beside-escaped` and `live-mark-beside-escaped-unsplit` of `test_criterion_13` in `tests/unit/hooks/test_reach.py` hold the base's reading

4. A run of backslashes before a backtick or a dollar sign works as it does in Bash (an even number leaves the mark live, an odd number makes it plain text), so the hook finds `git push` in ``echo "\\`git push`"`` and finds no command in ``echo "\\\`git push\`"``.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_reach.py` in `tests/unit/hooks/test_reach.py`

5. Single quotes and an unclosed quote work as they do before this change: ``echo 'names \`x\`'`` holds no code, and `` lem task move SLUG building --line "names \`x\` `` (no closing quote) is still refused with the message that Lem cannot read the command.
   - no test: loud: the change reads only marks outside single quotes (`live`) and the double-quoted part of `value_of`, so a single-quoted word keeps its reading, and an unclosed quote stays a ValueError that the hook refuses with "Lem cannot read the line"; both give the base's result, so no row can fail before the change (rule 5 of the tester's rules)

6. The backlog no longer holds `docs/backlog/lem-s-command-hook-refuses-an-escaped-backtick-inside-double-quotes.md`, which this change fixes.
   - no test: loud: `git ls-files docs/backlog` does not list the file

## Known limitation

The two examples of criterion 3 differ in one mark, and the hook reads them differently, on main and at the tip alike (`shell_parts.read` and `reach_bash.commands` on inert text, `probe_criterion_3.py` in the task directory):

- ``echo "names \`x\` and $(git push)"``: the code of the quoted word is `git push`. The hook finds `git push` and refuses a builder that runs the line in the main checkout.
- ``echo "names \`x\` and `git push`"``: main's reader takes each text between two backticks, the escaped ones too, so its code is `x\`, a new line and `git push`, which reads as the one command `xgit push`. The hook finds no git command and refuses nothing.

The difference: in a word with a live `$(`, main's reader takes the code from the `$(` to the last `)` and skips the escaped backticks; in a word with live backticks only, it takes the escaped pair as code too, and the backslash at the end of its span `x\` joins the next span, `git push`, to it. Bash runs `git push` in both.

The change keeps main's code and refusal for every line with a live mark, and changes only the value of a word: a backslash before a backtick or a dollar sign inside double quotes is taken out, as Bash takes it out. A second shell and the end word of a here-document read that value, so there the tip reads as Bash does and main does not: ``bash -c "echo \`git commit -m x\`; echo $(date)"`` gives `git commit -m x` at the tip and no git command on main, and the body of `<<"E\$F"` ends at the line `E$F` at the tip, while on main no line ends it. Rounds 1 to 7 of the review each found a line where a new, exact reader of the marks read less than main. So the change reads escaped marks as plain text only in a line with no live mark. An exact read of a line that mixes live and escaped marks is a task of its own.

## How it works

The line is read as a whole first:

```mermaid
flowchart TD
  A["A backtick or a dollar sign before an open bracket, outside single quotes"] --> B{"How many backslashes stand right before it?"}
  B -->|"none, or an even number"| C["The mark is live"]
  B -->|"an odd number"| D["The mark is plain text"]
  C --> E["A line with one live mark anywhere gives its code as before this change: each double-quoted word with a backtick or a $( gives its code, from its first $( to its last ), or each text between two backticks, escaped marks too; a line that reading cannot split is refused"]
  D --> H{"Is every mark of the line plain text?"}
  H -->|"yes"| I["The line holds no code"]
  H -->|"no"| E
  I --> F["On every line, each word's value has the mark without the one backslash, as Bash gives it to the command"]
  E --> F
  F --> G["A second shell (bash -c, eval) reads that value, so a backtick that was plain here is live there"]
```

## Rules and their places

**A line whose every backtick and `$(` has an odd run of backslashes right before it holds no shell code, as Bash reads it; a line with one live mark gives the code and the refusal it gives before this change.**

**A double-quoted word gives its command what Bash gives: a `\$` or a `` \` `` inside double quotes becomes `$` or `` ` ``, with no backslash.** (Added in the talk, question 2.)

The search: `QUOTED_CODE`, `code_of`, `OPENED`, `"$("`, `` "`" ``, `value_of`, `unquoted` and `shlex` in `src/lem/hooks/`, and the readers one layer up. Places:

- `src/lem/hooks/shell_parts.py`, `read` with `live` (and `opens`, `LIVE`): the one place that tells whether a line holds a live mark; `QUOTED_CODE` and `code_of` keep their reading. Task 1.
- `src/lem/hooks/shell_parts.py`, `value_of`: the one place that unquotes a word, for `unquoted` (every word of a part) and `end_line` (the end word of a here-document). Task 1, for the second rule.
- `src/lem/hooks/reach_bash.py`, `commands`: reads the code lines `read` gives; no change.
- `src/lem/hooks/reach_bash.py`, `refusal` and `UNREAD`: a `ValueError` of `read` is the refusal of a line Lem cannot read; no change.
- `src/lem/hooks/reach_bash.py`, `inner` and `shell_code`: read the value of the word after `bash -c` and the words after `eval` as a line of their own, so they take the second rule from `value_of`; no change.
- `src/lem/hooks/test_runs.py`, `test_start` through `shell_parts.parts`: takes no parts from a line whose quoted word holds code; it takes the parts of a line with no live mark after the change, as it does for any plain line; no change.
- `src/lem/hooks/reach_owner.py`, `in_his_name` and `matched`: read words such as `--by owner`, `--typed` and `--reply`, and no text of a quoted value; no change.

No other reader of double-quoted shell code is in `src/lem/hooks/` (the other backtick handling in `src/lem` reads Markdown, not shell; `shlex` in `test_runs.py` splits the settings' test entries, and the `shlex` of `src/lem` outside the hooks quotes Lem's own commands, no agent's line).

## Tasks

1. `shell_parts.read` first asks `live` whether a token of the line starts shell code: a `$(` or a backtick outside quotes, or one in a double-quoted word with no odd run of backslashes right before it. A line with no live mark holds no code: its escaped marks are plain text, for criteria 1, 2 and 4. A line with one live mark anywhere, a token that an inner double quote cut too, gives its code as before this change, refusal included: each double-quoted word with a `$(` or a backtick gives the code from its first `$(` to its last `)`, or each text between two backticks, escaped marks too (the owner's note at the repair of review 7). `value_of` gives a double-quoted `\$` and `` \` `` as `$` and `` ` ``, as Bash gives them to the command, so that `bash -c` and `eval` (`reach_bash.inner`) read the live mark the next shell reads.

   Tests with no new test function (the suite is at `BUDGET`, 1,181 of 1,181 at 48c732737, by `tests/budget.py`): rows of `test_criterion_13_a_git_change_runs_only_in_the_tasks_worktree_on_its_own_refs` in `tests/unit/hooks/test_reach.py`, each a `pytest.param` with its own id and its expected answer, so that a run on the base fails or passes each row alone (rule 4 of the tester's rules, an existing case first); each row below is a builder's line in the main checkout:
   - ``bash -c "echo \`git commit -m x\`"`` and ``eval "echo \`git commit -m x\`"``, the rows `second-shell-of-bash-c` and `second-shell-of-eval` (the second rule of "Rules and their places", the code a second shell reads): refused as a git change with the task's worktree in the reason. The base refuses them as a line it cannot read, with no worktree in the reason; a change of the outer read alone lets them run.
   - ``echo "\\\`git commit -m x\`"``, the row `odd-run-of-backslashes` (criterion 4, an odd run): the hook lets it run. The base refuses it as a line it cannot read.
   - ``echo "$(echo "a"; \`x; git commit -m x)"`` and ``echo "$(echo "a"; echo '\$(x)'; git commit -m x)"``, the rows `live-mark-beside-escaped` and `live-mark-beside-escaped-unsplit` (review 7, must-fix 1): a live mark beside an escaped one, read and refused as the base reads and refuses them.

   The examples of criteria 3 and 4 that the base already reads right (``echo "names \`x\` and $(git push)"``, ``echo "\\`git push`"``) and criterion 5 get no row: no row can fail on the base (rule 5 of the tester's rules).

   Files: `src/lem/hooks/shell_parts.py`, `tests/unit/hooks/test_reach.py` (the tester's), and the removal of the backlog item (criterion 6). The builder runs, through `shell_parts.read` and the hook's dispatcher with a builder's event in the main checkout, each with escaped marks and inert words, and quotes the results in its report: the decision of the report, `lem decisions log SLUG --what W --chose "names \`codex resume\`" --why W --by lead`; a criterion's text, `lem decisions criterion SLUG --changed 1 --was "names \`x\`" --now "names \`y\`" --why W --by lead`; and two state lines, `lem task move SLUG building --line "names \`codex resume\`"` (the request's "Done when": escaped backticks in each of the three) and `lem task move SLUG building --line "the cost line reads \$(5) now"` (criterion 2). It runs none of them as a `lem` call, which would write a record; it shows the value each argument has with Bash's own `printf '%s\n'` of the same quoted word, and with `value_of`.

## Decisions

- The change stays inside `shell_parts`, and `value_of` is a part of it: it unquotes a double-quoted `\$` and `` \` `` as Bash does, and `shlex.split` keeps the rest of its work (`\\` and `\"`, which it already unquotes). Its value is what `reach_bash.inner` reads after `bash -c` and `eval`; with the backslash kept, a backtick that the outer read finds plain is plain in the inner read too, while the next shell runs it (the talk, question 2). A `\` before a new line inside double quotes keeps its reading of today.
- A line with one live mark keeps the code and the refusal of today in full, and only the value of a word changes, by the decision above; the exact read of each mark is dropped (the owner's note at the repair of review 7, a scope reset after rounds 1 to 7 each found a line where the exact read gave less than the base). So the examples of criteria 3 and 4 that mix a live mark and an escaped one in one line read as the base reads them: ``echo "names \`x\` and `git push`"`` gives `xgit push`, and ``echo "\\\`a\` and \\`git commit -m x`"`` gives `agit commit -m x`; neither finds the git change, as on the base. ``echo "names \`x\` and $(git push)"`` and ``echo "\\`git push`"`` find `git push`. The code after an inner double quote inside a quoted `$(...)` that no later `$(` holds stays unread, as on the base (`"$(cd "/main" && git push)"`, review 4, r4.1).

## What it will not verify

- A live hook in a running Claude Code session: the builder runs the hook's dispatcher with the event a session sends, which is what the hook runs.

## Plan talk

Who argued the plan:

- the reviewer: Codex, GPT 6.3 Astra at high, as its pane's status line showed (the seat `codex/gpt-6.3-astra:high`, from `.lem/settings.local.toml`); another family than the defender's.
- the defender: Claude Code, Opus 5.5 at high, as its pane's status line showed.

The list, as the reviewer gave it (no question 1: both paragraphs of the say-back agreed with the criteria and the code):

2. `value_of` keeps the backslash of a double-quoted `` \` ``, so `reach_bash.inner` misses the live backtick that `bash -c` and `eval` run once `code_of` stops reading the outer one (`src/lem/hooks/reach_bash.py`, `inner`). **Settled**, repaired in a668b8e39 by a changed decision: `value_of` unquotes a double-quoted `\$` and `` \` `` as Bash does; the reviewer's later point (the place line says `reach_owner` reads no quoted text, while `reach.faulted` gives `matched` the raw event) was refuted: `faulted` calls no `shell_parts` function, so the change cannot reach it. Settled by the two, not checked by the review.
3. A word with live code reads only its first `$(` to its last `)` and drops its backtick spans (`"`git push` and $(true)"` reads only `true`), and an escaped `\$(` after a live `$(` is over-read (`shell_parts.py`, `code_of`, `closed`). **A design choice.** The repair in a668b8e39 (every live backtick span is a line of code) held: the reviewer showed that it reads backticks inside the `$(...)` text, such as `` `printf two` `` in single quotes, and probe5 showed it reads a backticked `git push` in a here-document commit message, `git commit -m "$(cat <<'EOF' ...)"`, which the base skips, so a builder's own commit is refused. Position of the repair: read every live span, which finds the missed code (cite: probe4 on the base). Position of the reviewer: the repair gives false refusals of quoted text inside `$(...)`, and the kept `\$(` over-read goes against criterion 2 when the word has live code (cite: `code_of`, `tokens`, and the here-document case of `test_criterion_13`). It went to `stages/plan.md`, step 5, with a third option: read each live backtick span only outside the `$(...)` text. The gate judged it checkable by a probe of `reach_bash.commands` on five lines, and the probe (`probe_options_q3.py` in the task directory, `code_of` replaced in memory) showed that option the best on every line: it finds `` `git push` `` before a `$(`, which the base misses, reads no backtick in a commit message's here-document or in single quotes inside `$(...)`, which the repair's first form read, and finds `git push` in `"$(echo `git push`)"`; the `\$(` over-read is the same in all three. Task 1 held that option (decision 10, by the gate) until the owner's note at the repair of review 7, by which a line with a live mark reads as on the base.
4. A new table function puts the suite over `BUDGET`, 1,181 of 1,181 (`tests/budget.py`). **Settled**, repaired in a668b8e39: the tests are rows of `test_criterion_13`, with no new function. Settled by the two, not checked by the review.
5. Rows of criteria 4 and 5 cannot fail on the base, and a table of code cannot show the open-quote refusal (`agents/lem-tester.md`, rules 2 and 5). **Settled**, repaired in a668b8e39: task 1 names each row with its failure on the base, and criterion 5 has a loud no-test line. Settled by the two, not checked by the review.
6. The calls of criterion 1 and task 1 lack required options of `lem decisions log` and `lem decisions criterion`. **A design choice.** The repair in a668b8e39 (complete calls, run through the hook only) closed the options; the reviewer then held that `task.md`'s "Done when" asks for escaped backticks in the state line too, while task 1's state line has only `\$`. Position of the defender: the approved criteria are the contract, and criterion 2 names the state line with `\$(5)` (cite: the lem skill, the criteria are "the contract in plain language"). Position of the reviewer: `skills/lem/stages/plan-criteria.md` takes one example per rule from `task.md`, and `REVIEW.md` checks the acceptance case against the request, so the builder's probe should hold a state line with escaped backticks too. It went to `stages/plan.md`, step 5: the gate judged it checkable by `task.md`'s "Done when" and `REVIEW.md`'s "Check the acceptance case against the original request", and the reversed option is in task 1: a second state line with escaped backticks (decision 9, by the gate).

Mechanisms the repairs added:

- `value_of` unquotes `\$` and `` \` `` inside double quotes (question 2): it changed decision 1, which rested only on the planner's choice; the reviewer's word: at the cause.
- `code_of` reads each live backtick span outside the `$(...)` text (question 3): it changed task 1's reading of a word with both marks, from existing code; the reviewer's word on the repair's first form (every live span): at the cause; it then held a second time, and the ladder's gate took the form outside the `$(...)` text; the owner's note at the repair of review 7 removed it.

Raised after the first turn, not argued: none. Additions refused as unpriced: none.

What changed in the plan, by question and by task (a668b8e39):

- question 2: task 1 and "Decisions", decision 1 (`value_of`); "Rules and their places", a second rule and the places `value_of`, `reach_bash.inner` and `shell_code`, and `reach_owner`; "How it works", the value and the second shell.
- question 3: task 1 (`code_of` reads each live mark, a backtick span only outside the `$(...)` text, by the gate's pick); "Decisions", the kept over-read of `\$(`; "How it works", every live mark.
- question 4: criteria 3 and 4's test lines and task 1: rows of `test_criterion_13` in `tests/unit/hooks/test_reach.py`.
- question 5: task 1's rows, each with its failure on the base; criterion 5's no-test line.
- question 6: task 1's builder check with complete calls, through the hook only.
