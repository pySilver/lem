# Review rounds stop after three

careful: yes, because it reaches five of the owner's topics: "The landing lets through a change that should not land" (the answer "merge with the findings filed" lands a change with an open must-fix), "A pull request says green when it should not" (that merge must say not green), "A decision that is the owner's is taken without him" (the stop must wait for him also in a task he sent alone), "A task's record is lost or wrong" (the count of rounds and his answer are new parts of the record, which the release before must still read), and "A change bends a ruling of the owner" (the ruling "Only a circuit breaker stops a task" changes).

## Acceptance criteria

Size: full, because the stop reaches the landing's review loop, the task's record, the owner's questions, his merge and a ruling.

1. The third review round in a row that leaves a must-fix, also when a start-over of the landing came between the rounds, stops the task, and no builder, round or other step of the landing runs before the owner answers.
   1. The task decision-pages-put-the-decision-first has round 1 with 11 must-fix and round 2 with 9.
   2. Its landing starts over, and round 1 of the new landing leaves 2 must-fix.
   3. The task stops there: no builder fixes the 2, and no round 2 starts.
2. Every review round of the change counts in the run, also across any restart of the landing, a restart the owner asked for too; only a round with no must-fix ends the run, and the next round with a must-fix is the first of a new run.
   1. Rounds leave 4, then 0, then 2, then 1 must-fix.
   2. The task does not stop after the fourth round: the run is two rounds long.
3. A review attempt with no answer from the reviewer neither counts in the run nor ends it: rounds with 3 and 2 must-fix, then an attempt with no answer, then a round with 1 must-fix, stop the task at that round.
4. The stop waits for the owner's own answer, also in a task he sent alone and also when he already approved its merge: nothing answers for him, the question goes to the task's thread in his Inbox, and the board's row and `lem waiting` show that the task waits for him. A task he sent with "go alone" that reaches its third round with a must-fix waits in his Inbox, and no option is picked.
5. The question puts the decision first, short: one line that says why the task stopped, the open must-fix of the newest round, each in a few words with its place in the code, the rounds of the run with their must-fix counts ("3 rounds in a row: 11, 9, 2"), and three answers: repair once more; merge with the findings filed, each written as an item in `docs/backlog/`; drop, with its pull request left open for the owner to close.
6. "Repair once more" runs one fix of the open must-fix and one more review round. When that round leaves a must-fix, the task stops and asks again, with the run one round longer ("4 rounds in a row: 11, 9, 2, 1"); when it leaves none, the run ends and the landing goes on.
7. "Merge with the findings filed" files each open must-fix as one item of `docs/backlog/` that lands on the task's base branch with the merge, merges by the owner's word, and the pull request says that it is not green and names each filed item. The 2 open must-fix of round 3 are two backlog items on `main` after the merge.
8. When even one open must-fix cannot be filed as an item, nothing merges: the owner sees which finding failed and why, and the task still waits for his answer.
   1. The commit that adds the items cannot be pushed to the task's branch: nothing merges, and the owner reads the push's refusal.
9. "Drop" drops the task as `/lem drop` drops it today: the task ends as dropped, and its pull request stays open for the owner to close.
10. The ruling "Only a circuit breaker stops a task" in `docs/rulings/rulings.md` names this stop as the other stop of a task, and the stop is a new bullet under "The review, the pull request and the merge", with the day 2026-12-07.
11. A task in the middle of its landing when the owner updates Lem keeps its count of rounds, and the release before still reads each record this release writes.

## How it works

The run of rounds reads every answered review of the change on the task's record, in time order: the reviews of earlier landings (`landing.archived`, which a start-over fills) and of this one (`landing.reviews`, which a land-again keeps).

```mermaid
flowchart TD
  A["A review round of the change ends"] --> B{"Did it leave a must-fix?"}
  B -->|"no"| C["The run ends, the landing goes on"]
  B -->|"yes"| D{"Third round in a row or more?"}
  D -->|"no"| E["A builder fixes it, as today"]
  D -->|"yes"| F["The task stops and asks the owner"]
  F -->|"repair once more"| E
  F -->|"merge with the findings filed"| G["Each must-fix is an item, his merge, not green"]
  F -->|"drop"| H["The task is dropped"]
```

The stop's state, from the record of the third round to the owner's answer:

```mermaid
stateDiagram-v2
  state "The third round in a row is recorded with a must-fix" as R
  state "The task waits for the owner, in his Inbox and on the board" as W
  state "One fix and one more round" as F
  state "The items are filed and pushed" as I
  state "Proposed, not green, his merge" as M
  state "Dropped, the pull request stays open" as D
  R --> W
  W --> F: "repair once more"
  F --> W: "that round leaves a must-fix"
  W --> I: "merge with the findings filed"
  I --> W: "an item cannot be filed or pushed"
  I --> M
  W --> D: "drop"
```

## Tasks

1. **A review's must-fix keeps its place on the record.** The record a review agent writes (`reviews/review-N.json`, `src/lem/model/landing/review_said.py`) gains a list of the change's must-fix, one entry for each that it counts, each with its place in the code, its title in a few words and what it found. `lem land read --record` refuses an answered record whose list does not hold one entry for each counted must-fix, and names the fix. The task's record keeps the list beside the counts (`src/lem/records/landing/review.py`, `Reviewed`), as a key the release before reads past; a review recorded by the release before has counts and no list, and still reads. `skills/lem/prompts/review.md`, step 8, asks for the list; that text is at its word limit (`tests/unit/texts/word_limits.toml`), so the builder removes as many words from it as it adds. Serves criteria 5, 7 and 11. Files: `src/lem/model/landing/review_said.py`, `src/lem/model/landing/review.py`, `src/lem/records/landing/review.py`, `skills/lem/prompts/review.md`, and their tests under `tests/unit/landing/`.
2. **The run of rounds and the stop.** One rule of the model counts the run: every answered review of the change across the task's landings (`landing.archived` and `landing.reviews`, by their time), a gap round too; a round with no must-fix ends the run; an attempt nobody answered and the read of a conflict's resolution neither count nor end it. The rounds are numbered across the task, in time order ("round 3" is the task's third answered review of the change). The stop is that rule's result, never the hold alone: while the run's newest round is its third or later and no answer of the owner on the landing names that round, `phases.preparing` names the stop before each of its rows (after the repair limit), so no fix builder, round, start or proposal is due, also after a start-over, a land-again or a `lem task move` that cleared the hold; the task's status stays as it is. The hold is the stop's display for the board, `lem waiting` and the Inbox: a `Blocked` hold with its own `why` (which names the round) and a `fix` that names the three answers, in the form `src/lem/model/landing/repair_limit.py` uses. `lem land read --record` puts it in the same write as the round that makes the stop; while the rule holds and the task has no such hold (a move cleared it), `lem land next` names `lem land stop SLUG`, which puts the hold back and does nothing else, and refuses when the rule does not hold. The stop holds also when the owner's approval of the merge stands and in a task that goes alone. The board's row and `lem waiting` show the task as waiting for the owner. Serves criteria 1, 2, 3, 4 and 11. Files: a new module beside `src/lem/model/landing/review_due.py`, `src/lem/model/landing/review.py`, `src/lem/model/landing/phases.py`, `src/lem/app/landing/review.py`, the command `lem land stop` under `src/lem/cli/land/` and its module under `src/lem/app/landing/`, `src/lem/records/landing/record.py`, and their tests, with one journey of the path in `tests/journeys/` and one unit case of a `lem task move ready --start-over` over the stop, after which `next` names `stop` again.
3. **The stop's question in the Inbox.** The board's server's message for this stop in the task's thread puts the decision first, as the breaker's and the plan's messages do (`src/lem/addons/inbox/body.py`, `CHOICES`): one line that says why the task stopped, each open must-fix of the newest round in a few words with its place, the run's counts ("3 rounds in a row: 11, 9, 2"), and the three answers, each with what it does: repair once more; merge with the findings filed, each written as an item in `docs/backlog/`; drop, with its pull request left open for the owner to close. For a newest round of the release before, with counts and no list, the message names the count and the review's file. No option is recommended, and nothing picks one under "go alone" or "busy". Serves criteria 4 and 5. Files: `src/lem/addons/inbox/body.py`, `src/lem/addons/inbox/stops.py`, the module of the row's words if the board names the stop, and their tests under `tests/unit/addons/`.
4. **The answers "repair once more" and "drop".** One command of the landing takes the owner's answer to the stop. "Repair once more" keeps his answer on the record against the round it answers (a new key of `Landing`, which the release before reads past) and lifts the hold; the landing then names the fix of the open must-fix and one more round, past the limit of two rounds in a landing (`review_due.counted` counts the rounds after his answer, as it counts those after a gap round). When that round leaves a must-fix, the run is one round longer and the stop of task 2 comes again ("4 rounds in a row: 11, 9, 2, 1"); when it leaves none, the landing goes on. "Drop" drops the task through today's drop (`src/lem/app/tasks/drop.py`): the task ends as dropped, and its pull request stays open. The command refuses any answer while the task holds no stop. Serves criteria 6 and 9. Files: a new command under `src/lem/cli/land/` and its module under `src/lem/app/landing/`, `src/lem/model/landing/review_due.py`, `src/lem/records/landing/record.py`, and their tests.
5. **The answer "merge with the findings filed".** The same command, with that answer, writes one item of the backlog folder for each open must-fix of the newest round, from the list of task 1, in the item format `lem land file` writes (`src/lem/app/landing/filing.py`), commits them on the task's branch, and pushes the branch. Only when every item is written, committed and pushed does it keep his answer and lift the hold; when any one fails, it keeps the hold, writes nothing on the record, and its refusal names the finding or the push and git's words, which the session says and the hold's line carries. The review still covers that commit, as it covers the commit of `lem land file`'s items (`src/lem/model/landing/review_cover.py`, `covers`). His answer is his word to merge: it is kept as his approval for the tip that holds the items, so the proposal and the merge ask him nothing more, and the merge is `--by owner` (`skills/lem/stages/land-owner.md`, step 8; `src/lem/model/landing/merge_approval_given.py`). The pull request says that it is not green, with the first line naming the merge with open must-fix, and names each filed item. A round of the release before, with no list, cannot be filed: the command refuses that answer and names the review's file. Serves criteria 7 and 8. Files: the command's module of task 4, `src/lem/model/landing/review_cover.py`, the pull request's text modules (`src/lem/app/landing/pr_*.py`) and its not-green reasons (`src/lem/model/landing/green_review.py`), and their tests, with one contract case of the push's refusal in a throwaway repository.
6. **The texts.** The stage texts tell the session what to do at the stop and on each answer, in as few words as the app's own lines allow: the stop's wait and its answers in step 5 of `skills/lem/stages/land.md` and in `skills/lem/stages/land-repair.md`, "Step 5"; the place of the owner's answer in `skills/lem/harness/claude-code/ask-owner.md` when the server's message needs a word there. "Only the circuit breaker stops a task" becomes false in `skills/lem/SKILL.md` ("What holds in every stage", and the table of holds); correct it. The texts are 12 words under the table's total (115,248 of 115,260, measured on this branch on 2026-12-07), so each word added comes out of a text under `skills/lem/` or `agents/`, and each changed text's line in `tests/unit/texts/word_limits.toml` is lowered to its count; no limit and no total goes up. `docs/rulings/rulings.md`: the bullet "Only a circuit breaker stops a task, with a document" names this stop as the other stop of a task, within `tests/unit/guides/test_rulings.py`, and a new bullet under "The review, the pull request and the merge" says the stop and its three answers, with the day 2026-12-07. `docs/when-lem-needs-you.md` names the stop and its three answers. Serves criterion 10. Files: those named.

## Decisions

- **The stop is derived from the reviews and the owner's answers, and a `Blocked` hold with its own `why` shows it; the owner's answer is a new key of the landing, which a start-over keeps.** A hold alone is cleared by every `lem task move` (`holds.left` in `src/lem/model/task/holds.py`), a start-over among them, so the hold cannot be what stops the task (plan talk, question 1). A new value of `OwnerWait` or a new kind of hold would not decode in the release before (`BEFORE = "0.4.25"`, `src/lem/model/task/release.py`), and criterion 11 asks that it reads each record this release writes; unknown keys are read past (`src/lem/records/base.py`). Rests on the scout's read and a dialectic agent's (handoff, "Open").
- **The record of the third round puts the hold in the same write.** A rule in `lem land next` alone would let the session start the fix builder that step 5 already names for a must-fix; one write leaves no step between them (criterion 1).
- **The run is derived from the reviews, never stored as a count.** `landing.archived` and `landing.reviews` already hold every round, in the release before too; a stored count could drift from them.
- **"Repair once more" gives one more round in the landing.** The limit of two rounds would send the request to `propose` before the round that criterion 6 asks for; the rounds counted after his answer start again, as after a gap round (`src/lem/model/landing/merge_gap.py`).
- **Each must-fix of a review keeps its place on the record.** Criterion 5 lists each with its place, and criterion 7 files each as an item; today only the count is on the record and the text is in `reviews/review-N.md` alone (scout, part 2).
- **The answer "merge" files and pushes before it lifts the hold.** Criterion 8 keeps the task waiting when a push is refused; a push in `propose`, after the hold went, would leave no wait.
- **The session's instructions come from the app's lines.** The texts for agents are at their total, and the owner raises it only by his word (`docs/rulings/rulings.md`, "The plan, the build and the tests"); a `why` and a `fix` that name the next command keep the stage texts short.

## What it will not verify

- A real task that reaches three rounds: the journey runs the path in a throwaway repository with recorded reviews, since a real review agent's findings cannot be set.
- The message in the owner's Inbox on his phone: the unit cases read the message's text; the Inbox draws a `- [ ]` choice as the breaker's and the plan's messages already show (`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`).
