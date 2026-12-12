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

1. The guard: `splittable` in `src/lem/model/task/split_records.py` refuses a task whose newest decision by the owner on "the split" chose "one pull request" (the `what` and the `chose` compared with case and the spaces at either end left out), with the code `split`, a `why` that names his decision's id and his choice, and a `fix` that says only the owner's newer word on the split lifts it. It reads the owner's decisions alone, never the newest decision of any level, since the lead logs its own split (`stages/feature.md`, "The split", step 2) before it runs `lem task split`. The matching of "the split" moves from `src/lem/app/landing/pr_feature.py` to the model layer, so that `split_records.py` can use it under import-linter, and `pr_feature.py` imports it from there with its behavior kept. Serves criteria 1 and 2. Files: `src/lem/model/task/split_records.py`, a small module beside it or `src/lem/model/task/` as fits, `src/lem/app/landing/pr_feature.py`. Tests first: the refusal is a rule of facts that a red unit case states before the code exists.

## Decisions

- The guard reads the task's decisions, and adds no key to the record: `pr_feature.split_decision` already finds the decision by its `what` "the split", as the ask said. It rests on `stages/feature.md` and `stages/interview.md`, which log his note as `--by owner --what "the split" --chose "one pull request"`.
- Only a decision with `by: owner` counts. A lead's "one pull request" is the lead's reason for a plan past seven tasks (`stages/plan.md`, step 2), not his word, and a Lem decision of an autonomous task is not his either.
- His newest decision on the split wins, so a later word of his that names parts lifts the stop. The ask names no such case; his newer word is his word as much as the first, and the decisions log keeps both.
- The guard runs whatever the task's status, before the check for a split done already: a split run again after his "One pull request" makes nothing.
- No document is made false: `docs/features.md` step 4 says "no lead splits it later", which the guard now holds in code. No documentation task.

## What it will not verify

- The stage texts that tell a lead not to split after his note stay as they are; no test reads them (a stage file has no test, `AGENTS.md`, "Checks").
