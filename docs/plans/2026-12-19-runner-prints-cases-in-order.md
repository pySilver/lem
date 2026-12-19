# Lem's own runner prints the cases of a level in the order of the collection

careful: yes, because "A pull request says green when it should not": the reporter's lines are the text whose digest a review counts for, so a task that drops or moves a skip or failure line could let a review count for output it never read.

## Acceptance criteria

Size: full, because a request someone else wrote goes to a lead; the change is one rule of Lem's own test reporter in `tests/conftest.py`.

1. Two runs of Lem's own tests with the same results print the same text, line for line: each test's result line and each detail after the results come in the order the tests were found, whatever order they finish in, so the pull request does not wait on one more short review for the order alone.
   1. Lem's unit tests find `test_a`, `test_b` and `test_c` in one file and run them on more than one worker.
   2. In the first run `test_c` finishes first; in the second run `test_a` finishes first.
   3. Both runs print `ok   unit.test_order.test_a`, then `test_b`, then `test_c`.
   4. Lem finds the two outputs the same, so no short review starts and the pull request does not go back to not green.
2. A skipped, failed or unfinished test still prints its own line: a skip with its reason and a failure at its place in the order, and a test that was found with no result as a `no result:` line after the results.
   1. A second run has the same three tests, and `test_b` is skipped with the reason "no network".
   2. Its output says `SKIP unit.test_order.test_b: no network` between the lines of `test_a` and `test_c`, so Lem finds the output changed and starts a short review, and the pull request is not green until that review ends.
   3. When a worker dies on `test_c`, the output says `FAIL unit.test_order.test_c: ...`, and a test found with no result gets its `no result:` line; either one fails the run, and the pull request is not green until the test is repaired.
3. Lem still compares the test output of every project line by line, Lem's own repository too, in the order its test runner printed it: two runs whose lines differ only in order count as changed, and the pull request is not green until one more short review ends, as today.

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

## Tasks

1. **The reporter prints in the order of the collection** (criteria 1 and 2), tests after: the
   test needs the shape of the reporter's new order to find its place. In `tests/conftest.py`,
   class `Lines`: `say_result` and `crashed` keep each case's result line (and its details) by
   its node id in place of printing it; after each result, the reporter prints the longest run
   of lines that are next in the order of the collection (`self.names`, which keeps that order);
   `pytest_sessionfinish` prints each line still waiting, in that order, before the problems,
   the details and the last line. The details (`self.diagnostics` of a case, the `== NAME` blocks)
   and the problems of a case (`incomplete or repeated reports`) follow the same order; the
   problems and details of the collection come first, as today. The `no result:` problems stay
   where they are, after the results and sorted, which is the same in every run. Counts, the
   counts file, the exit status and `failed_cases` do not change. Files: `tests/conftest.py`.

No documentation task: `AGENTS.md`, `tests/__main__.py`'s docstring and `.lem/settings.toml` say
nothing of the order of the lines; the builder corrects the docstring of `Lines` or of a hook it
changes when it names the order.

## Decisions

- The order is the collection's (the ask's own example): it is the order a run without workers
  prints already, so a level with one worker prints as today, and it needs no sort key of its own.
- Lines print as soon as every case before them ended, not all at the end: a long level still shows
  its progress, and a level that hangs shows how far the order got. The fix is the same text either
  way, so this costs nothing in the digest.
- The product's mask (`src/lem/model/landing/checks_red_mask.py`) does not change: the ask says so,
  and a mask of line order would let two outputs of a project whose lines changed order count as
  one.

## What it will not verify

- A run that is killed with no time for pytest to end (SIGKILL) loses the lines that wait for a
  case before them. Such a run has no last line and is red; its lost lines cost a look, never a
  green.
- The timing of a real level's progress: the order lags behind the fastest worker by design.
