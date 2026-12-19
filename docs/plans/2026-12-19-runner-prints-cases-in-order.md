# Lem's own runner prints the cases of a level in the order of the collection

careful: yes, because "A pull request says green when it should not": the reporter's lines are the text whose digest a review counts for, so a task that drops or moves a skip or failure line could let a review count for output it never read.

## Acceptance criteria

Size: full, because a request someone else wrote goes to a lead; the change is one rule of Lem's own test reporter in `tests/conftest.py`.

1. Two runs of Lem's own tests with the same results print the same text, line for line: each test's result line and each detail after the results come in the order the tests were found, whatever order they finish in, so the pull request does not wait on one more short review for the order alone.
   1. Lem's unit tests find `test_a`, `test_b` and `test_c` in one file and run them on more than one worker.
   2. In the first run `test_c` finishes first; in the second run `test_a` finishes first.
   3. Both runs print `ok   unit.test_order.test_a`, then `test_b`, then `test_c`.
   4. Lem finds the two outputs the same, so no short review starts and the pull request does not go back to not green.
   - no test: a fix of a loud bug that reaches no topic: lines in another order changed the digest, so the pull request went not green for one more short review, never green (the ruling "A test only for a break worth catching"); the builder's two runs of 186 cases on four workers gave one digest, in its report
2. A skipped, failed or unfinished test still prints its own line: a skip with its reason and a failure at its place in the order, and a test that was found with no result as a `no result:` line after the results.
   1. A second run has the same three tests, and `test_b` is skipped with the reason "no network".
   2. Its output says `SKIP unit.test_order.test_b: no network` between the lines of `test_a` and `test_c`, so Lem finds the output changed and starts a short review, and the pull request is not green until that review ends.
   3. When a worker dies on `test_c`, the output says `FAIL unit.test_order.test_c: ...`, and a test found with no result gets its `no result:` line; either one fails the run, and the pull request is not green until the test is repaired.
   - no test: loud: a lost `FAIL` line leaves the exit status red, and a lost `SKIP` or `no result:` line still changes the counts of the last line (`add_up` fails a run whose counts miss the collected), so the digest changes and a review starts; the builder's runs with a skip and with a dead worker printed each line at its place, in its report
3. Lem still compares the test output of every project line by line, Lem's own repository too, in the order its test runner printed it: two runs whose lines differ only in order count as changed, and the pull request is not green until one more short review ends, as today.
   - no test: the change keeps behavior; it changes no line of `src/`, and `checks_red_mask.digest` hashes the lines in the order given

## How it works

```mermaid
flowchart TD
  A["A case ends on a worker"] --> B["Its result line waits in the reporter"]
  B --> C{"Has every case before it in the collection ended?"}
  C -->|"yes"| D["Print its line and every waiting line after it that is next in order"]
  C -->|"no"| E["The line waits"]
  E --> F["The run ends"]
  F --> G["Print each waiting line in the order of the collection"]
  G --> H["Print the details and the problems, then the last line"]
```

## Rules and their places

- **Each line the reporter prints for a case (its result line, its problems, its details) and
  each `no result:` line comes in the order of the collection, whatever order the cases end in.**
  The search: `print(`, `say_result`, `crashed`, `diagnostics`, `problems`, `no result`,
  `failed_cases` in `tests/`, and one layer out to the readers of the output and of the counts
  file (`tests/levels.py`, `tests/__main__.py`, `src/lem/model/landing/checks_red_mask.py`).
  Its places, all task 1's:
  - `tests/conftest.py`, `Lines.say_result` and `Lines.crashed`: the two places that make a
    case's result line;
  - `tests/conftest.py`, `Lines.pytest_runtest_logfinish`: the problems of a case
    (`incomplete or repeated reports`, `unexpected or repeated result`);
  - `tests/conftest.py`, `Lines.pytest_sessionfinish`: the lines still waiting, the `no result:`
    lines, then the problems and the details;
  - `tests/conftest.py`, `Lines.failed_cases`: already in the order of the collection; it does
    not change, and its readers, `tests/levels.py` `ended_of` and `level_parts`, read the same
    list;
  - `tests/conftest.py`, `Setup.pytest_configure`: registers `Lines` on the controller only, for
    `tests/__main__.py` `run_pytest`; it does not change;
  - readers that do not change: `tests/__main__.py` `run_level` prints `levels.time_line`, whose
    time `checks_red_mask` already masks (`LEVEL`); `checks_red_mask.digest` keeps the order of
    the lines (criterion 3).

## Tasks

1. **The reporter prints in the order of the collection** (criteria 1, 2 and 3), tests after:
   its criteria take no new test (decisions 10 and 8, below), so the tester's one run writes their
   `- no test` lines after the build. In `tests/conftest.py`, class `Lines`: `say_result` and
   `crashed` add each case's lines (its result line and its details) to the list of that case's
   lines, in place of printing them. A later line of a case goes at the end of its list and never
   replaces an earlier one: a worker that dies after the case's `logfinish` and before
   `runtest_protocol_complete` gives the case an `ok` and a `FAIL` (xdist, `LoadScheduling.remove_node`
   and `DSession.handle_crashitem`), and both print, with the counts and the exit status of today
   (the counts then miss the collected, and `add_up` fails the run). After each result, the
   reporter prints the longest run of cases that are next in the order of the collection
   (`self.names`, which keeps that order) and have their lines; a line of a case whose place
   already printed prints at once. `pytest_sessionfinish` prints each line still waiting, in that
   order, then the `no result:` lines in the order of the collection, then the problems, the
   details and the last line. The details (`self.diagnostics` of a case, the `== NAME` blocks)
   and the problems of a case follow the same order; the problems and details of the collection
   come first, as today; a problem of a node id that the collection does not hold comes after the
   problems of the cases, sorted by its node id. Counts, the counts file, the exit status and
   `failed_cases` do not change. Files: `tests/conftest.py`.

   The text that must match is the masked output, `checks_red_mask.digest` of two runs, since that
   is what a review counts for. No test function is added and none is removed (the suite is at
   its budget, 1,181 functions of 1,181, `budget.count` on 2026-12-19). Criteria 1 and 2 say `- no
   test:` with the ruling's reason: the bug cost one more short review and never a green, so it
   was not silent and broke no topic (decision 10). Criterion 3 says `- no test: the change keeps
   behavior; the suite holds it`, since `checks_red_mask.py` and `src/` do not change, or `- no
   test: caught by NAME ...` when the tester's break finds a test on the base (decision 8). The
   builder's own check after the build, in its report: one level with more than one case run
   twice through the entry with its workers, the two masked digests equal; and the same level
   with one case made to skip in a throwaway edit, whose `SKIP` line sits at its place and whose
   digest differs.

No documentation task: `AGENTS.md`, `tests/__main__.py`'s docstring and `.lem/settings.toml` say
nothing of the order of the lines; the builder corrects the docstring of `Lines` or of a hook it
changes when it names the order.

## Decisions

- The order is the collection's (the ask's own example): it is the order a run without workers
  prints already, so a level with one worker prints as today, and it needs no sort key of its own.
- Lines print as soon as every case before them ended, not all at the end: a long level still shows
  its progress, and a level that hangs shows how far the order got. The fix is the same text either
  way, so this costs nothing in the digest. A late line of a case already printed (a worker that
  dies after the case's `logfinish`) prints at once, out of its place, in a run that `add_up` fails
  anyway; `failed_cases` keeps the failure at its place. Decision 9, by the gate: cheap to
  reverse.
- No new test function (decision 10, by the gate, from the ruling "A test only for a break worth
  catching"), and criterion 3 keeps no row of its own (decision 8, by the gate, from rules 1 and 2
  of `agents/lem-tester.md`).
- The product's mask (`src/lem/model/landing/checks_red_mask.py`) does not change: the ask says so,
  and a mask of line order would let two outputs of a project whose lines changed order count as
  one.

## What it will not verify

- A run that is killed with no time for pytest to end (SIGKILL) loses the lines that wait for a
  case before them. Such a run has no last line and is red; its lost lines cost a look, never a
  green.
- The timing of a real level's progress: the order lags behind the fastest worker by design.

## Plan talk

Who argued the plan: the reviewer, codex, GPT 6.3 Astra at high (seat `codex/gpt-6.3-astra:high`,
from `.lem/settings.local.toml`, as its pane's status line showed it; another family than the
defender's); the defender, claude, Opus 5.5 at high (its pane's status line). Six turns, within the
bound of 22.

The say-back agreed with the criteria and the code: no question 1.

2. **A crash after a case's `logfinish` gives it a second line** (task 1; xdist
   `LoadScheduling.remove_node`, `DSession.handle_crashitem`). Repaired in af2fe9338: a case keeps
   a list of its lines, a later line never replaces one, and a line of a case whose place already
   printed prints at once. The reviewer held it as a layer over the decision "Lines print as soon
   as every case before them ended", which rests on the planner's choice only: with input
   b ok, a ok, c ok, b crash the output is a, b, c, FAIL b, so the `FAIL` is not at b's place.
   Design choice, to `stages/plan.md` step 5: keep (print each ready run at once; a late line
   prints out of its place in a run that `add_up` fails anyway) against reverse (print every case
   line at the session's end in the order of the collection; no progress lines in a long level).
3. **The `no result:` lines were sorted by node id, not in the order of the collection**
   (`Lines.pytest_sessionfinish`). Repaired in af2fe9338: they print in the order of
   `self.names`. Settled, at the cause; settled by the two, not checked by the review.
4. **Tests after, and which case proves what** (task 1). Repaired in af2fe9338: tests first, since
   the test needs only today's hooks; the cases named; the masked digest is the compared text; the
   builder runs a level twice and compares; the budget (1,181 of 1,181) costs one removal under
   `## The bar`. The reviewer held that a fix gets a test only when its bug was silent and broke a
   topic (`docs/rulings/rulings.md:182`, `AGENTS.md:273`), and the bug costs one more short read,
   not a green. The defender's position: the change, not the bug, reaches topic 1
   (`agents/lem-tester.md` rule 2, "in doubt it reaches"), and a skip row fed out of order fails on
   the base. Held a second time: design choice, to `stages/plan.md` step 5.
5. **Criterion 3 has no proof** (task 1). Repaired in af2fe9338: one row of `PAIRS` in
   `tests/unit/landing/green/test_printed.py`. The reviewer held that the row brings its own bytes
   and passes on the base, so by rule 1 of a test it proves nothing; the defender had no
   refutation. Design choice, to `stages/plan.md` step 5.
6. **The plan had no `## Rules and their places`.** Repaired in af2fe9338. The reviewer held that
   it missed `Lines.collected` and `Lines.pytest_runtest_logreport`; refuted
   (`tests/conftest.py:342-356` and `367-378` print no case line). Settled, at the cause;
   settled by the two, not checked by the review.

Mechanisms a repair added: question 2's "a line behind the printed place prints at once", over
the uncited decision "Lines print as soon as every case before them ended" (a layer, held).
Raised after the first turn, not argued: none. Refused additions: none.

What changed, by task: task 1 is tests first; it holds the list of a case's lines, the order of
the `no result:` lines, the problems of an unknown node id, the cases of its test, the budget and
the builder's own check of two runs; the plan gained `## Rules and their places`.

The ladder after the talk (`stages/plan.md`, step 5), each settled at the gate: question 2,
decision 9, keep (cheap to reverse); question 4, decision 10, no new test (the ruling "A test only
for a break worth catching"); question 5, decision 8, no row for criterion 3 (rules 1 and 2 of
`agents/lem-tester.md`). Task 1 took the picks: tests after, no test function added or removed,
and the builder's own check of two runs and of one skip.
