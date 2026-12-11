# The lowered bars, one entry for each file

careful: yes, because the change rewrites how the pull request lists its lowered bars and how
the review counts their must-fix, and a defect there reaches the owner's topic "A pull request
says green when it should not: ... or the bar went lower".

## Acceptance criteria

Size: full, because the change touches the review's record check, the pull request's text, its send and the review's prompt, and a topic of the owner's is in reach.

1. The pull request lists each file with a lowered bar once, under the bar, with the count of
   its lowered bars, also when the review lists one entry for each test.
   1. The branch deletes `test_a` and `test_b` from `tests/unit/test_dates.py`, and `test_c`
      from `tests/unit/test_refunds.py`.
   2. The review's record lists three lowered bars, one for each test, and holds none.
   3. The body's bar part has two lines: `tests/unit/test_dates.py` (2 lowered bars) and
      `tests/unit/test_refunds.py` (1 lowered bar), each with the builder's reason and the
      review's verdict.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_bar.py` in `tests/unit/landing/test_bar.py`
2. The head of the pull request names each file with a lowered bar that the review does not
   hold once: in the case of criterion 1, the head has one line for `tests/unit/test_dates.py`
   and one for `tests/unit/test_refunds.py`, and no line for each test.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_bar.py` in `tests/unit/landing/test_bar.py`
3. When the review accepts the reason for one removed test in a file and does not accept it for
   another, the file stays flagged at the top and the pull request is not green.
   1. The review holds `test_a` of `tests/unit/test_dates.py` (its code is gone) and does not
      hold `test_b`.
   2. The body's line for `tests/unit/test_dates.py` says that 1 of its 2 lowered bars has a
      reason the review does not hold.
   3. The head names `tests/unit/test_dates.py`, and the pull request is not green.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_bar.py` in `tests/unit/landing/test_bar.py`
4. The review counts one must-fix for each file whose lowered bars it does not hold, so the
   stop's answer "merge with the findings filed" writes one backlog item for each such file: a
   review that does not hold three lowered bars in two files and counts 2 must-fix is taken, and
   one that counts 1 is refused.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_review.py tests/unit/landing/test_stop_merge.py` in `tests/unit/landing/test_review.py` `tests/unit/landing/test_stop_merge.py`
5. A pull request whose bar is lowered in 168 files, with 1,667 lowered bars among them, has a
   body under GitHub's limit of 65,536 characters, and opens.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_body_size.py` in `tests/unit/landing/test_body_size.py`
6. A body over GitHub's limit is never sent: `lem land propose` stops with a refusal that gives
   the body's size, the limit and its largest part, and it does not send the same body again.
   1. A branch's body comes to 70,000 characters.
   2. `lem land propose` refuses before it calls GitHub: "the body of the pull request is 70,000
      characters, GitHub takes 65,536; its largest part is the bar".
   3. The task's session reads the refusal, and Lem sends nothing to GitHub with that body.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_body_size.py` in `tests/unit/landing/test_body_size.py`

## How it works

```mermaid
flowchart TD
  A["The review lists the lowered bars"] --> B["Lem puts the entries of one file together"]
  B --> C{"Does the review hold every bar of the file?"}
  C -->|"yes"| D["One line under the bar, the request can stay green"]
  C -->|"no"| E["One line under the bar and one at the head, not green"]
  D --> F{"Is the body under 65,536 characters?"}
  E --> F
  F -->|"yes"| G["The pull request opens"]
  F -->|"no"| H["Lem refuses before the send and names the largest part"]
```

## Tasks

1. **The lowered bars by file in the model and the text** (criteria 1, 2, 3, 4). Tests first:
   each criterion is a rule of a function that takes a review record and gives lines, reasons
   or a refusal, and a red unit case says what to make. `src/lem/model/landing/bar.py` puts the
   entries of one `name` together (one group for each file, in the review's order); its count
   is its entries, and it holds only when each of its entries holds (`holds` true; None and
   false do not). `bar.reasons` keeps one key for each entry not held,
   today's key (kind `lowered`, subject the file, facts `(name, what)`), and one text for each
   file: the first entry not held of a file carries the file's text, and the others carry no
   text (`green_reason.Reason.text` None), so the head names each file once and every approval
   keeps today's keys (decision 3; plan talk, question 2, the gate's pick).
   `src/lem/app/landing/pr_checks.py` (`lowered_lines`,
   `reasoned`) writes one line for each group, with its count, how many reasons the review does
   not hold, and the reason and the review's sentence of its first entry not held (else its
   first entry). `src/lem/model/landing/review_form.py` (`bar_refused`) counts the files not
   held against `must_fix`, not the entries. The stop's items for the lowered bars come from
   the `bar` list, not from the review's words (plan talk, question 3, the gate's pick):
   `src/lem/model/landing/stop_merged.py` (`placed`) writes one item for each file whose entries
   do not all hold, and one item for each entry of `must` that is not a bar's must-fix; a bar's
   must-fix is one whose title has the form task 3 fixes ("lowered bar in FILE"). So a `must` of
   another defect in the same file never stands in for the file's bar. A stop of a review that
   0.4.28 recorded has must-fix titles of no fixed form: it files each of them and the item of
   each file too, so it can file more items than its must-fix, never fewer. A file of one entry
   keeps the words and the key of today, so that an approval of the owner over such a bar still
   stands.
2. **The body's size before the send** (criteria 5, 6). Tests first: criterion 5 is the
   propose step run on a made-up record of 1,667 lowered bars in 168 files with a fake forge,
   which shows the body under the limit reach `open_pull`, so that a gate that refuses every
   body fails it (plan talk, question 4); criterion 6 is the same run with a body over the
   limit, which shows the refusal, no push and no call of the fake forge's sends. The check
   refuses in `src/lem/app/landing/propose.py` (`written`), right after `pr_text.body` builds the
   body: that function is the gate "before anything is written or pushed", so the refusal
   comes before `opened` publishes the text, pushes the tip (`propose_push.pushed`) and sends the
   body (`propose_push.asked`); the reads of the world before it stay, since criterion 6 is about
   the body's send (plan talk, question 5). The body has a second send, the merge's edit of the
   text (`merge_text.sent`, `update_pull`), which adds the merge's lines to the body the forge
   holds: the same check refuses there before the edit, by the refusal of that step
   (`merge_notes.edit_refusal`). The refusal gives the body's size, the limit and the part of
   the body with the most characters. A part is named where it is made (plan talk, question 6,
   the gate's pick): the lines of the bar (`pr_checks.lowered_lines`) are "the bar", measured
   apart from the Checks fold that holds them (`pr_standard.checks`, `pr_fast.checks`); each
   fold by the summary `pr_folds.fold` takes; a block with a heading by its heading; the head
   (`pr_head`) by "the head". At the merge's edit, whose body is the forge's string, the parts
   are "the text on GitHub" and "the merge's lines". The body the owner reads does not change
   for it. When the text of task 1 does not bring the sample of criterion 5
   under the limit, shorten the head's reason for a lowered bar (the body holds the sentences),
   and say so in the report.
3. **The review's prompt asks one must-fix for each file** (criterion 4). No tests: a stage file
   (`AGENTS.md`, "Checks"). `skills/lem/prompts/review.md`, step 7 and the `must` key of step 8:
   the `bar` list stays one entry for each place where the change lowers the bar (one for each
   deleted test), each with its own `holds` and `why`, as today, so that a file with one test
   held and one not keeps both verdicts (criterion 3) and a read of a resolution keeps the
   verdict of each (step 1); the `what` of a deleted or skipped test names the test
   ("`test_c` deleted"), so that the key of decision 3 tells one test from another; the
   must-fix of the lowered bars is one for each file whose entries do not all hold, its `where`
   the file and its title in the fixed form "lowered bar in FILE", which the stop reads (task
   1), never one for each test. The text of `review_form.py`'s refusals (`UNCOUNTED` and its
   fix) says the same.
4. **The landing's stage files know the refusal `size`** (the documentation task, added in the
   build from the report of task 2). `skills/lem/stages/land.md`, step 6, lists the refusals of
   `propose` that send the session to `stages/land-repair.md`, and `size` is not among them;
   `skills/lem/stages/land-repair.md` says nothing of it. The refusal names the body's largest
   part and says "make that part shorter where it is written (the notes are the session's file;
   a part Lem writes from the record is a defect of Lem for the owner)": the stage files say the
   same, which part is the session's to shorten and which one stops the task for the owner.

## Plan talk

Who argued the plan:

- The reviewer: Codex, model GPT 6.2 Sol, effort high, as its pane's status line showed them
  (seat `codex/gpt-6.2-sol:high`, from `.lem/settings.toml`). Another family than the defender.
- The defender: Claude Code, model Opus 5.5, effort high, as its pane's status line showed them.

The reviewer's list, in its order (7 turns; the talk's record is `talk-turns.md` in the task
directory):

1. **A file with mixed verdicts** (tasks 1 and 3, decisions 1 and 2, criteria 1 and 3): one
   entry for each file has one `holds` and one `why` (`bar.Found`), so it cannot say that one of
   two tests is held; a read of a resolution loses the verdict of each. **Settled**, repaired at
   the cause (25f5603a7, a root repair of decision 1): the `bar` list stays one entry for each
   lowered place, the code groups by file, and only the must-fix goes to one for each file.
   Settled by the two, not checked by the review.
2. **The key of a file's reason** (decision 3): what tells a new bar in a file of the same
   count, and what a stop answer of 0.4.28 over two keys of one file does. Repaired at the cause
   (5dfeaa05f: the facts are the `(name, what)` of each entry, `what` names the test, and the
   0.4.28 approval fails closed). The reviewer held the repair's own text: the facts take held
   entries too, so a test that moves from held to not held keeps the key, which today's
   `bar.reasons` does not, since it filters on `holds` first (`merge_approval_keys.new`). The
   defender did not refute it. **A design choice**, open: the plan's position is the facts of
   every entry (decision 3 as repaired); the reviewer's is that a key must change when the set of
   entries not held changes (`bar.reasons`, `holds is not True`). The ladder takes it
   (`stages/plan.md`, step 5); its pick is below.
3. **The stop and the must-fix agree on the files** (task 1, decision 1, criterion 4): a count
   of `must_fix` lets a `must` of another defect stand in for a file. Repaired (3a9187315): the
   record check refuses a file not held that no `must` names by its `where`. The reviewer held it
   as a layer over decision 1: a `must` of another defect in the same file
   (`tests/unit/test_refunds.py:test_currency`) passes, and the stop leaves the bar out
   (`stop_merged.placed`). The defender refuted with a cite: `review_must.Finding` (`where`,
   `title`, `what`) ties a must-fix to no bar entry, and decision 2 keeps the record's form under
   the two-release rule. The reviewer held it. **A design choice**, open: whether criterion 4 can
   rest on the prompt to tell two findings of one file apart. The ladder takes it; its pick is
   below.
4. **What proves "and opens"** (task 2, criterion 5). **Settled**, repaired (4cf8b67bd): the
   test runs the propose step on the made-up record with a fake forge and sees the body reach
   `open_pull`. Settled by the two, not checked by the review.
5. **Which effect the size refusal precedes** (task 2, criterion 6). **Settled**, repaired
   (3d3cc6c5c): the check refuses in `propose.written`, after `pr_text.body` and before the
   publish, the push and the send; and before the merge's text edit (`merge_text.sent`), the
   second send of the body, which the plan had missed. The reviewer held the edit gate as a layer
   over decision 4, since its refusal asks for the same edit again; the defender refuted: that
   loop is today's (`forge_gh_shell.unanswered` through `merge_text.sent` to
   `merge_notes.edit_refusal`), and the gate gives the same refusal one call earlier with no send.
   Closed. Settled by the two, not checked by the review.
6. **What a part is, for the largest part** (task 2, decision 4, criterion 6). Repaired
   (e215e3180): a part is a block by its heading, and the bar's lines a part of their own. The
   reviewer held it: a fold keeps its name in its opening line and leaves `Block.heading` empty
   (`pr_folds.fold`), and the merge's edit has only the forge's string (`merge_text.sent`). The
   defender did not refute it. **A design choice**, open; the ladder takes it; its pick is below.

The picks of the ladder (`stages/plan.md`, step 5), each settled at its first level, the
question gate, and logged in the task's decisions; each is written into the tasks and decisions
above:

- Question 2, decision 3 of the log: **C**, one key for each test not held, as today, and one
  text for each file. The gate: cheap; option A breaks the ruling "A fresh merge agent reads
  every proposed task ... unless his Merge at the review's stop approved each of its reasons"
  (`docs/rulings/rulings.md`, "The review, the pull request and the merge"), and C keeps every
  approval of 0.4.28.
- Question 3, decision 2 of the log: **B**, the stop's items for the lowered bars come from the
  `bar` list in code, and a bar's must-fix has the fixed title "lowered bar in FILE". The gate:
  checkable; criterion 4 and the ruling "A merge files each open must-fix as a backlog item"
  (the form is the session's) rule out A; C changes the record's form.
- Question 6, decision 1 of the log: **B**, a part is named where it is made, at both sends.
  The gate: cheap; A fails criterion 6 for a fold, and B and C differ in the words of one
  refusal.

Each mechanism a repair added, with the decision it sits on and the reviewer's word:

- The record check that each file not held is the `where` of a `must` (question 3): it sat on
  decision 1 (the stop follows `must`), which rests on existing code (`stop_merged.placed`);
  the reviewer: holds, a layer over decision 1. The ladder's pick replaced it: the stop's bar
  items now come from the `bar` list.
- The size check before the merge's text edit (question 5): it sits on decision 4 (refuse, never
  cut), which rests on criterion 6 ("never sent"); the reviewer held it as a layer over decision
  4, then closed it after the refutation.

Raised, not argued: a fresh review round can inherit two open bar must-fix of one file from a
review of 0.4.28; step 5 of `skills/lem/prompts/review.md` counts both, and the revised step 7
counts one (mechanism: the must-fix of an earlier round carried into the next; place:
`skills/lem/prompts/review.md`, steps 5 and 7). The review before the pull request checks it as
a claim.

Refused as unpriced: none.

What changed in the plan, by question and by task:

- Task 1: the count of a group is its entries, and a group holds only when each entry holds
  (question 1); the facts of a file's key (question 2); the record check of each file not held
  against `must` (question 3).
- Task 2: criterion 5's test runs the propose step to the fake forge (question 4); the check
  sits in `propose.written` and before `merge_text.sent`'s edit (question 5); what a part is
  (question 6).
- Task 3: the `bar` list stays one entry for each lowered place, and only the must-fix is one
  for each file (question 1); `what` names the test (question 2).
- Decision 1 rewritten (question 1); decision 3 rewritten (question 2).

Agreement carries no authority: the review before the pull request reads each settled position
as a claim.

## Decisions of the plan

1. **The grouping is in code; the record stays one entry for each lowered place.** The body,
   the head and the count group the entries by file, so the body is right for every record, one
   of 0.4.28 too, which the two-release rule makes this release read. The record keeps one
   entry for each test because one `holds` and one `why` cannot say that one of a file's two
   tests is held and the other not (criterion 3), and a count read from `what` would be words,
   not a number (plan talk, question 1). The count of must-fix follows the review's `must`
   list, which only the prompt can make one for each file, so the prompt's must-fix changes
   (task 3) and its `bar` list does not; the stop's items for the lowered bars come from the
   `bar` list in code, so they never rest on the review's words (plan talk, question 3, the
   gate's pick, decision 2 of the task's log).
2. **The record's form stays.** `Named` keeps its keys; nothing new is written. The two-release
   rule asks nothing more.
3. **The head says one text for each file, and the keys stay one for each test not held.** The
   keys are today's (`bar.reason`: kind `lowered`, subject the file, facts `(name, what)`), one
   for each entry not held; the first of a file carries the file's text and the others carry
   none (`green_reason.Reason.text` None), so the head names each file once (criterion 2). A
   test that moves from held to not held adds a key, and a new test in a file he approved adds
   one too, since its `what` names the test (task 3): each asks the owner again, as the merge
   agent's ruling asks ("unless his Merge at the review's stop approved each of its reasons").
   Every approval and stop answer of 0.4.28 keeps its keys across the update. Where a review
   writes the same `what` for two tests, today's keys could not tell them apart either (plan
   talk, question 2, the gate's pick, decision 3 of the task's log).
4. **A body over the limit is refused, not cut.** A cut body hides a part of what the owner
   reads, and the shared rules say "no silent fallbacks, no quiet degradation". The refusal
   names the largest part, so a later task can shorten it.

## What it will not verify

- The size of a real body from the tests-cut branch: its review has not run. Criterion 5 uses a
  made-up record of 1,667 entries in 168 files, the counts of `main` at 2c698fcc4 from the
  plan of tests-cut-to-breaks-worth-catching; the length of each reason and sentence is an
  unmeasured estimate that the test names.
- That a reviewer follows the new must-fix of step 7: a stage file has no test; the next
  landing with a lowered bar is its test.

## The bar

- tests/unit/landing/test_review.py: the case `test_a_reason_held_that_nobody_gave_or_not_held_and_not_counted_is_refused` checks the refusal of a lowered bar not counted by its code `bar`, no longer by the words of `review_form.UNCOUNTED` and its fix, which task 3 rewrites to one must-fix for each file; the same case now checks the count itself, two must-fix for three bars in two files taken and one refused (criterion 4).
