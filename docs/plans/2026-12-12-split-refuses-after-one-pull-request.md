# The split refuses a task the owner kept as one pull request

careful: yes, because the change is the code guard of the topic "A decision that is the owner's is taken without him": today a lead can run `lem task split` after his "One pull request", and only the stage texts stop it.

## Acceptance criteria

Size: full, because the guard reaches one of the project's topics, a decision that is the owner's.

1. After I approve the criteria with the note "One pull request", any later attempt by Lem's agents to cut that task into parts is refused with a message naming my choice, and no part, no feature branch and no change to the task is made.
   1. The task board-search has criteria under the part headings search-box and saved-filters.
   2. The owner approves them with the note "One pull request", and Lem logs it as his decision 3 on "the split", "one pull request".
   3. Later a lead logs its own decision 7 on "the split", "two parts: search-box, saved-filters", and runs `lem task split board-search --file criteria-split.md`.
   4. The command exits 1 with the code `split`, says that the owner chose one pull request in decision 3, and makes no part, no branch `feature/board-search` and no change of the task's record.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_split_after_one_pull_request.py::test_criterion_1_his_inbox_yes_with_one_pull_request_refuses_the_leads_split` in `tests/unit/task/test_split_after_one_pull_request.py` `tests/unit/task/test_split.py`
2. Only my newest answer about splitting counts: a "one pull request" choice made by Lem or its agents blocks nothing, and if I say "One pull request" and later tell Lem to split the work into named parts, the split goes ahead.
   1. A lead logs decision 4 on "the split", "one pull request", and board-search has no decision of the owner on the split: `lem task split board-search` runs.
   2. The owner says "One pull request" (decision 3), and later answers "split it in two" (decision 9, "two parts: search-box, saved-filters"): `lem task split board-search` runs.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_split_after_one_pull_request.py::test_criterion_2_his_newest_word_by_its_moment_refuses_the_split` in `tests/unit/task/test_split_after_one_pull_request.py` `tests/unit/task/test_split.py`

## Tasks

1. The guard: a check in `src/lem/model/task/split_records.py` refuses a task whose newest decision by the owner on "the split" chose "one pull request" (the `what` and the `chose` compared as the proof of his word compares a sentence, `sentences.folded`: case, the spaces between words and the end mark left out, so "One pull request." counts). Newest is by the moment of his word, the decision's `proof.at` (`OwnerWord.at`: the time of the message he typed or of his reply in the Inbox), and by the decision's own `at` for one with no proof (a record of the release before); two of the same moment go by their id. The log's order is not his order: a session may log his earlier word after a later one (`owner_word.act_of` takes a typed sentence of any time, `ANY_TIME`). The refusal comes with the code `split`, a `why` that names his decision's id and his choice, and a `fix` that says only the owner's newer word on the split lifts it. It reads the owner's decisions alone, never the newest decision of any level, since the lead logs its own split (`stages/feature.md`, "The split", step 2) before it runs `lem task split`. It is the first check on the task's record, before any check of the split's file: `split_records.planned` runs it before `part_criteria.stale`, `parts.parts_of` and `splittable`, so that a file with two headings of one slug, or an approval that does not match, is refused with his decision and not with the file's fault; and `app/tasks/split.py`, `split`, runs it on the record `release.checked` reads before `texts.sheet_at` reads the file, so that a file that does not read is refused with his decision too. `planned` keeps it under the claim lock, on the records as they are then, as it keeps `splittable` now. The matching of "the split" moves from `src/lem/app/landing/pr_feature.py` to the model layer, so that `split_records.py` can use it under import-linter, and `pr_feature.py` imports it from there, its `what` folded as the guard's. Serves criteria 1 and 2. Files: `src/lem/model/task/split_records.py`, a small module beside it or `src/lem/model/task/` as fits, `src/lem/app/tasks/split.py`, `src/lem/app/landing/pr_feature.py`. Tests first, one test for each criterion (rule 2 of "The rules of a test", `agents/lem-tester.md`). Criterion 1: one case from his Inbox reply, Yes with the note "One pull request" on the criteria's ask, through `lem decisions log --by owner --reply` to the refusal of the split, with a split's file of valid headings, called with `--file` as criterion 1's case is; at the lowest level that can show it (a call of the functions with the Inbox's replies given, no journey). It fails on the base where the log refuses the reply, and is red until tasks 1 and 2 are both built. Criterion 2: the reverse-time case, his "one pull request" given at 12:00 and logged as decision 3, his earlier "two parts" given at 11:00 and logged as decision 9: the split is refused, while the base splits. Criterion 2's cases leave the file out; the command needs it, and the test gives it.

2. His note proves his decision: `lem decisions log SLUG --by owner --what "the split" --chose
   "one pull request" --why "HIS NOTE" --reply ID` on no breaker takes his reply whose answer on
   the criteria's ask picks Yes with the note "One pull request" (`stages/feature.md`, step 6,
   "One pull request"), so that the decision the guard reads is on record from his approval in
   the Inbox. Today the command refuses it: `word_reply.picks_of` reads `selected`, `other` and
   `text` of his answer and never its `note`, so `word_reply.choice` finds no pick "one pull
   request", and `asked_reply.picks` finds no ask whose answers pick it. A whole sentence of his
   answer's note counts as his word beside his picks only for the act of that command on no
   breaker: the act `owner_word.act_of` builds when `asked.breaker` is None carries a mark of its
   own, and the check reads that mark, never the act's kind, since `asked.question` and `lem ask
   took` (`reads=True`) make acts of kind `question` too. The note is compared as
   `criteria_note` compares one (`sentence_of`: case, spaces and the end mark left out, so "One
   pull request." passes and "Not one pull request" does not); the proof's `quote` is that
   sentence and its `message` his whole reply, as now. `asked_reply.bound`, which finds the ask
   whose answers pick `--chose`, reads the note the same way for that act, and
   `cli/decisions/log.py` takes only `since` from the act `asked_reply` builds, so the mark goes
   on the act of `owner_word.act_of`. A breaker's act, a merge, `lem land answer`, `lem ask took`
   and a talk's question keep their picks alone. Serves criterion 1. The two texts that say a
   reply proves only his pick say the note too: `skills/lem/SKILL.md`, "His word carries its
   proof" ("on no breaker, the ask of the task whose message his reply answers"), and the
   docstring of `src/lem/cli/decisions/log.py`. Files: `src/lem/app/owner/word.py` (the mark on
   `Act`, a call's value that no record keeps), `src/lem/app/owner/word_reply.py`,
   `src/lem/app/owner/asked_reply.py`, `src/lem/app/decisions/owner_word.py`,
   `skills/lem/SKILL.md`, `src/lem/cli/decisions/log.py`. Its test is criterion 1's one test
   (task 1): no test of its own (rule 2 of "The rules of a test": one test for a criterion).

3. The documentation: the texts that say a reply in the Inbox proves only his pick say that, on
   no breaker, a whole sentence of his note on the answer proves the decision too (task 2). In
   `skills/lem/SKILL.md`, "His word carries its proof": the `--reply ID` line ("the id of his reply
   in the task's Inbox thread that picks the act's option") and the paragraph "With `--reply`, a
   decision's `--chose` is the option he picked ... on no breaker, the ask of the task whose message
   his reply answers". In `skills/lem/stages/interview.md`, line 146: "since a reply proves only his
   pick", for a decision on no breaker (careful, build, stop after the plan). A breaker's act, a
   merge, `lem land answer` and `lem ask took` keep their picks alone, and the texts that say so
   stay. Other open tasks change other lines of `skills/lem/SKILL.md` (codex-can-drive-a-task line
   376; shape-here-or-new-session lines 3, 33, 65-66, 71, 74, 205).

## Plan talk

Who argued the plan:

- the reviewer: Codex, GPT 6.3 Astra at high, as its pane's status line showed (the seat
  `codex/gpt-6.3-astra:high`, from `.lem/settings.toml`); one reviewer sat, with no stand-in.
  Another family than the defender's.
- the defender: Claude Code, Opus 5.5 at high, as its pane's status line showed.

The say-back agreed with the criteria and with the code, so there was no question 1. Four turns:
the reviewer's list, the defender's repairs, the reviewer's answers, the defender's close.

The list, as the reviewer gave it:

2. **The note "One pull request" in the Inbox puts no decision on record.** `word_reply.picks_of`
   and `asked_reply.picks` read `selected`, `other` and `text` of his answer, never its `note`, so
   `lem decisions log --by owner --chose "one pull request" --reply ID` is refused, and the guard
   has nothing to read. Repaired in 2450a24dc with task 2 (a sentence of his note proves a decision
   on no breaker). The reviewer held it, `layer over` the decision to read the log (task.md, Ask:
   "A guard needs no new key"): task 2 names the decision's act by kind `question`, which
   `asked.question` and `lem ask took` (`reads=True`) make too, so a note "No." over a picked Yes
   would prove "No" for `ask took`, against the task's own limit; task 2's command lacks `--why`;
   and an `asked_reply` test alone misses the mismatch. The defender checked it and had no
   refutation. **A design choice**: the kept decision (task 2 as the talk left it) against the
   decision reversed (no task 2: the guard holds from his typed word only). The ladder's pick is
   under "Decisions in doubt" below: option 2, decision 2, by the experts.
3. **The log's order is not his order.** A session may log his earlier word after a later one
   (`owner_word.act_of`, `ANY_TIME`). Repaired in 6342a57c1: newest by `proof.at`, else the
   decision's `at`, a tie by id. Settled, `closed, at the cause` (`word_typed.newest` and
   `word_reply.replied_word` keep the message's time; `Taken.proof` may be absent on an older
   record): settled by the two, not checked by the review.
4. **Another refusal comes before the guard.** `planned` calls `part_criteria.stale` and
   `parts.parts_of` before `splittable`, so a file with two headings of one slug is refused for
   its headings and not with his decision. Repaired in 2fd46bc5f: the guard is the first check of
   `planned`, and `split.split` runs it before `texts.sheet_at`. Settled, `closed, at the cause`:
   settled by the two, not checked by the review.
5. **Criterion 2's test.** Repaired in d991407b0 with `- no test` for criterion 2, since its
   cases split on the base. The reviewer held it: criterion 2 in reverse time (his "one pull
   request" at 12:00 logged as decision 3, his earlier two parts at 11:00 logged as decision 9)
   is refused by the guard and split on the base, so a test of it fails there for its own reason;
   and the repair gave criterion 1 two tests (tasks 1 and 2) against rule 2 of "The rules of a
   test" ("Such a criterion gets one test"). The defender checked it and had no refutation.
   **A design choice**: the kept line (criterion 2 untested, criterion 1 tested in tasks 1 and 2)
   against the reversed one (criterion 2's reverse-time test, one test for criterion 1). The
   ladder's pick is under "Decisions in doubt" below: C, decision 1, by the gate.

Each mechanism a repair added: task 2's proof of a decision by his note sits on the decision to
read the decision log with no new key, which rests on the owner's ask (task.md: "A guard needs no
new key"); the reviewer's word: `layer over` that decision, and it held. The ordering by
`proof.at` (question 3) and the guard's place (question 4) changed decisions 3 and 4 of the plan,
each `closed, at the cause`.

No question was raised after the first turn, and no addition was refused as unpriced.

What changed in the plan: task 1 orders his decisions by the moment of his word (question 3), runs
first in `planned` and in `split.split` before the file, with `app/tasks/split.py` among its files
(question 4), and tests criterion 1 first, criterion 2 with `- no test` (question 5); task 2 is
new (question 2); the decisions on the newest word and on the guard's place say so, a decision
on the note's proof is new, and "What it will not verify" names the page's path. After the talk, the ladder's picks ("Decisions in doubt") rewrote task 2's mark and the tests of both tasks.

## Decisions

- The guard reads the task's decisions, and adds no key to the record: `pr_feature.split_decision` already finds the decision by its `what` "the split", as the ask said. It rests on `stages/feature.md` and `stages/interview.md`, which log his note as `--by owner --what "the split" --chose "one pull request"`.
- Only a decision with `by: owner` counts. A lead's "one pull request" is the lead's reason for a plan past seven tasks (`stages/plan.md`, step 2), not his word, and a Lem decision of an autonomous task is not his either.
- His newest decision on the split wins, by the moment of his word (`proof.at`), not by the order of the log, so a later word of his that names parts lifts the stop and an earlier one logged late does not. The ask names no such case; his newer word is his word as much as the first, and the decisions log keeps both.
- The guard runs whatever the task's status and whatever the split's file holds, before every other check of the split (its file, its parts, a split done already): a split run again after his "One pull request" makes nothing, and every refused attempt names his decision (criterion 1, "any later attempt").
- His note on the answer proves a decision on no breaker (task 2), so that his Yes with "One
  pull request" in the Inbox puts the decision on record with no second question to him. It sits
  on the first decision (the guard reads the decision log, which rests on the ask: "A guard needs
  no new key"), and reaches the reply proof of `lem decisions log --by owner` on no breaker
  alone. A note is his own words on the very question Lem sent, as strong as a pick; the
  criteria's No already takes a note as its proof (`word_reply.criteria_note`).
  The act of that command carries a mark of its own, never its kind (question 2 of the talk).
- No page of the docs is made false: `docs/features.md` step 4 says "no lead splits it later", which the guard now holds in code. The texts task 2 makes false, the proof's sentences of `skills/lem/SKILL.md` and one line of `skills/lem/stages/interview.md`, are the writer's, in task 3 (a builder commits no page of the documents, rule 14 of its standing rules; task 2's builder listed them).

## Decisions in doubt

The two design choices of the plan talk, each taken up the ladder after the talk
(`stages/plan.md`, step 5), with its pick written into the tasks above:

- **Question 2: how his note in the Inbox reaches the record.** Picked: option 2, a whole
  sentence of his note proves a decision logged by `lem decisions log --by owner --reply` on no
  breaker only, marked as that command's act; decision 2, `--by experts` (Fable and GPT 6.3 Astra,
  two families, both option 2). The gate held it (no ruling; option A by kind broken by `lem ask
  took`); the personas (the developer and the teammate, Opus) leaned to a third choice "One pull
  request" on the criteria's question; the dialectic confirmed two breaks of that choice
  (criterion 1 and its case 1.2 name his note, and so does the ask), and the experts took option
  2. Options against it: a second Inbox question (a window with no guard and one more touch), and
  the third choice (his note stays unproved, the yes rule changes).
- **Question 5: which tests.** Picked: C, one test for each criterion, criterion 1's from his
  Inbox Yes with the note to the refusal, criterion 2's the reverse-time case; decision 1, `--by
  gate` (checkable: rule 2 of "The rules of a test" excludes two tests for criterion 1 and a
  `no test` where a test can hold it; B or C cheap to reverse, C runs criterion 1's whole
  sentence).

## What it will not verify

- The stage texts that tell a lead not to split after his note stay as they are; no test reads them (a stage file has no test, `AGENTS.md`, "Checks").
- His Yes with the note on Lem's page of the criteria, at the Mac, proves no decision
  (`skills/lem/SKILL.md`, "His word carries its proof": "His answer on Lem's page proves no
  decision: ask him to type it in the session"). There the session asks him to type it before
  the decision is on record, and the guard holds from that typed line; a page proof of a
  decision is a new proof path and stays out of this change.
