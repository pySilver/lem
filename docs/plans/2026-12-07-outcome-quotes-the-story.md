# The first line quotes the outcome, never a remark after its story

careful: no, because the change is the text of a task's first line and of the board's quote: no topic of `flow.topics` names it, the quote decides no merge, no green and no record, and the code is a reader of `task.md` that writes nothing.

## Acceptance criteria

Size: full, because a plan never takes the fast track, and the read of a story's end and of its label are two rules of one reader.

1. When a task's outcome holds a Today and After story and a sentence of prose after it, the task's first line quotes the last step of the After run, not that sentence.
   1. The `## Outcome` of task criteria-note-survives-go-alone holds a Today story, then an After story of six steps.
   2. Step 6 of After says "The task goes on alone with the changed criteria."
   3. After a blank line, one sentence follows: "His "busy" instead of "go alone" at step 3 ends the same way."
   4. The task's first line quotes "The task goes on alone with the changed criteria".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_first_line.py` in `tests/unit/task/test_first_line.py`
2. A sentence of prose before the story stays the quote: an outcome that opens with "The export keeps the gift note of each order." and then holds a Today and After story quotes "The export keeps the gift note of each order", as today.
   - no test: the change keeps behavior; the suite holds it
3. An outcome whose numbered steps have no After run quotes the first sentence of prose after them, as today: the steps "1. The owner opens the picker." and "2. He sees the tasks." followed by "The picker keeps twenty tasks." quote "The picker keeps twenty tasks".
   - no test: the change keeps behavior; the suite holds it
4. A bold "After" label with words after it opens the After run: in task approval-stands-through-a-clean-rebase, whose label is "**After**, the same run:" and whose last step is "The task merges on his first word, with no second read and no second act.", the first line quotes that step, not the sentence "A rebase that changes the tree his approval saw still ends the approval, as today." that follows the story.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_first_line.py` in `tests/unit/task/test_first_line.py`

## How it works

```mermaid
flowchart TD
  A["The outcome of task.md"] --> B{"A sentence of prose before the first step?"}
  B -->|"yes"| C["The first line quotes that sentence"]
  B -->|"no"| D{"An After run with a last step?"}
  D -->|"yes"| E["The first line quotes the last step of After"]
  D -->|"no"| F{"A sentence of prose after the steps?"}
  F -->|"yes"| G["The first line quotes that sentence"]
  F -->|"no"| H["The first line quotes the title or the ask, as today"]
```

## Tasks

1. The reader of the outcome (`src/lem/model/task/outcome.py`, `src/lem/model/task/story.py`) quotes the last step of the After run before any prose that comes after the first step of a story, and the label of the After run may be a bold "After" with words after it that end in a colon. Unit cases in `tests/unit/task/test_first_line.py` for each criterion, and each case there today still passes. Serves criteria 1 to 4.

## Decisions

- The quote's order is: prose before the first step of a story, then the last step of the After run, then prose after the steps. It rests on the measurement below: of the 116 task files of this machine, 4 quote prose after a story that differs from the last After step, and in all 4 that prose is a side remark (criteria-note-survives-go-alone, approval-stands-through-a-clean-rebase, built-file-conflict-runs-its-build, rebase-with-new-lock-runs-setup). The other 15 quotes that the review counted as "after the story" are the last After step already.
- Prose after steps with no After run stays the quote (criterion 3): such steps are a plain story or a choice, and the prose after it may be the outcome. No file of the 116 shows the opposite.
- A label of the After run is the word "After", bold or not, with an optional colon, as today, and also a bold "After" whose line goes on with words that end in a colon ("**After**, the same run:"). A plain "After the refund, ..." line stays prose.

## Verification

- The builder runs `measure/quotes.py` of the task directory before and after the change over `.lem/state/tasks` of the main checkout, and the report lists each quote that changed, before and after. The expected change is the 4 tasks above and no other.

## What it will not verify

- The board's pages are not drawn: they show the same quote that `lem task read` writes into the shape's first line, which the unit cases hold.
