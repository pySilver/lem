# Jev raises a defect only with a record of real use

careful: yes, because the plan edits a ruling of the owner in `docs/rulings/rulings.md` and what the merge agent checks against an earlier decision of his.

## Acceptance criteria

Size: full, because the rule of Jev's promotion changes in the filing step, the pull request's details, the merge agent's brief and five texts the agents read, and it reaches a ruling of the owner.

1. When the review finds a defect outside the change and calls it under the bar, it may add one last line `Real use: RECORD#ENTRY` that points to a place where the reviewer saw the defect's input in a real run (a test, a made-up input or a copy of the finding does not count), and with no such place it adds no line and goes on at once.
   1. The review of PR 487 sees finding r3.2 outside the change and calls it under the bar.
   2. The reviewer opens decision 4 of the task `a-late-inbox-answer-delivers-its-note-once`, which shows the input.
   3. The finding's run ends with `Real use: task/a-late-inbox-answer-delivers-its-note-once#decision-4`.
   4. The review of `read-escaped-code-marks` finds no record for its finding r1.2 and writes it with no `Real use:` line.
   - no test: a text for agents, whose test is a real task (AGENTS.md, "Checks"); it reaches the topic "A change bends a ruling of the owner", since a citation of no real use files an item that the ruling keeps out
2. A defect under the bar whose run cites a real use, and whose saved Jev score is 0.7 or more, becomes one `worth: later` backlog item whose text keeps the citation.
   1. Finding r3.2 cites `task/a-late-inbox-answer-delivers-its-note-once#decision-4`.
   2. Jev scores it 0.92, and the score is saved in the task's record.
   3. The branch gets one `worth: later` item whose run ends with that `Real use:` line.
   4. The same defect seen again in round 4, and a second run of the filing step, use the saved 0.92 and write no second item; an open item that already holds the defect stays its one item.
   - no test: each part of it holds on the base already (a cited defect at 0.7 or more is written there too, with its run word for word, and a repeat uses the saved score), so a test of it passes on the base; the replay of the plan proves it
3. A defect under the bar that Jev scores 0.7 or more, and whose run cites no real use or only a part of one (no record or no entry), gets no backlog item and no commit: the pull request's "Seen, not filed" shows one line with its place, its title, the reviewer's reason, "not filed: no record of real use cited" and the score, and the task's record keeps it as seen with that score.
   1. The review of `read-escaped-code-marks` sees finding r1.2 and calls it under the bar, with no `Real use:` line.
   2. Jev scores it 0.93.
   3. The branch gets no item and no commit for it.
   4. The pull request's "Seen, not filed" shows its line, which ends "not filed: no record of real use cited; Jev: 0.93".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_real_use.py::test_a_defect_with_no_whole_citation_is_seen_with_the_reason_and_gets_no_item` in `tests/unit/landing/test_real_use.py`
4. For each item Jev raised, the merge agent's brief gives the citation as the reason, and the merge agent opens the cited place and flags the item when the entry is missing, doesn't show the input or a real harm, or goes against a decision the owner already made about the same defect.
   1. Finding r1.1 of `each-tab-opens-with-an-overview` cites `task/scout-names-nearest-code-and-history#q1-20261207T215634Z`, and Jev scores it 0.84.
   2. Lem writes the `worth: later` item with the citation.
   3. The owner kept that defect under the bar before (commit `b09812d8d`).
   4. The merge agent's review flags the item as against the owner's decision.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_merge_facts.py::test_the_merge_brief_explains_an_item_jev_raised_with_its_finding_and_score[its-record-of-a-real-use]` in `tests/unit/landing/test_merge_facts.py`
5. Every other path of an outside defect gives the same result as today: a score under 0.7, Jev off in the settings, Jev with no answer, a defect the review calls over the bar itself, one an open item holds, and an `under:` line of the notes; an item Jev raised before this change keeps its explanation in the merge agent's brief.
   1. The review of `runner-prints-cases-in-order` calls the defect of the base's worker names (`gw0` against `gw3`) under the bar, with no citation, and Jev scores it 0.32.
   2. The pull request's "Seen, not filed" shows its line ending "Jev: 0.32", as today, with no "no record of real use cited".
   - no test: each path gives the same result on the base, so a test of it passes there; the replay of the plan proves it
6. The ruling in `docs/rulings/rulings.md` under "The review, the pull request and the merge" says that Jev raises a defect under the bar to a `worth: later` item only when a record shows a real use of it.
   - no test: the words of a ruling, which AGENTS.md keeps in one bullet and the review reads against the owner's choice

## How it works

A defect that the review calls under the bar gets one of three ends.

```mermaid
flowchart TD
  A["The review calls an outside defect under the bar"] --> B{"Jev's saved score is 0.7 or more?"}
  B -->|"no, or Jev gave no answer"| C["A line of Seen, not filed, as today"]
  B -->|"yes"| D{"Its run ends with a whole Real use line?"}
  D -->|"no"| E["A line of Seen, not filed: no record of real use cited, and the score"]
  D -->|"yes"| F["A worth: later item that keeps the citation"]
  F --> G["The merge agent opens the cited record and flags a bad one"]
```

## Rules and their places

**Jev raises a defect under the bar only when the last line of its run is `Real use: RECORD#ENTRY`, with a record and an entry.** Lem checks the form alone; a reader checks the record.

**A defect that another finding of the same run calls over the bar needs neither.** The two findings share one planned path, and the review's own over call keeps its `worth: later` item, whatever Jev says (decision 15). The merge brief does not say that Jev raised such an item, unless the item also has a whole citation and a score of 0.7 or more: then Jev qualifies it independently, and the brief keeps the citation.

The search: "over the bar", "Jev reads", "worth: later" and `OVER_AT` in `src`, `skills`, `agents`, `docs` and `REVIEW.md`; one layer up, the callers of `filing_jev.raised` and `filing_jev.over`; one layer down, the readers of `Filed.jev`.

- `src/lem/model/landing/filing_jev.py`, `raises`, `raised`, `written`, `placed_as`: the decision, once for each planned path (task 1); `raises` also takes a path that an over finding shares.
- `src/lem/model/landing/filing.py`, `Placed.made`: the paths that an over finding is filed at, `called_over`. An over finding that another task's item holds gives none.
- `src/lem/model/landing/filing_plan.py`, `places_of`: each finding's open item is looked up before the run plans an item, so an item that left holds nothing.
- `src/lem/app/landing/pr_outside.py`, `worded`: the pull request's line, with no "an open item holds it" beside the new reason (task 1).
- `src/lem/app/landing/merge_artifacts.py`, `RULE`, `called_over`, `sighting`, `before`, `raised_of`: the merge brief's reason (task 1), also for an item raised before the landing started over.
- The docstrings and comments that state the old rule: `src/lem/model/landing/filing.py`, `src/lem/model/landing/filing_place.py`, `src/lem/app/landing/filing.py`, `src/lem/records/landing/review.py` at `BarPlace` (task 1).
- The sentences that say `--again` puts an item back, false for an item with no citation that Jev raised before this change (the search: `--again` in `src`, `skills`, `agents`, `docs` and `hooks`): the help of `--again` in `src/lem/cli/land/file.py`, `COMMAND`, `src/lem/model/landing/filing_flags.py`, `src/lem/model/landing/filing.py` and `src/lem/model/landing/propose_filed.py` (task 1), `skills/lem/stages/land.md` (task 2).
- `skills/lem/prompts/review.md`, the sentence of its inputs that leaves each decision unread, step 5 and the record of step 8; `skills/lem/prompts/merge.md`, the disposition check; `skills/lem/prompts/landing-findings.md`, step 3; `skills/lem/stages/land.md`, the filing of step 5; `agents/lem-builder.md`, rule 6 (task 2).
- `docs/rulings/rulings.md` and `docs/pull-request.md` (task 3).

Not a place of the rule: a line `under:` of `report.md` or of the notes. Jev raises nothing there. It stops the step once, and an agent decides (`jev_stops.py`, `propose_jev.blocked`), which criterion 5 keeps.

## Tasks

1. **The condition in the code** (criteria 2, 3, 4 and 5; tests first, because `filing.decide`, `filing_jev.raised`, `pr_outside.worded` and `merge_artifacts.raised_of` keep their signatures, so a red case tells the builder what to make). One function reads the citation from a defect's run: the last line, `Real use: RECORD#ENTRY`, with a record and an entry that hold no space and no second `#`; anything less is no citation. `filing_jev.raised` applies it with Jev's score once for each planned path, to the write and to each place at that path. A seen place whose saved score is at the bar or more ends its line with "; not filed: no record of real use cited; Jev: 0.93"; Jev's word stays last, since `propose_marks.ENDED` reads the end of a line. That line leaves out the review's `open`: `file` asks for the score only when no item holds the defect, so an `open` still in the finding names an item that left. The merge brief's `rule` of an item whose finding has a citation gives that citation as the reason; an item whose findings have none, raised before this change, keeps today's words. The record gets no new key, and `alike.key_of` stays as it is. Files: `src/lem/model/landing/filing_jev.py`, one new module beside it if the style gate asks for it, `src/lem/app/landing/pr_outside.py`, `src/lem/app/landing/merge_artifacts.py`, `src/lem/cli/land/file.py`, and the docstrings and sentences listed above. The builder also runs "The replay" below.
2. **What the agents read** (criteria 1 and 4; tests after, because a prompt has no test and the proof below reads the finished text). Files: the five texts listed above.
   - The review's prompt says when an `under` defect outside the change takes the line, its form (`task/SLUG#decision-4`, `task/SLUG#ASK-ID`, or a commit or a path of the repository with its place), that the reviewer opened the entry and the run says what it shows, what does not count, that it starts no search, agent or wait for one, that no private text goes into it, and that an earlier round's run is still carried word for word. Its inputs' sentence "Leave ... each decision but step 7's unread" says that it means this task's own; the record of another task may be opened for a `Real use:` line, and no citation rests on this task's own decisions or report.
   - The merge agent's prompt says: for an item of `jev_raised` whose `rule` names a cited record, open that record and check that it shows the input and the harm; report a missing entry, an unrelated one, no real harm, or an earlier decision of the owner on the same defect that the item goes against, in the existing disposition check. A decision of his that agrees with the item is no issue. An item whose `rule` names no record was raised before Lem asked for one: that alone is no missing entry. `task/SLUG` is that task's folder beside this task's.
   - The other three texts say when Jev's read files an item now, and keep the separate harm test: a real occurrence can have negligible impact.
   - The builder also prepares the two disposable merge briefs of "The merge agent's proof" below, in `proof/` of the task directory, with the code of task 1. It starts no merge agent.
3. **The documents** (criterion 6). `docs/rulings/rulings.md`: in the bullet "Lem's agents file a defect outside the task as a `worth: later` item only when it happens today ...", the sentence "Jev still raises one over the bar to a `worth: later` item." becomes the new rule, with its day, 2026-12-21. `docs/pull-request.md`: the row "Seen, not filed" and the sentences on Jev under the table say what the owner reads now. One more sentence there says the exception of criterion 4: when Lem keeps an earlier merge review after a resolved conflict or a repair, no second agent checks the record of an item that Jev added after that review.

## Plan talk

Argued on 2026-12-22 by the defender (claude, Opus 5.6, high) and one reviewer (codex, GPT 6.3 Astra, high), two families, in 4 turns. The say-back agreed with the criteria and the code, so there is no question 1.

2. **A carried merge review opens no citation, though criterion 4 says "For each item Jev raised".** A design choice, which the personas settled after the talk for the plan's side (decision 11).
   - The defender: criterion 4 speaks of the merge agent's brief, and a carried read has none (`resolution.tip_carries`, `proposal_carry.stop_read`, `phases.opened`). It is today's rule for each item `file` writes there. Of 95 carried reads in 378 records, one had a review between the read and its carry, with no outside defect.
   - The reviewer: the approved text asks for each item, and the two cases it ran go to the merge with a citation nobody opened, which can go against `b09812d8d`. The count measures past frequency. It proposes no change to the carry.
3. **The review's prompt forbids the reviewer to open a decision.** Settled: task 2 limits `skills/lem/prompts/review.md:37-38` to this task's own. Settled by the two, not checked by the review.
4. **The new line can still say that an open item holds the defect.** Settled: `pr_outside.worded` leaves the stale `open` out of that line (`filing_asks.again_of`, `filing_plan.place`). Settled by the two, not checked by the review.
5. **Nobody runs the replay rows the base already passes.** Settled: "The replay" (`agents/lem-tester.md`, rule 1). Settled by the two, not checked by the review.
6. **The merge prompt flags any earlier decision, and an old item as a missing entry.** Settled: only a decision the item goes against, and only an item whose `rule` names a record (`merge_facts.facts_of`, `merge_artifacts.raised_of`). Settled by the two, not checked by the review.
7. **The help of `--again` promises an item that is not written.** Settled: `src/lem/cli/land/file.py`, `COMMAND`, is in task 1. Settled by the two, not checked by the review.

- Mechanisms a repair added: none. The reviewer called each repair "at the cause".
- Raised, not argued: none.
- Refused as unpriced: a condition that ends a carried merge read when an item Jev raised came after it (question 2).
- Changed in the plan (c7833f48e): the rules' places (3, 4, 7); task 1 (4, 5, 7); task 2 (3, 6); the section "The replay" (5); two decisions (2, 4).

## The replay

A test of the suite proves only what fails on the base, so the rows of the ask that pass there too, and each repeat, get a replay. Task 1's builder writes one script in `proof/` of the task directory, outside git, with its expected table taken from the ask, and runs it on the base commit and on its last commit. It reads copies of the saved records, asks Jev nothing and holds each saved score fixed. Its rows:

- the 15 uncited rows of "Test rows" in the ask, each repeat in its later round too: an item on the base; on the branch `seen`, the new reason and the saved score, with no write;
- r3.2 of PR #487 with its citation at 0.92: one `worth: later` write that keeps the line, none for the same run in round 4, and none for a second run of `file`, on both commits;
- a citation with no record, and one with no entry: `seen`, as an uncited row;
- the six paths of criterion 5 (0.32, Jev off, no answer, over, held by an open item, an `under:` line of the notes): the same result on both commits.

The builder's report gives both outputs whole. The lead checks that each row of the ask is in them before task 2 starts, and the review reads them as a claim.

## The merge agent's proof

After task 2, the lead starts one fresh merge agent for each of the two rows of "Merge review" in the ask, on its disposable brief, and keeps each answer whole in `proof/`. Row one cites an entry that the record lacks. Row two is finding r1.1 of `each-tab-opens-with-an-overview` with its citation, and the owner's `worth: no` of `b09812d8d`; that item is not open in the disposable backlog, or the finding would be filed as `same`. The folder `ask/` of the cited task is gone, so its entry is read in that task's `task.json`. Each saved score is held fixed, so no text goes to Jev. This is a proof of criterion 4, not a measurement.

## Decisions

- **The `Real use:` line stays in the run**, so Jev reads it, the item keeps it and `alike.key_of` digests it. The review carries a repeated run word for word, and `items.holds` and `filing_marks.alike` compare the whole run. A defect uncited in round 1 and cited in round 2 gets a new key; round 1 filed nothing, so no item doubles.
- **The reason is derived, not saved.** A seen place with a saved score at the bar or more exists only when no citation was there, so the record needs no new key and the release before still reads it.
- **`lem land file --again` follows the new rule.** An uncited item raised before this change that left the branch is not written again; its finding becomes seen, with the reason. The request says that a pending finding without a citation takes the same path as a new one.

- **A carried merge review keeps its rule: one exception to criterion 4** (decision 11, by the personas). When Lem carries the merge agent's read over a resolved conflict of a request that is not careful (`resolution.tip_carries`), or over the covered repair of a red run of the server's at the front of the merge line (`proposal_carry.stop_read`), no brief is written. So no merge agent opens the citation of an item that Jev raised after that read; only the reviewer that cited it did. The same holds today for an `over` item filed there. A fresh read would hold up a merge the owner approved, and its report would not stop that merge (`merge.lined`, `merging.proposed_wait`). Of 95 carried reads in this repository's 378 task records (90 say `call`, 5 say `merge`), one had a review between the read and its carry, and that review named no defect outside the change (counted from the `task.json` files, 2026-12-22). No code of the carry changes. `docs/pull-request.md` says the exception (task 3).
- **A line under 0.7 keeps its words.** When the open item of such a defect left, its line still says "an open item holds it", on the base too. Criterion 5 keeps that path as it is: task 1's builder lists it in its report as a defect outside the task.

## Not verified

- A fresh Jev score of a run with a citation: the replays hold the saved scores fixed, as the ask says.
- How often a reviewer finds a record: only real tasks can show it.

## The bar

- tests/unit/landing/test_repair_lists.py: 1 test removed, its two messages are the rows prose-with-no-block and bare-subject of test_a_message_gives_each_block_of_rule_c_in_its_order now, so no check is lost; it frees the slot of the new test

Status: built in 05fe18e72 (tests first), b6db08eb0 (task 1), f4035b8dc (task 2), 800b5f2fc (the table of the repair blocks), faf359545 and cf559917b (task 3). The two merge reads flagged the missing entry and the owner's `worth: no`. Repaired after review 1 in c1f7c2b7f, 8741462b2, fcaed3e24 and 4583e69e2, and after review 2 in 18395fc9f. Decisions 11 to 15 came after the criteria: the carried merge review, where the merge agent looks for an earlier decision, the strict form of the line, and a defect that one round calls under the bar and another over it (14, whose part on a score under 0.7 decision 15 replaced).
