# A guide a bit over 800 words fails no check

careful: no, because the change removes two unit cases that count the words of the docs' guides; no topic of `flow.topics` reaches them, and the lowered bar goes to the owner under "The bar".

## Acceptance criteria

Size: full, because the change removes two unit cases, a lowered bar that the owner reads at the pull request.

1. The length of a guide of `docs/` fails no check: `docs/board.md` has 799 words, a change adds one sentence of 12 words to it, and the landing's checks pass with the page at 811 words.
   - no test: the change removes `test_each_guide_and_the_overview_aim_at_under_800_words`, the one case that failed a guide by its length; a test of an absent check proves no more than the diff, and the landing's run of every level holds it.
2. No check asks for a backlog item that lists a guide over 800 words: with `docs/board.md` at 811 words and no item that names it, the landing's checks pass.
   - no test: the change removes `test_the_backlog_lists_guides_over_the_aim_with_their_source_word_counts`, the one case that asked for such an item; the landing's run of every level holds it.

## Today and after

**Today**

1. `docs/board.md` has 799 words (`len(text.split())`, the count of `test_repairs.py`).
2. A task adds one sentence of 12 words to it: 811 words.
3. `test_each_guide_and_the_overview_aim_at_under_800_words` fails when the prose count
   reaches 800, and
   `test_the_backlog_lists_guides_over_the_aim_with_their_source_word_counts` fails when the
   source count reaches 800 and no item `docs/backlog/five-guides-run-past-the-800-word-aim.md`
   lists the page with its count.
4. The landing stops, a builder cuts the page or writes the item, and the checks run again.

**After**

1. The same page at 811 words.
2. The landing's checks pass.
3. The aim of 800 words stays a sentence in `AGENTS.md` ("an aim of under 800 words") and in the
   owner's ruling in `docs/rulings/rulings.md`, for the writer and the review to judge.

## Tasks

1. Remove the two cases and what only they use. Serves criteria 1 and 2.
   - `tests/unit/guides/test_guides.py`: remove
     `test_each_guide_and_the_overview_aim_at_under_800_words` and the constant `WORDS` with its
     comment; the module docstring's "short" goes, since no case holds it any more. Keep `words`
     and `prose`: the sentence-length case and others use them.
   - `tests/unit/guides/test_repairs.py`: remove
     `test_the_backlog_lists_guides_over_the_aim_with_their_source_word_counts`, and `GUIDES` and
     `WORDS` from its import when nothing else there uses them.
   - Search `tests/`, `docs/` (but `docs/plans/`) and `AGENTS.md` for each other place that names
     the two cases or says that a check holds the 800-word aim, and correct it. The ledger
     (`tests/ledger/`) stays as it is: see the decisions.
   - Run `.venv/bin/python -I -B tests --level unit tests/unit/guides` and
     `.venv/bin/python -I -B tests --level unit tests/ledger`.

## Decisions

- **No ceiling stays.** The owner wrote "800 is desired size but not hard limit!" (2026-11-30),
  and his ruling of 2026-11-22 says "The 800 is no hard rule: 'We are not the army here'". A
  higher fixed ceiling (for example 1,200 words) would still be a hard limit, and the rulings say
  "Lem is a companion, not a gate". The other reading, a check only far over the aim, goes beside
  the criteria for the owner's yes.
- **The ledger stays as the record of the rebuild.** `tests/ledger/fates/guides.tsv` names
  `test_each_guide_and_the_overview_aim_at_under_800_words` as the proof of four rows. The fates
  record what the rebuild's steps proved; `check.py` reads them only with a results file given by
  hand, and no level runs it on the real fates. Proofs of other removed cases stay there already
  (`unit.settings.test_load.test_the_teams_file_holds_21_keys` names no case of today's
  `tests/unit/settings/test_load.py`).
- **The words of the aim stay.** `AGENTS.md` and `docs/rulings/rulings.md` already say "aims at".
- **The backlog item goes with the task.**
  `docs/backlog/the-guide-of-the-board-is-one-word-under-the-aim-of-800.md` describes the gate
  this task removes; the landing removes it.

## What it will not verify

- No case adds a sentence to `docs/board.md` to prove criterion 1: a test that the two removed
  cases are absent proves nothing more than the diff. The landing's run of every level with the
  pages as they are, and the removed cases, hold both criteria.

## The bar

- tests/unit/guides/test_guides.py: `test_each_guide_and_the_overview_aim_at_under_800_words` is removed on the owner's word "800 is desired size but not hard limit!" (2026-11-30).
- tests/unit/guides/test_repairs.py: `test_the_backlog_lists_guides_over_the_aim_with_their_source_word_counts` is removed for the same word: with no limit, no item has to list a long guide.
