# The split refuses a task the owner kept as one pull request

careful: yes, because the change is the code guard of the topic "A decision that is the owner's is taken without him": today a lead can run `lem task split` after his "One pull request", and only the stage texts stop it.

## Acceptance criteria

Size: full, because the guard reaches one of the project's topics, a decision that is the owner's.

1. After I approve the criteria with the note "One pull request", any later attempt by Lem's agents to cut that task into parts is refused with a message naming my choice, and no part, no feature branch and no change to the task is made.
   1. The task board-search has criteria under the part headings search-box and saved-filters.
   2. The owner approves them with the note "One pull request", and Lem logs it as his decision 3 on "the split", "one pull request".
   3. Later a lead logs its own decision 7 on "the split", "two parts: search-box, saved-filters", and runs `lem task split board-search --file criteria-split.md`.
   4. The command exits 1 with the code `split`, says that the owner chose one pull request in decision 3, and makes no part, no branch `feature/board-search` and no change of the task's record.
2. Only my newest answer about splitting counts: a "one pull request" choice made by Lem or its agents blocks nothing, and if I say "One pull request" and later tell Lem to split the work into named parts, the split goes ahead.
   1. A lead logs decision 4 on "the split", "one pull request", and board-search has no decision of the owner on the split: `lem task split board-search` runs.
   2. The owner says "One pull request" (decision 3), and later answers "split it in two" (decision 9, "two parts: search-box, saved-filters"): `lem task split board-search` runs.

## Tasks

1. The guard: a check in `src/lem/model/task/split_records.py` refuses a task whose newest decision by the owner on "the split" chose "one pull request" (the `what` and the `chose` compared with case and the spaces at either end left out). Newest is by the moment of his word, the decision's `proof.at` (`OwnerWord.at`: the time of the message he typed or of his reply in the Inbox), and by the decision's own `at` for one with no proof (a record of the release before); two of the same moment go by their id. The log's order is not his order: a session may log his earlier word after a later one (`owner_word.act_of` takes a typed sentence of any time, `ANY_TIME`). The refusal comes with the code `split`, a `why` that names his decision's id and his choice, and a `fix` that says only the owner's newer word on the split lifts it. It reads the owner's decisions alone, never the newest decision of any level, since the lead logs its own split (`stages/feature.md`, "The split", step 2) before it runs `lem task split`. It is the first check on the task's record, before any check of the split's file: `split_records.planned` runs it before `part_criteria.stale`, `parts.parts_of` and `splittable`, so that a file with two headings of one slug, or an approval that does not match, is refused with his decision and not with the file's fault; and `app/tasks/split.py`, `split`, runs it on the record `release.checked` reads before `texts.sheet_at` reads the file, so that a file that does not read is refused with his decision too. `planned` keeps it under the claim lock, on the records as they are then, as it keeps `splittable` now. The matching of "the split" moves from `src/lem/app/landing/pr_feature.py` to the model layer, so that `split_records.py` can use it under import-linter, and `pr_feature.py` imports it from there with its behavior kept. Serves criteria 1 and 2. Files: `src/lem/model/task/split_records.py`, a small module beside it or `src/lem/model/task/` as fits, `src/lem/app/tasks/split.py`, `src/lem/app/landing/pr_feature.py`. Tests first, for criterion 1 alone: the refusal is a rule of facts that a red unit case states before the code exists, with his decision on record and a split's file of valid headings, called with `--file` as criterion 1's case is (criterion 2's cases leave the file out; the command needs it). Criterion 2 has no test: `- no test: it reaches the topic, and no test can hold it, since on the base every split runs and its two cases pass there (rules 1 and 5 of "The rules of a test", `agents/lem-tester.md`); the review reads the guard's two limits in the code, `by: owner` and the newest word by its moment.

2. His note proves his decision: `lem decisions log SLUG --by owner --what "the split" --chose
   "one pull request" --reply ID` on no breaker takes his reply whose answer on the criteria's ask
   picks Yes with the note "One pull request" (`stages/feature.md`, step 6, "One pull request"),
   so that the decision the guard reads is on record from his approval in the Inbox. Today the
   command refuses it: `word_reply.picks_of` reads `selected`, `other` and `text` of his answer
   and never its `note`, so `word_reply.choice` finds no pick "one pull request", and
   `asked_reply.picks` finds no ask whose answers pick it. For an act of kind `question` (a
   decision on no breaker, `owner_word.act_of`), a whole sentence of his answer's note counts as
   his word beside his picks, compared as `criteria_note` compares a note (`sentence_of`); the
   proof's `quote` is that sentence and its `message` his whole reply, as now. A breaker's act,
   a merge, `lem land answer` and `lem ask took` keep their picks alone. Serves criterion 1.
   The two texts that say a reply proves only his pick say the note too: `skills/lem/SKILL.md`,
   "His word carries its proof" ("on no breaker, the ask of the task whose message his reply
   answers"), and the docstring of `src/lem/cli/decisions/log.py`.
   Files: `src/lem/app/owner/word_reply.py`, `src/lem/app/owner/asked_reply.py`,
   `skills/lem/SKILL.md`, `src/lem/cli/decisions/log.py`. Tests first: a
   unit case of `word_reply.replied_word` (or `asked_reply`) with his Yes and the note "One pull
   request" fails on the base with the refusal `owner-word-reply`.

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
- No page of the docs is made false: `docs/features.md` step 4 says "no lead splits it later", which the guard now holds in code. The one text task 2 makes false, the proof's sentence of `skills/lem/SKILL.md`, task 2 changes itself. No documentation task.

## What it will not verify

- The stage texts that tell a lead not to split after his note stay as they are; no test reads them (a stage file has no test, `AGENTS.md`, "Checks").
- His Yes with the note on Lem's page of the criteria, at the Mac, proves no decision
  (`skills/lem/SKILL.md`, "His word carries its proof": "His answer on Lem's page proves no
  decision: ask him to type it in the session"). There the session asks him to type it before
  the decision is on record, and the guard holds from that typed line; a page proof of a
  decision is a new proof path and stays out of this change.
