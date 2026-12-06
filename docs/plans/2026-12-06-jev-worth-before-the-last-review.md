# Jev reads an item before the review that covers it, never after

careful: yes, because the change moves where Jev's worth bar meets the items a branch adds and
what the review covers, which reaches the owner's topic "A pull request says green when it should
not: a check failed, a review found a must-fix, an acceptance criterion changed, or the bar went
lower".

## Acceptance criteria

Size: full, because the ask holds two rules in two steps of the landing (`lem land file` and the review's read) and the stage text that tells the session what to do after Jev's read.

1. An item that `lem land file` writes under the bar, and that Jev reads as over the bar, is written `worth: later` in the one commit of `lem land file`, and the review still covers the tip.
   1. Task serve-log-notes-problem-once has its second review on its tip, with no must-fix.
   2. The review calls two defects outside the change under the bar.
   3. `lem land file` asks Jev about each: Jev gives 0.77 and 0.70, over the bar of 0.7.
   4. The one commit of `lem land file` holds both items with `worth: later`.
   5. `propose` asks Jev nothing about the two items, refuses nothing, and the pull request says green.
   - test: `.venv/bin/python -I -B tests --level journeys "tests/journeys/landing/test_review.py::test_file_asks_jev_before_its_one_commit_and_the_review_still_covers_the_tip"` in `tests/journeys/landing/test_review.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_filing_jev.py::test_an_item_jev_reads_over_the_bar_is_written_worth_later_in_file_s_commit` in `tests/unit/landing/test_filing_jev.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_filing_jev.py::test_a_file_cut_off_after_its_read_asks_jev_nothing_when_it_runs_again` in `tests/unit/landing/test_filing_jev.py`
2. An item that `lem land file` writes under the bar, and that Jev reads under it, keeps `worth: no` with its `Decided against:` line, and Jev is asked about it once: the item with Jev's 0.30 is written `worth: no`, and its line in the pull request ends with "Jev: 0.30" with no second call to Jev at `propose`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_filing_jev.py::test_an_item_jev_reads_under_the_bar_keeps_worth_no_and_propose_asks_nothing_more` in `tests/unit/landing/test_filing_jev.py`
   - test: `.venv/bin/python -I -B tests --level journeys "tests/journeys/landing/test_review.py::test_file_asks_jev_before_its_one_commit_and_the_review_still_covers_the_tip"` in `tests/journeys/landing/test_review.py`
3. When Jev is not asked at `lem land file` (no key, off in the settings, no answer), the item keeps the review's `worth: no`, and its line in the pull request says why Jev was not asked, as today.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_filing_jev.py::test_with_jev_not_asked_an_item_keeps_worth_no_and_its_line_says_why` in `tests/unit/landing/test_filing_jev.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_filing_jev.py::test_a_team_that_sends_no_finding_to_jev_keeps_worth_no_and_says_so` in `tests/unit/landing/test_filing_jev.py`
4. An item a builder filed with `worth: no` before the review, and that Jev reads as over the bar, is named before the review reads the tip, so that its change of `worth` is a commit the review reads.
   1. The polish pass files an item with `worth: no` in a commit of its own.
   2. `lem land read` asks Jev about it before it names the review that is due: Jev gives 0.81.
   3. `lem land read` refuses once (`jev-over`) and names the item with its score.
   4. A builder makes the item `worth: later` in a commit, the checks run on the new tip, and the review reads that tip.
   5. `propose` asks Jev nothing about the item, and the pull request is green when nothing else stops it.
   - test: `.venv/bin/python -I -B tests --level journeys "tests/journeys/landing/test_review.py::test_the_read_asks_jev_about_a_builder_s_item_before_the_review_reads_the_tip"` in `tests/journeys/landing/test_review.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_jev_stops.py::test_the_read_stops_an_item_over_the_bar_until_it_gives_its_reason` in `tests/unit/landing/test_jev_stops.py`, `tests/unit/landing/test_filing_jev.py`, `tests/unit/landing/test_propose_unasked_item.py`
5. No step of the landing tells the session to change an item's `worth` in a commit after the last review: `stages/land.md` and the refusal of `propose` no longer say "becomes `worth: later` in a commit of its own" after a `jev-over` of `propose`, and a `jev-over` of `propose` asks for a change of the notes, which is no commit.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_propose_unasked_item.py::test_propose_stops_an_item_no_step_asked_about_once_and_names_no_commit` in `tests/unit/landing/test_propose_unasked_item.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_propose.py::test_a_jev_refusal_names_every_score_and_the_existing_decision_options` in `tests/unit/landing/test_propose.py`

## How it works

Jev reads each item the branch adds with `worth: no` once, before a review reads it or in the
commit that writes it. Only a line of the notes is left for `propose` to ask about, and its
change is no commit.

```mermaid
flowchart TD
  A["A defect outside the change is called under the bar"] --> B{"Who files it?"}
  B -->|"a builder, before the review"| C["The review's read asks Jev"]
  B -->|"lem land file, after the review"| D["lem land file asks Jev before its one commit"]
  B -->|"a line of the notes"| E["propose asks Jev"]
  C -->|"over the bar"| F["The read refuses once, a builder changes the worth, the review reads it"]
  C -->|"under the bar"| G["The item keeps worth no"]
  D -->|"over the bar"| H["The item is written worth later in that commit"]
  D -->|"under the bar"| G
  E -->|"over the bar"| I["propose refuses once, the session changes the notes, no commit"]
  F --> J["The review covers the tip"]
  G --> J
  H --> J
  I --> J
```

## Tasks

1. **`lem land file` asks Jev before its one commit** (criteria 1, 2, 3). In
   `src/lem/app/landing/filing.py` `act`, between `filing.decide` and
   `filing_commits.committed`, ask Jev's `over_bar` once about each `Write` whose worth is `no`,
   through the same `ask` as `propose` (`src/lem/app/landing/propose_jev.py`) and the same send
   rule (`judge_same.sends`). At a score of `propose_jev.OVER_AT` or more, the item and its `Filed`
   place say `worth: later` (`src/lem/model/landing/filing_place.py`, `item_names.Written`/`body`:
   find what a `worth: later` item holds in place of the `Decided against:` line, and keep the
   review's reason where the item format of rule 6 of `agents/lem-builder.md` puts it). Jev reads
   the item in its `worth: no` form, the text `filing.decide` gives, and each read is kept in the
   landing's record (`jev_reads.kept_all`) under the key of that form
   (`model/landing/propose_jev.item_asked` of the item as `items.read` reads that text,
   `alike.key_of`), never under the key of the `worth: later` text it may become: `items.read`
   leaves the `Decided against:` line out of the key, and a reason kept as a paragraph of a
   `worth: later` item would key otherwise (plan talk, question 2). So a run cut off after a read
   and before the commit, whose `filing.decide` gives the `worth: no` text again, finds the read
   and does not ask again; and `propose`, which asks only about the items that stay `worth: no`,
   finds the read of each of them under the same key: a test asserts one call of the fake judge
   across `file` and `propose`, and one call across a `file` cut off after its read and the
   `file` that runs again. Save each read before the next call, as `propose_jev.gathered` does. The commit stays one for each review
   round, and `items_after` keeps holding exactly the paths written. Tests: unit cases in
   `tests/unit/landing/` for the three criteria (over gives `worth: later`, under keeps
   `worth: no` and its read, not asked keeps `worth: no` with the read's `not_asked`), and one
   journey in `tests/journeys/landing/test_review.py` or `test_propose.py` for criterion 1, from
   a review that covers the tip, through `file`, then `lem land next SLUG`, which names
   `propose` because the checks and the review still cover the tip by the item chain
   (`checks.holds` and `review_cover.covers` take `items_after`, so a run of `checks` there is
   refused as `not-due`; plan talk, question 3), then `propose`, to a pull request text whose
   first line says green. Run the unit tests of the files changed and of their direct
   callers, and that journey.
2. **The review's read asks Jev about the items a builder filed** (criterion 4). Where
   `lem land read SLUG` names the review that is due (`src/lem/app/landing/review.py` and
   `review_brief.py`), before it publishes the brief: ask Jev once about each item the branch adds
   with `worth: no` (the same facts `propose` takes as `facts.under`), with the same reads, cache
   and `blocked` rule as `propose` (`app/landing/propose_jev.read` and
   `model/landing/propose_jev`); a read Jev scores at the bar or more refuses once with
   `jev-over` and names the item and its score, and its fix says to change the item's `worth` in
   a commit, or keep `worth: no` with its `Decided against:` line, then run the checks and the
   read again. A second read of the same item does not ask Jev again and does not refuse when the
   item gives its reason (`propose_jev.blocked`). Share the code with `propose` rather than copy
   it. `propose` then asks Jev about no item a read already asked about.

   **An item with no read on record at `propose`** (plan talk, question 1): an item the branch
   adds with `worth: no` that neither `file` nor a read asked Jev about. It comes from a task
   whose review passed before the update to this release (the read is no longer due on that
   tip: `review.holds`, `step.allowed`), and from an item a builder committed while no review was
   due (after the second round, `review_cover.gone_on`). `propose` asks Jev about it once, as
   today, and at a score of `propose_jev.OVER_AT` or more refuses once (`jev-over`), naming the
   item and its score, with a fix that names no commit: look at the item again, and run the
   step again. The next run asks Jev nothing about it and passes, with or without a
   `Decided against:` line, which rule 6 makes optional: at `propose`, an item's refused read no
   longer stops it again for want of a reason (`propose_jev.blocked`), while the read of Task 2
   keeps that rule before the review. The item's line in the pull request ends with Jev's score,
   which the merge agent reads, and the request is green when nothing else stops it. A notes line
   keeps its refusal at `propose` (criterion 5). No new not-green reason and no new key of a
   record. This is the ladder's pick of the plan talk's question 1 (decision 3 of the record, by
   the gate). Tests: unit cases of such an item at 0.81 with no `Decided against:` line (one
   refusal, whose fix names no commit, then a pass with "Jev: 0.81" on its line) and at 0.30 (no
   refusal, its line ends with "Jev: 0.30").

   Tests: unit cases for the read's refusal and its second run, and the existing `jev-over` cases in
   `tests/journeys/landing/test_propose.py` and `test_review.py` brought to the new place of the
   item's refusal (an item filed before the review is refused at the read, a notes line still at
   `propose`). Run the unit tests of the files changed and of their direct callers, and the
   journeys of `tests/journeys/landing/` that name `jev-over`.
3. **The texts** (criterion 5). `skills/lem/stages/land.md`: step 5 says that the read may refuse
   once with `jev-over` for an item a builder filed, and what a builder does then, before the
   review; the `lem land file` part says that `file` asks Jev before its commit and writes the
   worth that the answer gives; step 6 drops "becomes `worth: later` in a commit of its own, and
   `checks` runs before the step again", and says that a `jev-over` of `propose` names a line of
   the notes, whose change is in the notes, and that an item no earlier step asked Jev about
   stops the step once, over the bar, and passes the next run with its score on its line (Task 2,
   question 1). `src/lem/model/landing/propose_jev.py`: the module
   docstring and the fix of `refused` no longer tell the session to make a commit for an item.
   `skills/lem/prompts/landing.md` and `skills/lem/prompts/small.md` where they speak of Jev's
   read of an item under the bar. `docs/pull-request.md` ("A second look by Jev") and
   `docs/settings.md` (`[jev]`, "Before a pull request, Lem asks"): when Jev reads an item. Remove
   `docs/backlog/the-worth-commit-of-the-jev-step-after-the-last-review-makes-the-request-not-green.md`
   in the same branch, and run `tests/unit/guides/` and `.venv/bin/zensical build --clean`.

## Plan talk

**Who argued the plan.** The reviewer: Codex, `gpt-6.2-sol` at `high` (its pane's status line:
"GPT 6.2 Sol high"), the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`, a family other than
the defender's. The defender: Claude Code, Opus 5.5 at `high` (its pane's status line). Five turns,
in `talk-turns.md` of the task directory; the bound is 14.

**The list**, as the reviewer gave it, and how each question ended:

1. *What `propose` does with an item no step asked Jev about* (Tasks 2 and 3;
   `model/landing/review.py::holds`, `app/landing/step.py::allowed`,
   `model/landing/propose_jev.py::blocked`). The read is not due on a tip a review covers, so an
   item of a task whose review passed before this release reaches `propose` unasked; rule 6 makes
   `Decided against:` optional, so `blocked` would stop it on every run, and a fix that names a
   commit goes against criterion 5. **A design choice**, open for `stages/plan.md`, step 5:
   - *A, the plan as it stands* (repair `7ae92bdc6`): `propose` asks once, refuses nothing for a
     late item, ends its line with the score, and over the bar the request is not green (`jev-late`).
     Its cite: criterion 5 for "no refusal". The reviewer: "holds, layer over" Task 2's decision
     that `jev-over` at `propose` is for notes only; the not-green part has no cite, since the
     topic's "the bar went lower" is the checks' bar (`model/landing/bar.py::reasons`,
     `docs/rulings/history.md`, line 56), and today `blocked` lets an item with its reason go green
     after one refusal. Two issues of A's text: `propose.decide` sets green and who merges before
     `propose_marks.marked` has the score (`app/landing/propose.py::written`); and nothing clears a
     saved `jev-late` read once a later review covers the item made `worth: later`
     (`green.found` and `merge_approval_keys.now` get no `facts.under`).
   - *B, the smaller option*: a late item gets today's one refusal of `blocked`, with a fix that
     names no commit, and passes the next run with its score on its line, with or without a
     `Decided against:` line; green when nothing else stops it. Its cite: today's
     `propose_jev.blocked` (an item with its reason goes green after one refusal) and criterion 5.
   - *The ladder's pick: B*, by the gate (decision 3 of the record, verdict cheap: no ruling
     answers it; B adds no not-green kind and no record key, and a later task can add the reason).
     Task 2, Task 3 and the Decisions now hold B.
2. *Which key lets `file` find a read after a run cut off* (Task 1; `model/landing/items.py::read`,
   `model/landing/propose_jev.py::item_asked`, `app/landing/propose_jev.py::gathered`).
   **Settled**, repair `f7c48b447`: the read is keyed by the item's `worth: no` form, the text
   `filing.decide` gives; `items.read` leaves `Decided against:` out of the key. Settled by the
   two, not checked by the review.
3. *Whether the journey of criterion 1 runs `checks` after `file`* (Task 1;
   `model/landing/checks.py::holds`, `app/landing/step.py::allowed`). **Settled**, repair
   `e912756fb`: the checks and the review cover the tip by the item chain, so the journey asks
   `lem land next` for `propose` and runs no `checks`. Settled by the two, not checked by the
   review.

**Mechanisms a repair added.** The not-green reason `jev-late` (question 1, `7ae92bdc6`), which
sits on Task 2's decision that `propose` asks about no item a read asked about (criteria 4 and
5). The reviewer's word: holds, a layer over that decision; its own not-green rule has no cite.
The ladder took B, so it left the plan.

**Raised, not argued:** none. **Refused as unpriced:** none.

**What changed in the plan.** Task 1: the key of a read (question 2) and the journey's steps
(question 3). Task 2: the paragraph "An item with no read on record at `propose`" (question 1,
as the ladder's pick B). Task 3: the stage's line on such an item (question 1). Decisions: the
line on an item no earlier step asked Jev about (question 1).

## Decisions

- **The review's read asks about a builder's items too (criterion 4), beyond the ask's words.**
  The ask names `lem land file`. The same defect comes from an item the polish pass or a builder
  filed with `worth: no` before the review: `propose` asks Jev about it after the last review, and
  the stage told the session to change it in a commit after that review. Without criterion 4,
  criterion 5 cannot hold: the stage would still need a commit after the review for that item.
  Taken by the lead; the plan talk argues it.
- **The other fix is out of scope**: coverage that accepts a `worth` edit after the review, and
  the item
  `a-run-of-the-checks-on-the-tip-file-made-drops-the-items-after-the-review-so-the-review-no-longer-covers-it.md`
  it needs (decision 1 of the record).
- **An item no earlier step asked Jev about stops `propose` once, and passes the next run with
  its score on its line** (plan talk, question 1; decision 3 of the record, by the gate, verdict
  cheap). Its input: an item with no read on record at `propose`, from a task whose review passed
  before this release, or an item committed after the second round. Without it, `propose`
  refuses such an item with no `Decided against:` line on every run, or the stage tells a commit
  after the last review (against criterion 5). It widens today's `propose_jev.blocked`, under
  which an item that gives its reason passes after one refusal, to an item that gives none,
  which rule 6 allows (`docs/rulings/rulings.md`, "The review, the pull request and the merge").
  The plan talk's option A, a not-green reason `jev-late`, was not taken: its not-green rule had
  no cite, since the topic's "the bar went lower" is the checks' bar.
- **The bar stays at 0.7** (`propose_jev.OVER_AT`), with its source: the same number at `file`, at
  the read and at `propose`.

## What it will not verify

- Jev's real scores: the tests use a fake judge, as the existing `jev-over` cases do. No call
  goes to the model provider.
