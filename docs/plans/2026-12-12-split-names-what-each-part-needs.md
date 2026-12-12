# Each part of a split names the part it needs

careful: yes, because the change reaches the owner's topic "A task's record is lost or wrong: its state, its decisions and its approved criteria": a part's heading is a part of his approval of the criteria, and the split reads it to write each part's `after`; a heading he approved before this change must keep its meaning, and a release before must still read what a split writes.

## Acceptance criteria

Size: full, because the split reads a new mark in a part's heading, and the stage text and a page of the docs follow it.

1. A part whose heading ends in `(after SLUG)` waits only for the part SLUG of the same feature, and starts when that part lands in the feature branch.
   1. The criteria of the feature `saved-items` have three part headings, in this order: `### save-endpoint: the server saves an item (independent)`, `### ios-save-button: the iOS app saves the item it shows (after save-endpoint)` and `### android-saved-list: the Android app lists the saved items (after save-endpoint)`.
   2. The split opens save-endpoint at once, and queues ios-save-button and android-saved-list, each after save-endpoint only.
   3. save-endpoint lands in `feature/saved-items`.
   4. When save-endpoint lands in `feature/saved-items`, ios-save-button and android-saved-list both get their turn, ios-save-button first because its heading comes first, and neither waits for the other to land.
2. A part whose heading ends in `(independent)` starts at the split, whatever its place among the headings: a third heading `### android-saved-list: the Android app lists the saved items (independent)` opens at once, beside the first part.
3. A part that needs two parts names both, and waits for both: `### share-link: a saved item gets a link to share (after save-endpoint, ios-save-button)` starts when save-endpoint and ios-save-button have both landed in the feature branch.
4. Before it makes any branch or task, the split refuses a heading that names a part below its own heading, a part that is not in the split, or the part itself, and it says which heading, which name, and the fix: `### ios-save-button: the iOS app saves the item it shows (after android-saved-list)`, with android-saved-list below it, is refused with that heading, the name android-saved-list and the fix.
5. A part's ask is its heading's words without the mark: the part ios-save-button has the ask "the iOS app saves the item it shows", with no "(after save-endpoint)" in it.
6. A heading with no mark waits for the heading directly above it, marked or not, and the topmost heading waits for none, so that criteria the owner approved before this change split as he approved them: the heading `### ios-save-button: the iOS app saves the item it shows`, second under `### save-endpoint: the server saves an item`, waits for save-endpoint.
7. After a split made by this change, Lem 0.4.31 still shows the feature `saved-items` queued after its parts, and android-saved-list queued after save-endpoint, even though save-endpoint is not the heading just above it.
8. Each part heading that Lem writes for a new split carries `(after SLUG)` or `(independent)`, and the order of the headings only says which waiting part gets its turn first; an order that the owner gave in his own words ("the Android list after the iOS button") becomes `(after ios-save-button)` in that part's heading, which only his new yes to the criteria removes; and when Lem splits the work with no yes of his to the headings (the lead's split, or a feature that runs without him), its decision of the split names the need of each part, and the feature's pull request shows it.
9. The docs page on a feature in parts shows one example heading for each mark, `(after NAME)` and `(independent)`, says that Lem writes the marks, that a part waits only for the parts its mark names, that when several parts of one feature are ready Lem gives them their turns in the order of their headings, and that a heading with no mark, in criteria approved before this change, waits for the heading above it.

## How it works

The mark at the end of a part's heading decides what the part waits for:

```mermaid
flowchart TD
  A["A part's heading"] --> B{"Its mark"}
  B -->|"(independent)"| C["The part starts at the split"]
  B -->|"(after save-endpoint)"| D{"save-endpoint is above it?"}
  D -->|"yes"| E["Queued after save-endpoint only"]
  D -->|"no"| F["The split is refused: no branch, no task"]
  B -->|"no mark, first heading"| C
  B -->|"no mark, a later heading"| G["Queued after the part before it, as before this change"]
  E --> H["save-endpoint lands in the feature branch"]
  H --> I["The part gets its turn"]
  G --> I
```

## Tasks

1. **The split reads each part's need.** `src/lem/model/task/parts.py`: a heading ends in `(after SLUG)` with one slug or more separated by commas, in `(independent)`, or in no mark. The mark leaves the part's ask (criterion 5). `(after ...)` gives the part's `after` the names in the order the heading gives them; each must be the slug of a part whose heading comes above (criterion 4), else a `split` refusal that names the heading and the name, raised from `parts_of`, which `split_records.planned` and `app/tasks/split.py checked` already run before any branch or record. `(independent)` gives none; no mark gives the heading directly above, marked or not, none for the first (criterion 6). `FORM`, the refusal text, names the three forms. The docstrings of `parts.py`, `part_record.py`, `app/tasks/split.py` and `cli/task/split.py` say the rule as it is now. No record changes form: a part's `after` holds any slug of the split, as `Task.after` does today. Serves criteria 1 to 7. Tests first: the rules are a function from headings to parts, and a red unit test of `parts_of` and of `part_record.part_task` tells the builder what to make. Files: `src/lem/model/task/parts.py`, `src/lem/model/task/part_record.py`, `src/lem/app/tasks/split.py`, `src/lem/cli/task/split.py`.

   A part whose heading carries an `(after ...)` mark, in an approval that is his yes (`Approval.by` `owner`), gets `Task.order` beside its `after` in `part_record.part_task`: the words "his yes to the heading HEADING, approval N". A mark he approved is his order: today `order` stays None, so a read again with no `--after` lifts the wait (`read.queued`), which `behind.lifted` offers when the result is not needed; with `order` set, `behind.lifted` and `read.refusal` hold the wait until his word (`lem task start SLUG --words`), as for any order of his. A heading with no mark, and an approval by `read`, `alone` or `lem`, set no order, as today. No record changes form: `order` is a key Lem 0.4.31 reads. Tests first: a red unit test of `part_record.part_task` for a marked heading under his yes and under `alone`.

   A change from the owner's note that moves only a heading or its mark is a change (criterion 8: his order in words becomes a mark, which reaches his yes only through a change). Today `model/criteria/change.py` `changed` refuses it as `unchanged`, since `pairs.runs` compares `digest.flat`, which holds no heading. `changed` refuses `unchanged` only when each criterion is under the same heading on both sides too (`Criterion.part`, by its number), and the change's page says which headings changed, before and after, as it says a change of the load alone (`board/views/criteria/change.py` `LOAD_ONLY`), from the text he answered (`Change.text`) and the new one, in each place that shows the change's pairs (the board and the Inbox's ask). No record changes form. Tests first: a red unit test of `change.changed` with two sides that differ in one heading's mark only. Files: `src/lem/model/criteria/change.py`, `src/lem/board/views/criteria/change.py`, the Inbox's text of a change in `src/lem/addons/inbox/`.
2. **The board gives the turns of one feature's parts in the order of their headings.** `src/lem/board/duties/queue.py` `tick` gives the owed turns in the order of the task folders, by slug (`store/task_file.py` `candidates`), and a run that waits in the load line ends the look's turns (`given`). The owed parts of one feature go in the order of their headings on the feature's own criteria (the headings `split_records.queued` writes there through `part_groups.written`), read by a function of the model beside `parts.py`; every other owed task keeps its place. No record changes form. Serves criterion 1, step 4. Tests first: the order is a function of the records, and a red unit test with two parts freed by one landing, whose slugs sort the other way, tells the builder what to make. Files: `src/lem/board/duties/queue.py`, a module of `src/lem/model/task/`.
3. **The stage text names the need of each part.** `skills/lem/stages/feature.md`, "The criteria in groups": the example's headings take their marks, the bullet "Each part waits for the part before it" goes, and the rule of criterion 8 takes its place, with the owner's order in words as a mark only his new yes removes; "The split", step 2, and the line before the criteria's ask at step 6 say which parts start and which wait by their marks; "The lead's split", steps 1 and 2, say that the headings of `criteria-split.md` name each part's need and that the decision of the split names them in its `--chose`. `skills/lem/stages/interview.md`, "Without him", step 5: its `--chose` example names each part's need. Each other sentence of `skills/lem/stages/interview.md` and `skills/lem/harness/claude-code/ask-owner.md` that says a part waits for the one before it. Serves criterion 8. Tests after: a stage text has no test; its test is a real feature (the suite of 2026-12-08).
4. **The docs page.** `docs/features.md`: its example takes the marks, one heading for each, and the line "Each part waits for the part before it. A part with `(independent)` starts at once." gives the rule of criteria 1, 2, 4, 6 and 9 in ASD-STE100, in the present tense. The writer takes it, and looks at the page on the built site at the widths `AGENTS.md` names. Serves criterion 9.

## Decisions

- **The mark is `(after SLUG)`, and `(independent)` stays.** The report's B3 asks that each part name its input; the heading already carries `(independent)`, which the owner's approval keeps word for word, so a second mark in the same place is the smallest form, and Lem 0.4.31's parser still reads such a heading as a part (its ask then holds the mark). Rests on `parts.py` `HEADING` at 67f682a56.
- **A heading with no mark keeps its old meaning.** A part's heading is in the owner's approval (`part_groups.grouping`), and a split runs again over the headings on the feature's record; to read an approval made before this change as "needs nothing" would start a part before the part it was approved to wait for. The stage text asks every writer for a mark, so a new split has no unmarked heading after the first.
- **A part names only parts above it.** Then no two parts wait for each other, by construction, and the order of the headings stays the order of the parts' priority. Rests on the queue: a queued task starts only when each task of `after` landed or was answered (`model/task/queue.py`), so a cycle would hold both parts for ever.
- **One part or more.** `Task.after` is a tuple, and the queue waits for all of it; the evidence's PR 279 waited for two parts. The ask's words "a part, or nothing" name the kind of result (a part of the feature, not a sync), which `(after a, b)` keeps.
- **No release at a feature sync; the queue's order, and no new place.** A feature sync as a need is out of the task's scope (decision 2 of the record). The order of the headings already decides the order in which the split opens the parts that start at once (`split_shown.shown` keeps the order of the parts, `starts` follows it). The board's queue duty gave the owed turns by slug, so task 2 orders the owed parts of one feature by their headings, as the task's outcome asks ("the order of the headings only decides which waiting part takes the next free place"); the dialectic found the gap (decision on criterion 1).
- **A refusal after the owner's yes.** A heading with a wrong name is refused at the split, after his approval, as a heading with a wrong slug is today; the fix is the criteria again for his yes. No check moves to `lem criteria approve`.

## What it will not verify

- The time a real feature saves: the replay's 2,984 task-minutes are Astra's unmeasured estimate, and the next feature in parts shows it.
- A downgrade: a split cut off half way, run again by Lem 0.4.31 over a heading with `(after SLUG)`, finds the part's ask without the mark and refuses it as another task (`split_records.same`); it names its fix, and nobody runs two releases on one split.
