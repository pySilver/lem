# The task panel's "lands it again" line names no moved base

careful: no, because the change is one string of the board's task panel
(`src/lem/board/views/panel/heads.py`, `PROPOSED`); the merge wait, who acts, the checks, the
review, green and the merge do not change, and no record is written, so no topic of
`flow.topics` is reached.

## Acceptance criteria

Size: full, because the task came to the standard track as a request of three lines, which the maintainers' correction narrowed to one line.

1. A proposed task whose merge waits for Lem to land it again says "Proposed: Lem lands it again" on its panel, and names no moved base that may not be there.
   1. Task `gift-note` is open and green, and the base `main` did not move.
   2. A test of it now skips, so one read of the new test output is due.
   3. The panel's head says "Proposed: Lem lands it again".
   4. The same line shows when the merge agent asks for another run of the checks, when GitHub refused the merge for a conflict, and when the owner said merge and the base moved since.
   - no test: the panel's words reach no topic of `flow.topics` and no compatibility rule; the look on the panel shows it.

## Tasks

1. **One line.** In `src/lem/board/views/panel/heads.py`, the `relands` entry of `PROPOSED`
   becomes "Proposed: Lem lands it again". `moving` keeps its two `relands` lines of its own
   (the owner's careful word, the gap), and no logic changes: no cause is named per case
   (decision 4). Change any test or fixture that holds the old words, if one does. Then look at
   the panel of a proposed task that owes the short read, on a scratch board, before and after
   the change, and save the two pictures in the task directory's `media/`. Serves criterion 1.
   Files: `src/lem/board/views/panel/heads.py`. Tests after: no criterion gets a test (rule 2),
   so no tester starts.

## Decisions

- The words are the maintainers' ("Proposed: Lem lands it again"), and the same words the board's
  standing line already says for this wait (`src/lem/board/views/standing.py`, "Lem lands it
  again"), so the panel and the board agree.

## What it will not verify

- The panel for each of the four causes one by one: the line is one constant for all of them,
  and the code reads no cause, so one look shows the line.
