# Show the block before the merge of an open task

careful: no. The change is what the board and the Inbox show the owner about where he answers; it makes Lem take no merge, push or record write, and changes no check or review, so no topic of `flow.topics` is in reach (checked against each of the thirteen).

## Acceptance criteria

Size: full, because an autonomous task takes the standard track; the change itself is one rule in two places.

1. While a task with an open pull request has stopped and waits for the owner's word, the task's panel ('Waits for' and the large card) and the sidebar tell him to answer the stop in the task's session, and none of them tells him to merge, also when the Repair question or the merge agent's call waits beside the stop, whichever row comes first.
   1. Task gift-note is open with pull request 41, and its merge agent called the owner.
   2. He picks Repair in the Inbox and writes no note, and Lem asks in the task's thread what to change.
   3. Lem repairs the record of gift-note after a loss of a part of it, and the repair blocks the task with the line "the decisions of gift-note were lost".
   4. The block's row in the sidebar, the panel's "Waits for" and its large card say "The task’s session stopped on something it cannot settle alone: “the decisions of gift-note were lost”. Tell it what to do in the task’s session, or type /lem drop gift-note there to end the task."
   5. The Repair row in the sidebar still says "Answer the question of what to repair in the task’s thread in your Inbox."
   6. No text of the three places says "Merge the pull request on GitHub".
   7. With no Repair question, while the merge agent's call waits for the owner, the sidebar shows no row "Merge the pull request #41" beside the stop.
   - no test: the change reaches no topic of `flow.topics` and no compatibility rule, and is no journey of a main path; the builder checks the views with disposable records, the block alone with the merge agent's call and the block with the Repair question in both orders, and the evidence is the run of a check script in the task directory, which prints the rows, their verbs and the words of the sidebar, "Waits for" and the large card at the base and at the tip.
2. After the owner types `lem task repair gift-note --confirmed` to confirm the repaired record, while the Repair question still has no answer, the stop's row leaves the sidebar, and the panel's "Waits for", its large card and the Repair row in the sidebar say "Answer the question of what to repair in the task’s thread in your Inbox."; when the large card shows the Inbox's way with its link to the thread, the card shows that way alone.
   - no test: the change reaches no topic of `flow.topics` and no compatibility rule; the builder checks it with the same disposable records after the confirm, with and without a linked Inbox thread, in the same run.
3. Every other direction the board gives on a task keeps its words from before this change: an open pull request with nothing waiting says "Merge the pull request on GitHub, or tell the task’s session to land it.", a merge call with no reply says to check the pull request on GitHub, a hold for a release of Lem says "Nothing to answer until the release lifts the hold. To end the task instead, type /lem drop SLUG in the task’s session.", a hold for the owner's step says "In the task’s session, after the step: say go on there, or type /lem drop SLUG to end the task.", and a task queued after a dropped task says to type "start SLUG now" or /lem drop SLUG in any Lem session of the repository.
   - no test: the change keeps these behaviors; the suite holds them, and the builder checks each with disposable records in the same run, whose words are the same at the base and at the tip.

## Rules and their places

**A task stops for the owner's word when a `Blocked` hold with no `after` holds it that is no hold of a release of Lem or of the owner's step (`waits_for.held` is None); while it stops, the board names the stop where he answers and offers no merge.**

The search: `MERGE`, "Merge the pull request" and `status == "open"` in `src/lem/board` and `src/lem/model/owner`, one layer down to the rows (`waiting.going_rows`, `merges.merge_rows`) and one up to their readers (`where.where`, `waiting.elsewhere`, `now.where_of`, `facts.waits_fact`, `addons/inbox/note.py`). Its places, both owned by task 1:

- `going` of `src/lem/board/views/panel/answer.py`: where the owner answers an open task (`MERGE` today). Its readers are `where.where` (the sidebar's hover of each row), `waiting.elsewhere` ("Waits for") and `now.where_of` (the large card).
- `merge_rows` of `src/lem/model/owner/merges.py`: the merge row, whose verb is "Merge the pull request #41" (`verbs.py`), which the sidebar, the panel's "Waits for" (`waiting.verbs_of`) and the Inbox's note (`addons/inbox/note.py`) read.

## The decisions of the plan

- The rule lives in the model, beside `waits_for.held` in `src/lem/model/landing/waits_for.py` or where the builder finds its natural home, and both places read it, so that the merge row and where he answers cannot disagree (decisions 6 and 7 in `lem decisions list show-the-block-before-merge`).
- `going`: an open task that stops by the rule takes `blocked_where`, the branch a task in any other status takes already, which gives the block's words through `blocked`. The release and owner-step holds keep their path to `turn`, since `waits_for.held` names them and they keep the test of `going` they have today.
- `merge_rows`: the question of what to repair keeps its place first (`merging.repairing`), so criterion 1's Repair row stays. Then, while the task stops by the rule, the merge row goes, but for a merge call with no reply on record (`landing.intent`), whose row says to check the pull request on GitHub and stays (the merge recovery). The review row ("Read the merge review") stays: it tells him to read the merge agent's call, not to merge.
- The Inbox reads the same rows, so while the task stops its merge row's note leaves the Inbox, and it comes back when his go-on lifts the block. This rests on the code: Lem's own merge refuses a new call on a repaired or seat block (`merge_evidence.hold_refusal`, `table.held_refusal`), so the note would offer a merge that Lem refuses.
- A block with an `after` (the red base, which a task of its own repairs) keeps the merge words and the merge row: nothing waits for the owner's word there.

## What it will not verify

- The look of the views in a browser: the change alters no layout and adds no text; it swaps existing sentences and removes a row.

## Tasks

1. One rule of when a task stops for the owner's word, read by `going` of `src/lem/board/views/panel/answer.py` (an open task that stops takes `blocked_where`, and only an open task that does not stop gives `MERGE`) and by `merge_rows` of `src/lem/model/owner/merges.py` (no merge row while the task stops, but the Repair row first and a merge call with no reply kept); each docstring says so. Serves criteria 1, 2 and 3. Files: `src/lem/board/views/panel/answer.py`, `src/lem/model/owner/merges.py`, the rule's module, and `docs/backlog/the-panel-of-an-open-task-with-a-repaired-block-and-a-waiting-repair-question.md`, which the branch removes once the check holds. Check: a script in the task directory builds disposable records as `tests/unit/landing/test_owner_repair_word.py` builds them (`merges.opened`, `owner_repairs.repaired`), then `repairs.blocked` and `waiting.rows_of`, and prints the rows with their verbs, the words of `where.where` for each row, `waiting.elsewhere` and `now.where_of` at the base and at the tip for: the block alone with the merge agent's call, the block and the Repair question in both orders, after `repairs.confirmed` with the Repair question left (with and without a linked Inbox thread), an open task with no wait, a merge call with no reply with and without a block, a release hold, an owner-step hold, a merger seat block, and a task queued after a dropped task. Run the unit files of the board views that read `answer` and `fixed_of`, and those of `merges.merge_rows` and the Inbox's notes. Tests after: no criterion takes a test, so the tester has nothing to write.
