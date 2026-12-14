# The end of the feature periodic-review-one-message

careful: yes, because the owner called the task careful (2026-12-13), and his keep or drop read from an Inbox reply writes his decision.

The three parts landed in `feature/periodic-review-one-message`: `repository-review-one-message`, `review-picks-keep-or-drop` and `scan-review-in-lem-home`. The branch took in `main` at 4d3400cc1 by the merge ec5ac8756, whose landing checks passed (collected 2133, passed 2133). This plan is the end's own. The plan of the whole, `docs/plans/2026-12-13-periodic-review-one-message.md`, is the parts' map, and the end builds none of its tasks again.

## Acceptance criteria

Size: full, because the records of the night, the retro and the scan change form over two releases, a new reader takes his picks from the Inbox, and the scan's message moves, in three parts.

### repository-review-one-message: each repository gets one review with at most 5 questions

1. A night, a retro or a scan writes its record as a markdown file for agents, and the review's Inbox message links to that file: the retro of lem on 2026-12-14 writes its record, and lem's review message links to it.
   - no test: the told file is a markdown text for agents, and the review's message links it; this reaches no topic. A told file is no task's record: Lem makes it again from the day record, and that record keeps its form (criterion 7's test holds that). The proof is the first retro of lem after the feature lands.
2. A repository has one current review, in one Inbox thread: after a night and a retro of lem on the same day, with no answer of his, lem's thread holds one review that waits, not two messages in two threads.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/flow/test_repository_review.py::test_a_night_and_a_retro_of_one_day_give_one_review_in_one_thread` in `tests/unit/addons/flow/test_repository_review.py`
3. A review asks at most 5 keep-or-drop questions, one for each finding, chosen by harm among the new findings and the open ones; the others stay in the record, unasked.
   1. On Monday lem's review asks 4 findings, and he does not answer.
   2. On Tuesday the night passes 3 more, and the judge reads Monday's 4 again on the code: 1 is fixed.
   3. Tuesday's review asks the 5 most harmful of the 6 open findings, and the sixth is only in the record.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/flow/test_repository_review.py::test_the_review_asks_the_5_most_harmful_open_findings_and_the_sixth_stays_unasked` in `tests/unit/addons/flow/test_repository_review.py`
4. A run whose chosen questions are the same as those of the review he has sends nothing; a run that changes the choice sends one new review, which replaces the old one, and the old one's questions read "Replaced by the review of DATE": on Wednesday the night passes nothing new and the 5 stay the same, so no message comes.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/flow/test_repository_review.py::test_a_new_choice_replaces_the_review_and_the_same_choice_sends_nothing` in `tests/unit/addons/flow/test_repository_review.py`
5. When the judge leaves no finding open, Lem sends no question and withdraws the open questions of the review; a retro still sends its count of builder decisions: the retro of 2026-12-15 counts 7 builder decisions and passes nothing, so he gets one message with the count and no question.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/flow/test_repository_review.py::test_with_no_finding_open_the_count_goes_and_withdraws_the_review_s_questions` in `tests/unit/addons/flow/test_repository_review.py`
6. The run's agent makes the review's explainer with the visual explainer skill, and the review's message carries it: Tuesday's review carries the explainer of Tuesday's run, which names Tuesday's 5 findings.
   - no test: the explainer is a page that the run's agent makes for the owner with the visual explainer skill (`skills/lem/stages/learn.md` step 7, a stage text whose test is a real retro); the tell's check that the page names each chosen finding guards the words of a page, not a decision or a record, so this reaches no topic.
7. The release before this change still reads the records of the night, the retro and the scan that the new release writes: the release before reads a day's record of lem that the new release wrote, with no refusal.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_review_read_by_release.py` in `tests/contract/test_review_read_by_release.py`

### review-picks-keep-or-drop: his keep or drop on each question

8. One reply can answer several questions, and Lem saves each pick once, for the finding and the repository its question names: his reply with Keep on question 1 and Drop on question 3 of lem's review saves Keep for finding 1 and Drop for finding 3 of lem, and a second read of that reply saves nothing more.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/flow/test_review_picks.py` in `tests/unit/addons/flow/test_review_picks.py` and `tests/fakes/plannotator.py`
9. A pick on a question of a review that a newer one replaced counts for its own finding, and for no other.
   1. Monday's review asks finding "the retro sends two messages for one run" as question 2.
   2. Tuesday's review replaces it, and asks that finding as question 4.
   3. His reply to Monday's message picks Keep on question 2.
   4. Lem keeps that finding once, and no other finding.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/flow/test_review_picks.py` in `tests/unit/addons/flow/test_review_picks.py` and `tests/fakes/plannotator.py`
10. Keep writes one reviewer item for that finding alone, and starts no task: his Keep on "the retro sends two messages for one run" writes one item on lem's Backlog, which he starts from its Backlog card when he chooses.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/flow/test_review_keep.py` in `tests/unit/addons/flow/test_review_keep.py`
11. Drop records his no, and Lem never asks about that finding again, even when a later run finds it again: he drops "the night names a file that no longer exists"; Friday's night finds it again, and no question comes for it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/flow/test_review_keep.py` in `tests/unit/addons/flow/test_review_keep.py`
12. No answer writes nothing, and the board's Backlog shows no item for a finding before his Keep: the night passes 3 findings, he answers nothing for two days, and lem's Backlog has no new item.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/flow/test_review_picks.py` in `tests/unit/addons/flow/test_review_picks.py` and `tests/fakes/plannotator.py`

### scan-review-in-lem-home: the scan's review in Lem's home folder

13. The scan's findings get one review of their own in the Inbox project of Lem's home folder, by the rules of criteria 2 to 6, on every Mac, also on one with no lem repository: Joe has Lem and the repositories shop and blog; the scan finds a cause in both, and his Inbox shows the scan's review under Lem's home folder.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/scan/test_home_review.py` in `tests/unit/scan/test_home_review.py` and `tests/unit/scan/world.py` and `tests/fakes/plannotator.py` and `tests/fakes/inbox.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/flow/test_repository_review.py` in `tests/unit/addons/flow/test_repository_review.py`
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_review_read_by_release.py` in `tests/contract/test_review_read_by_release.py` and `tests/unit/scan/world.py`
14. A Keep on a scan's finding writes the item in the repository that owns its cause: Joe keeps the scan's finding whose cause is in shop, and the item goes to shop's Backlog.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/scan/test_home_picks.py` in `tests/unit/scan/test_home_picks.py` and `tests/fakes/plannotator.py`

## How it works

```mermaid
flowchart TD
  A["A night, a retro or a scan ends"] --> B["The judge reads the new findings and the open ones on the code"]
  B --> C{"Any finding open after the judge?"}
  C -->|"no"| D["Open questions are withdrawn; a retro still sends its count"]
  C -->|"yes"| E["The 5 most harmful are chosen"]
  E --> F{"The same 5 as the review he has?"}
  F -->|"yes"| G["Nothing is sent"]
  F -->|"no"| H["One new review replaces the old one"]
  H --> I{"His pick"}
  I -->|"Keep"| J["One reviewer item for that finding"]
  I -->|"Drop"| K["His no is kept, and the finding does not pass again"]
  I -->|"No answer"| L["Nothing is written"]
```

## How it holds the load

The load is 12 runs in 10 days with 146 proposals and 59 passes in Lem's own repository. The parts hold it: a review asks at most 5 questions whatever the count of open findings (criterion 3), and one reply carries at most 5 picks (criterion 8). The end adds no code, so it changes nothing of this.

## Tasks

1. The check of the joined branch, tests first: the tester's run 1 reads the criteria on `feature/periodic-review-one-message` as it is now, after the three parts and the merge of `main` at 4d3400cc1. The approval has no group "The whole feature", so no criterion of the joined parts asks for a new test. The tester writes a test only for a criterion that the joined branch does not do yet, which a part's test cannot show alone; each such test fails on the base. Its report names each test line of a part that fails on the branch, and each criterion with `- no test` that the branch does not do yet. A builder starts only when the report names one, and then builds what it names, code only. Reason for tests first: the parts' code is on the branch, so a red test tells a builder what to make. Criteria: 1 to 14. Files: none expected.

## Decisions

- The end has no group "The whole feature" in its criteria, because the owner's approval of 2026-12-13 holds none. The end's one task is the tester's check of the joined branch, as "The end" of `stages/feature.md` gives it. This rests on `lem criteria approved periodic-review-one-message`.
- The merge of `main` at 4d3400cc1 (the task under-bar-defects-get-no-file) took away the `worth: no` item of a refuted proposal. With the feature, no verdict writes an item now: a pass waits for his Keep (criterion 10), and a refuted proposal gets none. The judgment keeps an empty `items` key, so the release before still reads it (criterion 7). This rests on the conflict builder's report of the sync of 2026-12-14 and on the landing checks of ec5ac8756.
- No plan talk for the end: the plan of the whole had its talk (`talk` in the task's record, 2026-12-13), and the end adds one check and no design.

## Not verified

- Criteria 1 and 6 have no test. Their proof is the first night, retro and scan after the feature lands on `main`.
- The changed docs pages on the built site at the phone, tablet and desktop widths: each part's writer took its own pages. The landing's polish pass of a feature is not run ("The end" of `stages/feature.md`).
