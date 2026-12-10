# The owner's Merge answer to the review's stop merges once

careful: yes, because the change reaches "Lem changes a developer's repository without his word: … a merge", "The landing lets through a change that should not land: … one a person should merge" and "A decision that is the owner's is taken without him": tasks 1 and 2 widen what one answer of his approves and when the board's server merges in his name; it also reaches "A task's record is lost or wrong", since task 1 adds two keys to the landing's record.

## Acceptance criteria

Size: full, because the change reaches which answer of the owner merges a pull request, the words of an Inbox question and a docs page, and two careful topics.

1. In an autonomous task, the owner's "Merge with the findings filed" on the stop after three review rounds merges the pull request in his name, and no second merge question comes.
   1. The task export-notes-in-order runs autonomous: it was opened with `--auto`, and its criteria were approved without the owner.
   2. The review leaves a must-fix in rounds 1, 2 and 3, and the task stops.
   3. The owner picks "Merge with the findings filed".
   4. Lem files the must-fix as a backlog item, and the pull request merges with `--by owner`.
   5. The pull request says not green, with each reason. The owner gets no "Merge / Not now" question for it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_stop_list.py::test_criterion_1_the_write_of_the_round_that_stops_keeps_every_reason_with_its_key tests/unit/landing/test_stop_list.py::test_criterion_1_his_merge_answer_merges_an_autonomous_task_with_no_second_question` in `tests/unit/landing/test_stop_list.py` `tests/unit/landing/test_stop_merge.py` `tests/unit/landing/test_review_stop.py` `tests/fakes/git.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_stop_merge_read.py::test_criterion_1_his_stop_answer_s_approval_stands_once_the_merge_agent_s_read_says_merge tests/unit/landing/test_stop_merge_read.py::test_criterion_1_the_board_s_server_merges_it_in_his_name_on_a_merge_read` in `tests/unit/landing/test_stop_merge_read.py` `tests/unit/landing/test_stop_list.py` `tests/unit/landing/test_stop_merge.py` `tests/unit/landing/test_review_stop.py` `tests/fakes/git.py`
2. The stop's question lists every reason the pull request is not green at that moment, each decision of Lem's with what it picked: for export-notes-in-order it lists the must-fix, "the owner did not approve the criteria", and "decision 3, taken by the dialectic: keep the notes in the order of their dates".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_stop_reasons_message.py::test_criterion_2_the_stop_lists_each_reason_each_decision_with_its_pick_and_the_change tests/unit/addons/outside/test_stop_reasons_message.py::test_criterion_2_a_refused_diff_goes_as_missing_and_the_question_still_goes` in `tests/unit/addons/outside/test_stop_reasons_message.py` `tests/unit/landing/test_stop_list.py` `tests/unit/landing/test_stop_merge.py` `tests/unit/landing/test_review_stop.py` `tests/fakes/git.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_stop_diff.py::test_criterion_2_the_record_of_the_round_that_stops_writes_the_diff_its_line_names tests/unit/landing/test_stop_diff.py::test_criterion_2_lem_land_stop_writes_the_diff_that_is_not_there_and_names_it` in `tests/unit/landing/test_stop_diff.py` `tests/unit/landing/test_stop_merge.py` `tests/unit/landing/test_review_stop.py` `tests/fakes/git.py`
3. A reason that the stop's question did not list does not merge on his answer: when decision 4 of Lem's comes after his "Merge with the findings filed", the pull request does not merge, and the merge question comes to him and names decision 4.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_stop_list.py::test_criterion_3_a_decision_after_his_answer_is_not_one_he_approved` in `tests/unit/landing/test_stop_list.py` `tests/unit/landing/test_stop_merge.py` `tests/unit/landing/test_review_stop.py` `tests/fakes/git.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_stop_merge_read.py::test_criterion_3_a_read_that_calls_him_holds_his_stop_answer_s_approval tests/unit/landing/test_stop_merge_read.py::test_criterion_3_a_call_gives_the_merge_to_the_owner_on_his_word` in `tests/unit/landing/test_stop_merge_read.py` `tests/unit/landing/test_stop_list.py` `tests/unit/landing/test_stop_merge.py` `tests/unit/landing/test_review_stop.py` `tests/fakes/git.py`
4. The words say what happens: the Merge choice of the stop's question and the Merge part of "The review's stop" in `docs/when-lem-needs-you.md` say that his answer merges the pull request, also in an autonomous task, and neither promises or hides a second question.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_stop_reasons_message.py::test_criterion_4_the_merge_choice_says_his_answer_merges_and_when_a_question_follows` in `tests/unit/addons/outside/test_stop_reasons_message.py` `tests/unit/landing/test_stop_list.py` `tests/unit/landing/test_stop_merge.py` `tests/unit/landing/test_review_stop.py` `tests/fakes/git.py`
   - no test: the Merge part of "The review's stop" in `docs/when-lem-needs-you.md` is a sentence of a document
5. A task that runs with the owner keeps today's behavior: his "Merge with the findings filed" on the stop merges it, and his own "I review this one", given after that answer, still holds the merge for his review.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_stop_list.py::test_criterion_5_his_word_logged_in_the_second_of_lem_s_mark_holds_his_approval tests/unit/landing/test_stop_list.py::test_criterion_5_with_the_owner_his_answer_merges_and_his_later_word_holds_it` in `tests/unit/landing/test_stop_list.py` `tests/unit/landing/test_stop_merge.py` `tests/unit/landing/test_review_stop.py` `tests/fakes/git.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_stop_merge_read.py::test_criterion_5_with_the_owner_a_merge_read_stands_and_his_later_word_holds_it` in `tests/unit/landing/test_stop_merge_read.py` `tests/unit/landing/test_stop_list.py` `tests/unit/landing/test_stop_merge.py` `tests/unit/landing/test_review_stop.py` `tests/fakes/git.py`

## How it works

One answer of the owner approves the reasons that the stop's question showed him, and nothing
else. Lem writes that list once, when the stop's hold is written, so the Inbox message and a
Merge typed in the session take the same list.

```mermaid
flowchart TD
  A["Round 3 leaves a must-fix: the task stops"] --> B["Lem writes the list of reasons the pull request is not green now"]
  B --> C["The stop's question shows the list and the change he answers"]
  C --> D{"The owner answers"}
  D -->|"Repair or Drop"| E["As today"]
  D -->|"Merge with the findings filed"| F["Lem files each must-fix and keeps his answer with the list"]
  F --> G["The proposal"]
  G --> H{"Is each reason of the proposal the must-fix or on the list?"}
  H -->|"no"| I["The merge question comes to him and names the new reason"]
  H -->|"yes"| J["His approval stands"]
  J --> K{"The merge agent's read"}
  K -->|"merge"| L["The board's server merges in his name, not green"]
  K -->|"call: it found something"| I
```

## Tasks

1. **The list at the stop, and the grant that takes it** (criteria 1, 3, 5). When the stop's
   hold is first written for a round, the same record write keeps the list of every reason the
   pull request is not green at that moment, each with its key and its words, as `green.found`
   gives them (for `careful`, each careful reason the proposal would give, in
   `propose_careful.why`'s order: the owner's word, the shape's topics, the plan's call, the
   edits of Lem's settings files, the review's call and the careful parts of a feature. The
   write of the round has the edits and the feature already (`review_facts.gathered` reads
   the edits as `careful.Edits`, and the context's `world.feature`), so `propose_careful`
   gets one function of the reasons from the record, those edits and the feature, which `why`
   and the list both call; the `fast` reason of a careful task on the fast track is then on the
   list with the proposal's key (decision 7, by the gate); and the `branch.one_lab` of the
   settings, `context.world.rules.one_lab`, which the write of the round has, as `propose`
   takes it). A later write of the same round's hold (`lem land stop`, a
   refused answer's `held_again`) keeps the first list. The owner's merge answer
   (`stop_answer.merged`) copies the keys of the list of its round into the answer, whichever
   way the answer came (the Inbox or `lem land answer`). The grant (`stop_grant.granted`)
   then holds when each key of the proposal is the `must-fix` of the answered review (by kind
   and subject, as today) or a key of that list, counted as `merge_approval_keys.new` counts;
   no release writes a stop's hold or an answer (the stop came after 0.4.27: commit 134e731cd
   is not in `v0.4.27`), so no hold or Inbox message that a release published meets the list;
   an answer with no list, which only a build of `main` before this change writes, keeps
   today's rule, the must-fix only (directions 2 and 9).
   Lem's own merge mark of an autonomous task needs no rule of its own: his merge answer
   pushes through `propose_push.pushed`, whose write (`recorded`) puts the mark
   (`merge_mark.autonomous`) before `stop_answer.merged` keeps `review_seen`
   (`app/landing/stop_merge.py`, `pushed`), so his answer has seen the mark. His own later
   word that he reviews the task holds the approval also when it is logged in the same UTC
   second as the mark (decision 8, by the gate, on criterion 5): the answer keeps, beside
   `review_seen`, the number of the "who merges the task: the owner" decisions on record
   (`marks.REVIEW`, by the owner, Lem's own mark among them), the grant gives that number to
   the approval as a new key of `Standing` beside `review_seen` (the two-release rule), and
   `merge_approval_keys.heard` holds an approval that has the number when the record has more
   such decisions now; an approval with no number keeps today's comparison of moments. Unit
   cases: after his merge answer in an autonomous task with no mark, the approval stands; with
   his word logged in the mark's second (a frozen clock), it does not; a `Standing` of the old
   form, with no number, is judged by its moment.
   Files: `src/lem/records/landing/record.py`, `src/lem/model/landing/review_stop.py` or a
   new module beside it for the list, `src/lem/model/landing/propose_careful.py`,
   `src/lem/records/landing/propose.py` (`Standing`), `src/lem/model/landing/merge_approval.py`
   (`granted`), `src/lem/model/landing/merge_approval_keys.py` (`heard`),
   `src/lem/app/landing/review.py`, `src/lem/app/landing/review_changes.py`,
   `src/lem/app/landing/review_stop.py`, `src/lem/model/landing/stop_answer.py`,
   `src/lem/model/landing/stop_grant.py`, and the unit
   cases in `tests/unit/landing/` (`test_stop_merge.py`, `test_stop_answer.py`,
   `test_review_stop_records.py`), with one case that reads a landing and an answer of the old
   form.
2. **The merge after his answer waits for the merge agent's read** (criteria 1, 3, 5). The one
   rule of whether an approval stands (`merge_approval.stands`) gets one more why, for an
   approval that his stop answer granted (`Standing.by_act` is `stop-answer`) only: it stands
   while the newest settled read of the proposed tip (`mergeread.latest`, of any base) says
   merge and no earlier read of that tip called him (`kept_read.called`); before the first read,
   and after a read that calls him, it does not stand. The why reads no world, only the reads on
   record, as `heard` does. Every reader of an approval asks that rule, so each agrees with no
   rule of its own: `merge.due` names the board's server's merge (`lem land merge SLUG --by
   owner --via server --standing`) only on a read whose verdict is merge, and the owner's merge
   on a call; `merging.proposed_wait` gives the merge agent's read first and the owner's row on a
   call; the merge line (`merge_front.waits`, `holds`, `approved`) takes no approval that a call
   holds, so the next task merges; a moved base sends no such task to a new round
   (`proposed_wait`'s `restands`, `merge_front.resumes`); and a `--standing` merge that the
   server prepared before the call is refused under the merge lock by `merge_asked.tip_why`,
   which asks the same rule. A base that moves after a merge read gives a new round, as today.
   The merge agent's facts say that his stop answer approved the merge and the reasons it
   listed, and name each must-fix of the answered round with the path of its backlog item
   (`stop_merged.filed`). `skills/lem/prompts/merge.md` says that with that fact the agent
   merges unless it found something of its Call list that a person must see, and that a finding
   that is one of those must-fix is no call: he saw it and accepted it as an item, as a line
   under "Seen, not filed" that names an open item of the same defect is no call today. A
   finding of another defect is a call, which holds his approval. A standing approval of any
   other act keeps today's rule.
   Files: `src/lem/model/landing/merge_approval_keys.py` (the new why, beside `heard`),
   `src/lem/model/landing/merge_approval.py` (`stands`), `src/lem/app/landing/merge_facts.py`,
   `skills/lem/prompts/merge.md`, and the unit cases of `stands`, `merge.due`,
   `merging.proposed_wait`, `merge_front.front` and `merge_asked.tip_why`, each with a read that
   calls and a read that says merge. The journey `tests/journeys/landing/test_review_stop.py`
   (`test_criterion_7_merge_with_the_findings_filed_lands_each_must_fix_as_an_item_on_main`)
   asserts today that the server's standing merge is due after a read that calls; this task
   changes that case so that the merge agent's read says merge before the standing merge is
   due, and the landing runs it, since the task changes it. The call that holds the approval is
   held by the unit cases above, not by a second journey.
3. **The stop's question shows each reason and the change he answers** (criteria 2, 4). Under
   the open must-fix, the stop's Inbox message lists each other reason of the list of task 1:
   a decision as "decision N, taken by WHO: PICK" (`green_words.taken_by`, the decision's
   `chose`), every other reason in its own words. It names the commit the stop's round
   reviewed and attaches its diff against the base, a file that Lem writes into the task's
   folder at the stop, in the command that writes the stop's hold (`lem land read --record`,
   and `lem land stop` when the file is not there). The stop's one line in the session
   (`app/landing/review_stop.line`, the `say` of both commands) names that file by its path
   too, so that an answer typed in the session has the diff before it, as an answer in the
   Inbox does. When the Inbox refuses the attachment, the message goes again with the file
   named as missing (`refused.without`), and the file is still in the task's folder by the
   path the session's line names. The Merge choice (`FILED` in `src/lem/addons/inbox/body.py`) says that
   his answer files each open must-fix and merges the pull request in his name, not green,
   with the reasons listed above, also in an autonomous task, and that a reason not listed
   (a new one after his answer, or a call of the merge agent) brings the merge question.
   Files: `src/lem/addons/inbox/stop_parts.py`, `src/lem/addons/inbox/body.py`, the Inbox's
   attachment of the diff (`src/lem/addons/inbox/payload.py` or `prepare.py`), the app's write
   of the diff file at the stop (`src/lem/app/landing/review.py`,
   `src/lem/app/landing/review_stop.py`), the session's line (`review_stop.line`), and the unit
   cases in `tests/unit/addons/` and `tests/unit/landing/`.
4. **The documents say what the code does** (criterion 4). `docs/when-lem-needs-you.md`: the
   paragraph of "The review's stop" that tells what the message gives (today it ends "Last, it
   gives each open must-fix with its place in the code") says that after the open must-fix it
   gives each other reason the pull request is not green, each decision of Lem's with its pick,
   and the commit the round reviewed with its diff attached, which the session's line names
   too (task 3); the
   Merge part of "The review's stop" says that his answer merges the pull request in his name,
   also in an autonomous task, with the reasons the question listed, and when a merge question
   still follows; the part on autonomous tasks (its line "No agent merges it: the merge agent
   writes its review and calls you") names the stop's Merge as the one answer that merges one.
   `skills/lem/stages/land.md`, the stop's part (step 5, "the review's stop"), and
   `skills/lem/stages/land-owner.md`, its opening list, where it says an autonomous task always
   calls him "whatever the agent found": the same exception. `docs/merge.md`, its chart ("Is
   it green?" no → "You read the review and merge") and its line "You also merge each autonomous
   task", which task 2 made false (task 2's report): the same exception, in his name. Each page
   is looked at on the built site at 375, 390 and 430 pixels, a tablet's width and a desktop's.

Task 1 comes first; tasks 2 and 3 touch no common file and run after it, at one moment; task 4
comes last.

## Plan talk

Who argued the plan: the reviewer, Codex `gpt-6.2-sol` at effort `high` (its pane's status
line: "GPT 6.2 Sol high"; the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`, no stand-in;
another family than the defender's); the defender, Claude Code, Opus 5.5 at effort `high` (its
pane's status line: "Opus 5.5 high"). Seven turns, within the bound of 42. The turns are in the
task folder's `talk-turns.md`.

The reviewer's list, as it came, and how each question ended:

1. **Does task 2 stop the merge command too?** `merge_step.allowed` takes a due `merge` step,
   and `merge.decide` takes a `--standing` merge with no look at the read's verdict. Settled:
   the call rule moves into the one rule `merge_approval.stands` (74899c43a), and the merge
   agent's brief reads the approval on record (`merge_approval_given.given`), not `stands`.
   Settled by the two, not checked by the review.
2. **Does task 2 give up the front of the merge line on a call?** Settled by the same repair:
   `merge_front.waits`, `holds`, `approved` and `resumes` ask `stands`. Settled by the two, not
   checked by the review.
3. **What does the merge agent do with a must-fix the owner accepted?** Settled: its facts
   name each accepted must-fix with its item, and a finding that is one of them is no call
   (1bc56c265). Settled by the two, not checked by the review.
4. **A hold that 0.4.27 published?** Settled: no release has the stop (`git merge-base
   --is-ancestor 134e731cd v0.4.27` exits 1); the plan's false words "one that Lem 0.4.27
   wrote" are corrected (2b876890c). Settled by the two, not checked by the review.
5. **Can the owner see the diff before his answer grants a merge?** A design choice. Kept
   decision 6 as the talk left it: the diff file is attached to the Inbox message, and the
   session's line names its path (9875e1822); when the Inbox refuses the attachment, the message
   goes with a `Missing:` line (`addons/inbox/refused.py`, `without`), and his Merge is his own
   with that line before him. The reviewer: on the phone, with the attachment refused and the
   board's door closed, he has no diff to open from the question, which direction 7 asks for;
   the choice is to offer Merge with the `Missing:` line or to ask for the diff for that
   approval. The ladder ran to its end and no level settled it (decision 9, `--by lead
   --unsettled`, so the pull request is not green for it): the gate held it; the personas split
   (the developer wanted the change as text in the message, with a second question when it does
   not fit; the teammate wanted a second question); the dialectic confirmed that a second
   question breaks criterion 1 ("no second merge question comes"), criterion 4 and directions 1,
   2 and 13; the experts split (Fable: the kept decision; Astra: the full diff as text in the
   same question). The kept decision stands: the `Missing:` line, and his Merge still merges,
   as the merge question already goes out with a `Missing:` line (`addons/inbox/payload.py`,
   `Material.named`).
6. **Why `owner` as a fallback for `branch.one_lab`?** Settled: the fallback had no input; the
   list takes `world.rules.one_lab`, which the round's write has (8ab425822). Settled by the
   two, not checked by the review.
7. **How does the list get the proposal's careful reasons?** A design choice. Kept: the list's
   careful reasons are the record's part of `propose_careful.why` (a new `recorded`,
   450c7d8a0), and a `fast` key that differs at the proposal brings the merge question. The
   reviewer: at the stop, `review_facts.facts` already reads the settings edit and the feature
   (`careful.reasons`), so a fast-track task with a settings edit gets a second question for a
   reason that applied at the stop; the choice is the record alone with the extra question, or
   the change's facts that the stop already read. The defender conceded the fact: the plan's
   words "a reason that only the proposal's look at git shows" are wrong for the settings edit
   and the feature. The ladder's gate settled it as checkable by criteria 1 and 2: the list
   takes the change's facts that the stop already read (decision 7, `--by gate`), written into
   task 1.
8. **What input needs the exception for Lem's autonomous mark?** A design choice. Kept
   decision 4 as the talk left it: no exception; the answer's own push writes the mark before
   `review_seen` is kept (`app/landing/stop_merge.py`, `pushed`), and one unit case holds that
   order (abc354da1). The reviewer: a word of the owner's logged after his answer in the same
   UTC second leaves the approval standing (`merge_approval_keys.heard`), so a later "I review
   this one" may not hold the merge; the choice is today's comparison of moments, or a later
   recorded word that holds this approval in the same second too. The defender: the mark's
   moment is the start of `lem land answer` (`app/landing/stop_answer.py`, `clock.now()` before
   the fetch and the push), and his word is logged by an agent after it reads his text. The
   ladder's gate settled it as checkable by criterion 5, which sets no limit of time: the
   approval of his stop answer counts his "who merges the task" decisions (decision 8, `--by
   gate`), written into task 1.
9. **Which task changes the journey?** Settled: task 2 changes
   `test_criterion_7_merge_with_the_findings_filed_lands_each_must_fix_as_an_item_on_main`
   (7f578c6cb). Settled by the two, not checked by the review.
10. **Does task 4 change what the docs say the message gives?** Settled: it changes that
    paragraph too (8f25388c4). Settled by the two, not checked by the review.

Mechanisms a repair added, with the decision each sits on and the reviewer's word:

- the call's why in `merge_approval.stands` (question 1): on decision 5, cite directions 8 and
  13; closed, at the cause;
- the accepted must-fix in the merge agent's facts and the no-call rule of `merge.md`
  (question 3): a layer over decision 5, cite directions 8 and 13;
- the diff file's path in the session's line (question 5): a layer over decision 6, cite
  direction 7; it held as a design choice;
- the record's careful reasons in the list (question 7): on decision 1, cite directions 1, 2
  and 10; it held as a design choice, and the gate replaced it with the reasons of the
  record and the change's facts (decision 7).

Raised, not argued: none. Refused as unpriced: none.

What changed in the plan, by task: task 1, the careful reasons and `branch.one_lab` of the list
(questions 6, 7), no rule for Lem's mark (question 8), and the corrected words on old answers
(question 4); task 2, the call's rule in `merge_approval.stands` (questions 1, 2), the accepted
must-fix in the merge agent's facts (question 3), and the journey (question 9); task 3, the
diff's path in the session's line (question 5); task 4, the paragraph of what the message gives
(question 10); the decisions on `branch.one_lab`, the mark and the call, and the diff file.

## Decisions

- **The list lives in the landing's record, one for each stopped round, and the answer keeps
  a copy of its keys.** Rests on directions 1, 2 and 10: Lem writes the list at the stop,
  before any answer, and a new key beside the old ones holds what he approved. The copy on the
  answer keeps what he answered when a later write of the stop's hold comes.
- **The must-fix is compared by kind and subject, every other reason by its whole key.** The
  must-fix reason's words change after his answer (`stop_merged.words`), and its subject names
  the review; every other key keeps its facts, so a changed fact is a new reason, which asks
  him.
- **The list takes `branch.one_lab` from the settings, as the proposal does.** The list is
  written in the write of the round (`app/landing/review.py`, `review_changes.recorded`), whose
  context has the world and its `rules.one_lab` (`app/landing/world.py`, `rules`), the value
  `propose` takes (`model/landing/propose.py`), so the list holds the decisions that make the
  pull request not green at the stop and no other (direction 12). When the setting changes
  between the stop and the proposal, a decision it makes not green is not on the list, and the
  merge question comes (direction 3, criterion 3) (plan talk, question 6).
- **Lem's `autonomous` mark is seen by his answer through today's order, with no exception.**
  Rests on direction 4 ("the merge takes Lem's own autonomous mark ... as seen"): the merge
  answer's own push writes the mark before the answer keeps `review_seen`
  (`app/landing/stop_merge.py`, `pushed`; `app/landing/propose_push.py`, `recorded`), so the
  direction holds with no exception for the mark. His own "I review this one" after his answer
  holds the merge (criterion 5), also in the mark's second: the approval of his stop answer
  counts his "who merges the task" decisions instead of comparing their moments (plan talk,
  question 8; decision 8, by the gate).
- **A call of the merge agent holds an approval of his stop answer, in every task, in the one
  rule of whether an approval stands.** Rests on directions 8 and 13. The rule is
  `merge_approval.stands`, which the merge step, the owner's rows, the merge line and the merge
  under its lock all ask, so no reader can merge or hold the front on a call (plan talk,
  questions 1 and 2). Today a standing approval merges whatever the read says; for any act but
  the stop answer it still does.
- **The change he answers is a diff file attached to the stop's message.** Rests on direction
  7. Before the first proposal, the branch need not be on GitHub, so a link to GitHub can be
  dead; the file in the task's folder is there at the stop, and the session's line names its
  path, so both places of his answer show it (plan talk, question 5). When the Inbox refuses the
  file, the message carries the `Missing:` line and the Merge choice stays (decision 9, which
  no level of the ladder settled).

## Not verified

- A real autonomous task through GitHub to its merge: the unit cases hold each rule, and the
  journey `tests/journeys/landing/test_review_stop.py`, which task 2 changes, runs at the
  landing.
- The merge agent's verdict in a real read with the new fact: a prompt's effect shows only in a
  real task.
