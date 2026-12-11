# The new suite, area 13: the tests of the command line and the texts

careful: yes, because the change writes the tests that guard how `lem` exits and what it prints, and a new test that cannot fail lowers the bar of every later landing, which reaches the owner's topic "A pull request says green when it should not: a check failed, a review found a must-fix, an acceptance criterion changed, or the bar went lower."

## Acceptance criteria

Size: full, because it writes the tests of thirteen areas and the browser set of the merged list (`.claude/reviews/2026-12-08/minimal-suite/merged-list.md` of the main checkout), in fourteen parts.

1. Each kept row of area 13 (C202 to C205, and X038) has one test that fails when its rule breaks, or a kept test that holds it, named in the part's report: `lem version` prints JSON with no envelope, and that test goes red when it prints `{"ok": true, ...}`.
   - test: `.venv/bin/python -I -B tests --level unit "tests/unit/cli/test_commands.py::test_cli[C203-returned-refusal]" "tests/unit/cli/test_commands.py::test_cli[C203-returned-fault]" "tests/unit/cli/test_commands.py::test_cli[C203-returned-not-ok]"` in `tests/unit/cli/test_commands.py`

## How it works

Each row of the list is one rule. A row becomes a case of the table test `cli`, or a test of its
own, at the level the list names. A row that a test on the branch holds already is checked, not
written again.

```mermaid
flowchart TD
  A["A row of the list"] --> B{"Does a test on the branch hold it?"}
  B -->|"yes"| C["The tester breaks the rule for a moment"]
  B -->|"no"| D{"Its One test key"}
  D -->|"cli"| E["One case of the table test cli"]
  D -->|"a dash, or a single"| F["A test of its own"]
  E --> C
  F --> C
  C --> G{"Does the test go red?"}
  G -->|"no"| H["The test cannot fail: it is rewritten"]
  G -->|"yes"| I["The code is put back"]
```

Today a command whose leaf returns an envelope that says "not ok" exits 0. The repair of task 2
gives that envelope the exit of what it holds:

1. A leaf returns `{"ok": false, "refusal": {"code": "moved", ...}}`.
2. Today: `lem` prints it and exits 0, and a caller that reads the exit reads "done".
3. After: `lem` prints it and exits 1, as for a refusal the leaf raises.
4. An envelope that says "not ok" and holds no refusal and no fault is a fault: exit 3, with its
   traceback in `lem.log`.

## How it holds the load

The approval's load: about 159 new test functions for the whole feature, and the six fast levels
of a landing may take 1 to 2 minutes more than on main today (the list's unmeasured estimates).
This part writes about 5 of the 159 by the list's part 6 method: one table test `cli` (C203,
C204), one test of each leaf's help (C202), and one test of the `lem` lines in the texts (X038).
C205 is held by the kept `tests/unit/texts/test_word_counts.py`. All are unit tests in one
process: the leaves' help is Click's parse of each leaf, with no command run and no git (an
unmeasured estimate of a second or two for the whole help test over the tree's leaves). The tester
gives the time of the unit level of its files, as the test entry prints it; the full run of the
feature's last criterion measures the whole.

## Tasks

The rows are those of the merged list, part 2 ("13 Command line and texts", C202 to C205) and
part 3 (X038). The tester reads a row's rule in the code, and an old test at 2b0b24b0c
(`git show 2b0b24b0c:tests/unit/cli/test_tree.py`) or on main (`git show
origin/main:tests/unit/cli/test_tree.py`) where the rule or a helper to call the tree is not plain
from the code. It copies no test of either file whole: each tests a tree with commands this branch
does not have.

A start: commit 20a1d4e22 (the local tag `archive/portable-lem` keeps it; Codex wrote it outside
Lem, and no check or review ran on it) holds a test of each leaf's help, a test of a returned
refusal or fault, and the repair of `src/lem/cli/output.py`; commit 3462e1fe9 holds
`tests/unit/cli/test_agent_commands.py`, the X038 test that the ruff gate takes. The tester may
take that file with `git -C WORKTREE checkout 3462e1fe9 -- tests/unit/cli/test_agent_commands.py`.
Nothing of `tests/unit/cli/tree.json` in those commits is taken: its hunk is the command of
another task.

The rules of every task:

- A test asserts the result's keys (an exit code, a refusal's code, an envelope's field, the keys
  of a JSON document), never the words of a sentence: no test of a sentence, a layout detail or a
  version number. Click's own text of a wrong call is no assertion; that it is on standard error,
  with nothing on standard output, is.
- A rule is tested where it acts: the cases of C202, C203 and C204 go through `lem.cli.lazy.main`
  with the words of a call, so that a path that skips `output.py` goes red too.
- Each new case is shown to fail: the tester breaks the case's rule in the code with the smallest
  edit, runs that one case by its node id (`.venv/bin/python -I -B tests --level unit
  FILE::TEST[CASE]`), sees it red, and puts the code back with `git -C WORKTREE checkout -- FILE`.
  The break is a probe: no break is committed. The report lists each case with its node id, the
  file and edit that broke it, the exact last line of the red run, and the line of pytest's output
  that names the failed assertion of that case. A failure in setup, in collection or in another
  case is no red. A case that stays green under the break is rewritten, never kept. Each case of
  a table test has an id.
- A case of task 2's rule goes red on the base with no break: that red is its proof, listed the
  same way.
- A row that a test on the branch holds already gets no new case: the tester breaks the row's
  rule, runs that test, and names it for the row when it goes red.
- The guards of `docs/rulings/history.md` stay by name, and no line of that file changes.
- No fixed wait and no clock. The tester runs the unit level of the files it changes, never the
  whole suite, and nothing else runs in the worktree while a run breaks a file.

1. **The tree, its help, `lem version` and the texts.** Tests only (the tester, run 1).
   - C202, a test of its own, parametrized over each command of the live tree, a group as well as
     a leaf: `lem` itself, each noun, each group under a noun, and each leaf, `help` and
     `version` too. A group's help takes its own path (`LazyGroup.parse_args` keeps `--help` at
     the group and puts no default verb before it, as `lem jev --help` shows), so a leaf's case
     does not hold it. A second break: `lem jev --help` made to refuse in
     `src/lem/cli/group.py::LazyGroup.parse_args` turns the case `jev` red. For each command of
     the tree (`lem.cli.lazy.ROOT` and the verbs of each noun, never `tree.json`, so that a dead
     entry of `nouns.py` or of a noun's `verbs.py` shows), `lem WORDS --help` exits 0, writes nothing on standard error, and
     prints its usage on standard output. Break: an entry of a noun's verbs that names a module
     that is not there. The list of cases is the tables' names, walked at collection: an entry
     whose module loads as a group (`lem.cli.group.loaded`) gives its own table's entries, and an
     entry whose module does not load is still a case, by its words, so that the walk never
     raises. A dead entry then reaches its own case, whose call exits 1 with the refusal
     `not-whole`, and goes red on the case's exit assertion. A walk that loads each leaf
     (`tests/unit/cli/shapes.py::shape_of`, or `LEAVES` of 20a1d4e22) raises at collection for
     that entry, which is no red, so neither builds this list.
   - C203 and C204, one table test `cli`, its cases through `lem.cli.lazy.main`: a wrong call
     (an option the leaf does not have) exits 2 with Click's error on standard error and nothing
     on standard output; a leaf that raises a refusal exits 1 with an envelope whose refusal has
     its code, why and fix; a leaf that raises any other error exits 3 with one line, and the log
     of a home in `tmp_path` holds its traceback; a leaf that returns an envelope with a refusal
     exits 1 and one with a fault exits 3, each with the envelope it returned as the one envelope
     on standard output; and a leaf that returns one that says "not ok" with neither exits 3 as
     a fault of Lem, the same three things as the raised error's case: standard output holds one
     envelope, Lem's own, with a `fault` and no `refusal` (never the returned one, and never two),
     the fault's `log` names the `lem.log` of the home in `tmp_path`, and that file holds a
     traceback. So a repair that prints `{"ok":false}` and returns 3 with no log goes red
     (C203's "never exits 0",
     tests first for task 2: these three cases, with the ids `C203-returned-refusal`,
     `C203-returned-fault` and `C203-returned-not-ok` that criterion 1's test line names, are
     red on the base); `lem version` exits 0, writes nothing on standard error, and prints one
     JSON object whose keys are `root`, `version` and `commit`, with no `ok`, `result` or
     `refusal` (C204; break: `src/lem/cli/version.py::shown` prints the same fields in an
     `Envelope`; a second break: `shown` ends with `Exit(1)`, since the first line of a task
     session's brief stops the agent when `lem version` fails, `src/lem/app/sessions/brief.py::FIRST`).
   - X038, `tests/unit/cli/test_agent_commands.py`: each `lem` line of `skills/**/*.md` and
     `agents/*.md` parses against the tree. Break: a verb's name changed in one `lem` line of a
     stage file. A line the test finds wrong on the branch today is a defect of that text: the
     tester names it in its report, and the lead gives it to a builder; the test is not narrowed.
     A line the test finds wrong that the tree takes is a defect of the reader, not of the text:
     `tests/unit/cli/reading.py::verdict` reads `lem jev --help` as `lem jev ask` with no
     argument and rejects it, while `LazyGroup.parse_args` keeps `--help` at the group and the
     call exits 0 (read with the branch's reader, 2026-12-11; no text of `skills/` or `agents/`
     holds such a line today). The tester tells the two apart by Click's own parse of the line's
     words, with no run of a leaf and no version guard: `lem.cli.lazy.ROOT.make_context`, then
     each group's `resolve_command` and `make_context` down to the leaf, in process. A line
     Click takes, or answers with its help, is a defect of the reader, and the tester repairs
     `reading.py` or `parsing.py` for it, never the text; a line Click refuses with a usage
     error is a defect of the text. `parsing.py::clicks_word` is no such check: it walks the
     levels by the tree's shape, which reads `lem jev --help` as `lem jev ask --help` too
     (question 4 of the plan talk, decision 3 of the task's log).
   - C205, held by `tests/unit/texts/test_word_counts.py`
     (`test_a_text_at_two_times_its_limit_passes`,
     `test_a_text_one_word_past_two_times_its_limit_names_the_file_its_count_and_its_ceiling`,
     `test_texts_at_two_times_the_total_pass`,
     `test_texts_one_word_past_two_times_the_total_name_the_sum_and_its_ceiling`): two breaks of
     `tests/words.py::TIMES`, one for each side of the ceiling. `TIMES = 1` turns the two "at two
     times passes" tests red, since their counts now fail: the side where a count at the ceiling
     passes. `TIMES = 3` turns the two "one word past" tests red, since their counts (833 against
     ceilings of 1,248) now pass and the check finds nothing: the side where a count past the
     ceiling fails. Under `TIMES = 1` the two "one word past" tests go red only on the words of
     their message, which proves nothing of that side, so the report names each test under the
     break that turns it red on its finding.
   Serves criterion 1. Files: `tests/unit/cli/test_commands.py` (new),
   `tests/unit/cli/test_agent_commands.py` (new).
2. **A returned envelope that says "not ok" never exits 0.** Code, tests first: the three cases of
   task 1 that return an envelope are red on the base and tell the builder what to make. The leaf's
   returned envelope gets the exit of what it holds in `src/lem/cli/output.py::done`: 1 for a
   refusal, 3 for a fault, and an envelope that says "not ok" with neither is a fault, chosen
   before anything is printed, so that one call prints one envelope. The hunk of 20a1d4e22 in that
   file is a start. Serves criterion 1. Files: `src/lem/cli/output.py`.

## Plan talk

Who argued the plan:

- the reviewer: Codex, model GPT 6.2 Sol, effort high, as its pane's status line showed them
  (the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`; another family than the defender);
- the defender: Claude Code, model Opus 5.5, effort high, as its pane's status line showed them.

The talk had 5 turns and 7 questions: 6 repaired and closed by the reviewer, and 1 repaired,
held, and closed as a design choice. The bound is 30 turns. Each settled question below was
settled by the two, not checked by the review.

1. Criterion 1 had no `- test:` line, while the three C203 cases of task 2's rule fail on the
   base (`checks_red.py::precondition`, `criteria/read.py::refused`, the feature's "A known
   obstacle"). Settled by a repair (1dfa4aed6): criterion 1's test line names those three cases
   by their node ids, task 1 gives them those ids, and decision 3 says why only those three.
   Settled by the two, not checked by the review.
2. The break of C202, a dead entry, raised at collection in a walk that loads each leaf
   (`shapes.py::shape_of`, `LEAVES` of 20a1d4e22), which is no red. Settled by a repair
   (042526fbf): the case list is the tables' names, and an entry whose module does not load is
   still a case, so the dead entry goes red on its own exit assertion. Settled by the two, not
   checked by the review.
3. C202 checked leaves only, and a group's help takes its own path
   (`LazyGroup.parse_args`). Settled by a repair (f41161086): a case for `lem`, each noun, each
   group and each leaf, and a second break of `lem jev --help`. Settled by the two, not checked
   by the review.
4. The X038 reader rejects `lem jev --help`, which the tree takes, and does not read
   `lem versoin` after `&&` (both read with the branch's reader). Part (b), a chained call, is
   settled by a repair (a331b1a93): a line of "What it will not verify", with the plain-call rule
   of the harness file as its cite. Part (a) is a design choice. The repair said that a line whose
   `lem WORDS` runs with no exit 2 is a defect of the reader; the reviewer held that an exit that
   is not 2 proves no syntax (`src/lem/__main__.py` refuses at its version guard with exit 1
   before `lazy.main`), and the defender did not refute it (a run also runs a real command, and a
   placeholder cannot run). The two positions and the ladder's pick are under "The design choice
   of question 4" below.
5. The "not ok with neither" case did not tell a logged fault from a bare `{"ok":false}` with
   exit 3. Settled by a repair (b518f8beb): the case asserts Lem's own fault envelope, its log in
   the home in `tmp_path`, and the traceback there. Settled by the two, not checked by the review.
6. The C204 case did not check the exit of `lem version`, which a task session's brief acts on
   (`app/sessions/brief.py::FIRST`). Settled by a repair (ee2b311fe): exit 0 and nothing on
   standard error, and a second break that ends `shown` with `Exit(1)`. Settled by the two, not
   checked by the review.
7. The break `TIMES = 1` of C205 proved the side where a count at the ceiling passes, and not the
   side where a count past it fails. Settled by a repair (6ba3b78ac): a second break,
   `TIMES = 3`, which turns the two "one word past" tests red on their finding. Settled by the
   two, not checked by the review.

Mechanisms a repair added: none. Each repair changes what a test of task 1 asserts, the list it
walks, or a line of the plan's scope. The repair of question 1 changed decision 3. No question
was raised after the first turn. One addition was priced and refused: X038 reading a second call
after `&&`, `;` or `|` (no such line of `skills/` or `agents/` today, and a stale call there exits
2 when an agent runs it).

What changed, by task: criterion 1, its test line (question 1); task 1, the case list and the
cases of C202 (questions 2, 3), the reader's defects of X038 (question 4), the cases of C203 and
C204 (questions 5, 6), the breaks of C205 (question 7); decision 3 (question 1); "What it will
not verify", the chained call (question 4).

### The design choice of question 4

The options, with the facts each rests on:

- A, the plan as the talk left it: a rejected line whose `lem WORDS` runs with no exit 2 is a
  defect of the reader. Against it: `src/lem/__main__.py` refuses with exit 1 at its version
  guard before `lazy.main`, a run runs a real command, and a placeholder cannot run.
- B, Click's parse with no run: a line Click takes, or answers with its help, is a defect of the
  reader; one Click refuses with a usage error is a defect of the text.
- C, the plan before the talk: every rejected line is a defect of the text. Against it:
  `LazyGroup.parse_args` takes `lem jev --help`, which the reader rejects.

The ladder's pick: B, at level 0. The gate's judge found no ruling and called it checkable, and
the defender ran the check: Click's parse, level by level with no run, took `lem jev --help`
(help, exit 0), `lem land merge SLUG --by owner` and `lem jev /tmp/question.json`, and refused
`--unknown-option` and `lem versoin` with exit 2 (2026-12-11). Logged `--by gate`. Task 1's X038
bullet says B.

## Decisions

1. **Main's `tests/unit/cli/test_tree.py` stays off this branch.** It assumes main's tree:
   main is 17 commits ahead of the feature's base (`git log --oneline HEAD..origin/main`,
   2026-12-11), one of them "fewer commands" (54bb73703). The new tests go into new files, so the
   feature's sync with main brings main's file in with no conflict. At that sync, the functions of
   main's file that repeat C202 to C204 count or go by the feature's decision 12; the report names
   them for the lead of the end. It rests on the feature's decision 12 and the commits above.
2. **The repair of `output.py` is in a test task.** C203 says an envelope that says "not ok" never
   exits 0, and `output.done` exits 0 for it today. The feature's decision 6 takes a row that fails
   today as "test and repair". No command reaches that path today: `lem doctor` and `lem uninstall`
   print their own not-ok envelope and exit through Click's `Exit(1)`, and `__main__`'s version
   refusal writes its own and exits 1 (`src/lem/cli/doctor/command.py`,
   `src/lem/cli/uninstall/report.py`, `src/lem/__main__.py`). So no person meets a change; the next
   leaf that returns such an envelope exits by what it holds.
3. **Proof by a break, and the test line for the rule the base breaks.** Each new test of a rule
   the branch keeps passes on the base, so the landing's proof that a test fails on the base
   cannot show it; the break of each case stands in for it, as the feature's decision 11 ("Break
   and show") took. The three cases of task 2's rule (`C203-returned-refusal`,
   `C203-returned-fault`, `C203-returned-not-ok`) fail on the base, so criterion 1 names them on
   its `- test:` line, by their node ids, as the feature's "A known obstacle" asks for a row that
   main fails today: the landing's proof run lays the file over the base and sees those three red
   (`src/lem/model/landing/checks_red.py::precondition` refuses a criterion with no line, and
   `src/lem/model/criteria/read.py::refused` one with a test line and a `- no test:` line both).
   The line names those three cases only, never the whole table, so that a case of C204 or C202
   that passes on the base does not hide in a red run of the file; the report still lists the
   break of every other case.

## What it will not verify

- That each leaf runs: C202 is its load and its help, and a leaf's own work is its area's test.
- The texts' lines outside a `lem` call: X038 parses only the `lem` lines of the skills and the
  agent files.
- A second call on one line: the reader stops at a `;`, `&`, `|`, `<` or `>` outside quotes
  (`tests/unit/cli/reading.py`, its docstring), so `lem version && lem versoin` passes X038
  (read with the branch's reader, 2026-12-11). No line of `skills/` or `agents/` starts with
  `lem` and chains a second call today, and the harness tells an agent to run each `lem` call
  alone (`skills/lem/harness/claude-code.md`, "lem"); a stale call there exits 2 with Click's
  error when an agent runs it.
