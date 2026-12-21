# Explain a backlog item that Jev raised in the merge brief

careful: yes. The merge agent reads this brief before it merges or calls the owner, so a wrong fact in it reaches the topic "The landing lets through a change that should not land: one the checks or the review did not pass, one a person should merge, or one aimed at a protected branch."

## Acceptance criteria

Size: full, because the change is careful: it adds a fact to what the merge agent reads before it merges; the code is one function and its place in the brief.

1. When the review called a defect too small to file and Jev still filed it as a `worth: later` backlog item on the branch because it scored the defect 0.7 or more, the merge agent's brief gives beside that item's path the finding's id, place and title, that score as the landing's record saved it, and the rule that filed it, as Lem's filing applies it in every repository: a finding the review called too small to file that Jev scores at 0.7 or more is written as a `worth: later` item, and nothing else about it: the merge agent still judges the defect and any later decision of the owner on their merits.
   1. Review 1 of task say-what-lem-knows calls finding r1.1 too small to file.
   2. `lem land file` asks Jev about r1.1, and Jev answers 0.89.
   3. Lem writes the item of r1.1 with `worth: later` and commits it on the branch.
   4. The merge agent's brief lists that item's path among the items the branch adds, and beside it gives r1.1 with its place and title, the score 0.89 and the rule of 0.7 or more.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_merge_facts.py` in `tests/unit/landing/test_merge_facts.py`
2. The score the brief gives is the one Jev gave this finding against the bar, never a score of another finding, and never a score Jev gave when it compared this finding with a similar item to find a duplicate: finding r1.1 that Jev read at 0.89 against the bar, and at 0.93 against the similar item `docs/backlog/a-kept-finding-comes-back.md`, shows 0.89.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_merge_facts.py` in `tests/unit/landing/test_merge_facts.py`
3. Every other item on the branch (one a builder or the review filed directly as `worth: later`, one with no saved score from Jev, or one Jev scored under 0.7 that someone filed anyway) shows in the brief by its path alone, as before, and a branch that adds no item shows nothing new.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_merge_facts.py` in `tests/unit/landing/test_merge_facts.py`
4. Lem writes the merge agent's note about a backlog item only from facts it already saved for this pull request and from the branch's latest commit, so it asks no model, starts no agent, adds no wait and saves no new field, and the pull request's green or not-green answer, the reasons for it and who may merge it stay the same.
   - no test: loud in the diff: a call of the judge, an agent, a wait or a new key of a record shows in the change, which the review reads; the brief's `green`, `not_green` and `owner_merges` keep their code, which the suite holds.

## How it works

```mermaid
flowchart TD
  A["an item the proposed tip adds"] --> B{"a place of the record files a finding at this path as an item, worth: later?"}
  B -- "no" --> P["listed by its path, as today"]
  B -- "yes" --> C{"the review called that finding under the bar?"}
  C -- "no" --> P
  C -- "yes" --> D{"a read of Jev against the bar (no item path) under the finding's key, with a score of 0.7 or more?"}
  D -- "no" --> P
  D -- "yes" --> E["listed by its path, and explained: the finding, the saved score, the rule of 0.7"]
```

## Rules and their places

**An item is explained as raised by Jev only when the record shows all three: its place (`Filed`, disposition `item`, `worth: later`) at the item's path, the review's finding of that id with `against: under`, and a read of Jev under that finding's key (`alike.key_of` of `filing_place.defect_of`) with no `path` and a score at or over `propose_jev.OVER_AT`.**

The search: `OVER_AT`, `JevRead`, `worth="later"`, "raised" and `filed=` in `src/lem/app/landing` and `src/lem/model/landing`, one layer down to the records (`records/landing/review.py`: `Filed`, `JevRead`, `Finding`) and one up to the brief's reader (`merge_brief.text_of`, which writes `Facts` as JSON). Its places, all owned by task 1:

- `facts_of` of `src/lem/app/landing/merge_facts.py`: the brief's facts, where the new key goes beside `filed`, which stays as it is.
- `merge_artifacts.items_of`: the paths of the items the tip adds, which the new key reads and does not change.
- `filing_jev.raised` and `filing_jev.over` of `src/lem/model/landing/filing_jev.py`: the rule that writes such an item, whose threshold the new fact reads (`propose_jev.OVER_AT`), and never a number of its own.

## The decisions of the plan

- The new fact is a key of its own beside `filed` (`filed` keeps its paths), so that a reader of the brief of today reads the same list, and only an item the rule names gets more words. The brief is no record: no form of a record changes, and the two-release rule is not reached.
- The rule's words in the brief are the rule of `filing_jev.over` as the code applies it (a score at or over `propose_jev.OVER_AT`, read from that constant, raises the planned `worth: no` item to `worth: later`), with the saved score beside it, so that the merge agent reads why the item exists, not a judgment of the defect. The brief runs in every repository, and another project can keep its rulings elsewhere or have no such bullet, so the brief names no rulings file and no owner. In this repository the rule is also the owner's ruling "Jev still raises one over the bar to a `worth: later` item" (`docs/rulings/rulings.md`, "The review, the pull request and the merge"); only this plan says so (Astra's maintainer review note of 2026-12-21).
- `merge.md` gets no sentence: the fact carries its own rule, and the agent's text already says to check the disposition of each finding against the project's rule.
- The finding is the one of the newest review that holds its id, as `Filed.finding` names it.

## What it will not verify

- A real merge agent's read of the new fact: the ask adds no agent, and the brief's JSON is the evidence.

## Tasks

1. The merge agent's brief explains each item that Jev raised: a function beside `items_of` (in `src/lem/app/landing/merge_artifacts.py` or a module of its own, where the gates let it live) that reads the record and the paths `items_of` gives and returns each raised item with its path, the finding's id, place and title, the saved score and the rule's words, and a key of `Facts` in `src/lem/app/landing/merge_facts.py` that holds them; each docstring says so. Serves criteria 1, 2, 3 and 4. Files: `src/lem/app/landing/merge_facts.py`, `src/lem/app/landing/merge_artifacts.py` or the new module. Check: a script in the task directory builds a disposable record and prints the new key of the brief's facts for the raised item of r1.1 (0.89 against the bar, key as `alike.key_of` gives it), the same item with a comparison read of 0.93 against a similar item's path, an item filed directly as `worth: later`, an item whose finding has no score on record, an item Jev read at 0.5, and a task with no items, at the base and at the tip; for the task with no items it also prints the brief's text as `merge_brief.text_of` renders it, so that the JSON the merge agent reads shows no new fact. Run `tests/unit/landing/test_merge_facts.py` and the unit files of `merge_artifacts`. Tests after: the function's shape decides where its table test goes. The tester then writes one table test in `tests/unit/landing/test_merge_facts.py`, one row each for the raised item of r1.1 (criterion 1), the same item with a comparison read against a similar item (criterion 2), and an item filed directly, an item with no saved score, an item Jev read at 0.5 and a task with no items, the last read in the brief's rendered JSON (criterion 3).
