# Show the block before the merge of an open task

careful: no. The change is text of the board on where the owner answers; it makes Lem take no merge, push or record write, and changes no check or review, so no topic of `flow.topics` is in reach (checked against each of the thirteen).

## Acceptance criteria

Size: full, because an autonomous task takes the standard track; the change itself is one rule of one function.

1. When a block that waits for the owner's word holds an open task, the task's panel ("Waits for" and the large card) and the block's row in the sidebar send him to the block in the task's session, and none of them tells him to merge, whether the Repair question waits beside the block or not, and in either order of the two rows.
   1. Task gift-note is open with pull request 41, and its merge agent called the owner.
   2. He picks Repair in the Inbox and writes no note, and Lem asks in the task's thread what to change.
   3. Lem repairs the record of gift-note after a loss of a part of it, and the repair blocks the task with the line "the decisions of gift-note were lost".
   4. The block's row in the sidebar, the panel's "Waits for" and its large card say "The task’s session stopped on something it cannot settle alone: “the decisions of gift-note were lost”. Tell it what to do in the task’s session, or type /lem drop gift-note there to end the task."
   5. The Repair row in the sidebar still says "Answer the question of what to repair in the task’s thread in your Inbox."
   6. No text of the three places says "Merge the pull request on GitHub".
   - no test: the change reaches no topic of `flow.topics` and no compatibility rule, and is no journey of a main path; the builder checks the views with disposable records, the block alone and the block with the Repair question in both orders, and the evidence is the run of a check script in the task directory, which prints the words of the sidebar, "Waits for" and the large card at the base and at the tip.
2. Once the owner confirms the repaired record (`lem task repair gift-note --confirmed`) and the Repair question still waits, the panel and the sidebar send him to the Repair question in the task's Inbox thread, as they do with no block.
   - no test: the change reaches no topic of `flow.topics` and no compatibility rule; the builder checks it with the same disposable records after the confirm, with and without a linked Inbox thread, in the same run.
3. The other ways the board directs the owner on a task stay as on the base: an open task with no wait says merge, a merge call with no reply says to check the pull request on GitHub, a hold that waits for a release of Lem or for the owner's step says its own words, and a task queued after a dropped task says "start SLUG now" or `/lem drop SLUG`.
   - no test: the change keeps these behaviors; the suite holds them, and the builder checks each with disposable records in the same run, whose words are the same at the base and at the tip.

## The decisions of the plan

- The fix is in `going` of `src/lem/board/views/panel/answer.py`: an open task gives `MERGE` only when no `Blocked` hold with no `after` holds it. Such a hold then takes the branch that a task in any other status takes already, `blocked_where`, which gives the release's or the owner-step's words through `turn` and the block's words through `blocked`. This rests on the code: `waits_for.held` returns only a `Blocked` hold, and `of_release` and `of_step` build theirs with no `after`, so the release and the owner-step holds keep their words. A block of a seat (the merger's seat that failed) on an open task is a member of the same class and takes the block's words too.
- `where.where` (the sidebar), `waiting.elsewhere` ("Waits for") and `now.where_of` (the large card) all reach `going` through `answer`, so the one change reaches the three places. `fixed_of` stays: with a block row beside the Repair row it returns None, which sends both panel places to `answer`. A merge call with no reply keeps its place first in the large card (`recovery`) and in the sidebar's merge row.
- A block with an `after` (the red base, which a task of its own repairs) on an open task keeps the merge words: nothing waits for the owner's word there.

## What it will not verify

- The look of the views in a browser: the change alters no layout and adds no text; it swaps one existing sentence for another existing one.

## Tasks

1. In `going` of `src/lem/board/views/panel/answer.py`, an open task held by a `Blocked` hold with no `after` takes `blocked_where`, and only an open task with no such hold gives `MERGE`; its docstring says so. Serves criteria 1, 2 and 3. Files: `src/lem/board/views/panel/answer.py`, and `docs/backlog/the-panel-of-an-open-task-with-a-repaired-block-and-a-waiting-repair-question.md`, which the branch removes once the check holds. Check: a script in the task directory builds disposable records as `tests/unit/landing/test_owner_repair_word.py` builds them (`merges.opened`, `owner_repairs.repaired`), then `repairs.blocked` and `waiting.rows_of`, and prints the words of `where.where` for each row, `waiting.elsewhere` and `now.where_of` at the base and at the tip for: the block alone, the block and the Repair question in both orders, after `repairs.confirmed` with the Repair question left (with and without a linked Inbox thread), an open task with no wait, a merge call with no reply, a release hold, an owner-step hold, a merger seat block, and a task queued after a dropped task. Run the unit files of the board views that read `answer` and `fixed_of`. Tests after: no criterion takes a test, so the tester has nothing to write.
