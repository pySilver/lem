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
   - no test: compared the brief as `merge_brief.text_of` renders it for an item filed directly as `worth: later`, an item whose finding has no saved score (no read, or a read Jev was not asked for), an item Jev read at 0.5 and a task with no items, the same at the base 621bfd04a and at the tip 012e758c2 (`breaks/criterion-3.compare` of the task directory, its patch `breaks/criterion-3.patch` changes all five), uncovered after merge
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

**One entry for each item path, with each finding that passes this rule beside it, in the order of `Landing.filed`, each with its own score.** Two rounds can name one item: round 2 sees r1.1's defect again as r2.1, `filing_place.itemized` finds the item that holds it and writes nothing, and both places say `item`, `later` at the same path. The record keeps no mark of which place wrote the file (`Filed` has no commit for an item), so the entry names each sighting and the brief's words say why Lem files such a finding, not which finding wrote the file.

**The new key is absent from the brief when no item passes the rule.** `Facts` is a `msgspec.Struct` with no `omit_defaults`, so a default `()` would add an empty array to every brief that `merge_brief.text_of` writes, a task with no items too. The key's default is `msgspec.UNSET` (type `tuple[...] | msgspec.UnsetType`), which msgspec leaves out when it encodes (msgspec 0.22.0 here, checked in the plan talk); `facts_of` gives `UNSET` for an empty result. `omit_defaults` on `Facts` is not the way: it would drop the `null` keys of today's brief (`load`, `stop_answer`, `scope_end`, `moved`).

The search: `OVER_AT`, `JevRead`, `worth="later"`, "raised" and `filed=` in `src/lem/app/landing` and `src/lem/model/landing`, one layer down to the records (`records/landing/review.py`: `Filed`, `JevRead`, `Finding`) and one up to the brief's reader (`merge_brief.text_of`, which writes `Facts` as JSON). The reviewer's search in the plan talk (`JevRead`, `OVER_AT`, `asked_once`, `itemized`, `filed`) found the sources that tell the cases apart: `filing.weighed`, `propose_jev.gathered` (the read against the bar, saved with no path), `jev_reads.comparisons` (the reads with a path) and `filing_place.itemized` (an item that already holds the defect, written by no place of this round). They write the record, and task 1 only reads what they wrote. Its places, all owned by task 1:

- `Facts` and `facts_of` of `src/lem/app/landing/merge_facts.py`: the brief's facts, where the new key `jev_raised` goes beside `filed`, which stays as it is, with the default `msgspec.UNSET`.
- `merge_brief.text_of` of `src/lem/app/landing/merge_brief.py`: it encodes `Facts`, and so writes no `jev_raised` while the key is `UNSET`; its code does not change.
- `merge_artifacts.items_of`: the paths of the items the tip adds, which the new key reads and does not change.
- `filing_jev.raised` and `filing_jev.over` of `src/lem/model/landing/filing_jev.py`: the rule that writes such an item, whose threshold the new fact reads (`propose_jev.OVER_AT`), and never a number of its own.

## The decisions of the plan

- The new fact is a key of its own beside `filed` (`filed` keeps its paths), so that a reader of the brief of today reads the same list, and only an item the rule names gets more words. The brief is no record: no form of a record changes, and the two-release rule is not reached.
- The rule's words in the brief are the rule of `filing_jev.over` as the code applies it (a score at or over `propose_jev.OVER_AT`, read from that constant, raises the planned `worth: no` item to `worth: later`), with the saved score beside it, so that the merge agent reads why the item exists, not a judgment of the defect. The brief runs in every repository, and another project can keep its rulings elsewhere or have no such bullet, so the brief names no rulings file and no owner. In this repository the rule is also the owner's ruling "Jev still raises one over the bar to a `worth: later` item" (`docs/rulings/rulings.md`, "The review, the pull request and the merge"); only this plan says so (Astra's maintainer review note of 2026-12-21).
- `merge.md` gets no sentence: the fact carries its own rule, and the agent's text already says to check the disposition of each finding against the project's rule.
- The finding is the one of the newest review that holds its id, as `Filed.finding` names it.
- The key is `jev_raised`, a list of entries, each `{"path": PATH, "findings": [{"finding": ID, "where": WHERE, "title": TITLE, "score": SCORE}, ...], "rule": WORDS}`, with one entry for each item path in the order of `filed`. The name and the shape are fixed here, so that the tester writes the cases of criteria 1 and 2 before the code. The struct of an entry lives in the module of the new function: `merge_facts.py` has 15 members today (4 classes and 11 functions), the cap of wemake.

## What it will not verify

- A real merge agent's read of the new fact: the ask adds no agent, and the brief's JSON is the evidence.

## The bar

- tests/hooks/test_plugin_shape.py: 1 tests removed, its case made the same four assertions on the same hook lines as test_outside_a_lem_repo_the_start_only_exports_the_loaded_root of tests/hooks/test_session_start.py and is now that table test's row a-task-set-start-and-serve (LEM_TASK set, session-start then serve); the old case there is its row no-task, so every check stays (rule 4 of the rules of a test); the suite was at its budget of 1,181 and the new table test of criteria 1 and 2 adds one function (decision 11)

## Tasks

1. The merge agent's brief explains each item that Jev raised: a function beside `items_of` (in `src/lem/app/landing/merge_artifacts.py` or a module of its own, where the gates let it live, with the struct of an entry) that reads the record and the paths `items_of` gives and returns one entry for each raised item, by the two rules of "Rules and their places": its path, each finding that passes the rule with its id, place, title and its own saved score, and the rule's words; and the key `jev_raised` of `Facts` in `src/lem/app/landing/merge_facts.py` that holds them, `msgspec.UNSET` when there is none; each docstring says so. Serves criteria 1, 2, 3 and 4. Files: `src/lem/app/landing/merge_facts.py`, `src/lem/app/landing/merge_artifacts.py` or the new module. Check: a script in the task directory builds a disposable record and prints the key of the brief's facts for the raised item of r1.1 (0.89 against the bar, key as `alike.key_of` gives it), the same item with a comparison read of 0.93 against a similar item's path saved before the read of 0.89 and another finding's read of 0.95 against the bar saved first, the same item seen again as r2.1 in round 2, an item filed directly as `worth: later`, an item whose finding has no score on record, an item Jev read at 0.5, and a task with no items, at the base and at the tip; for the task with no items it also prints the brief's text as `merge_brief.text_of` renders it, so that the JSON the merge agent reads shows no `jev_raised`. Run `tests/unit/landing/test_merge_facts.py` and the unit files of `merge_artifacts`. Tests first, for criteria 1 and 2: they are acceptance cases, and the key's name and shape are fixed in "The decisions of the plan", so the cases need no shape of the code. The tester writes one table test in `tests/unit/landing/test_merge_facts.py`, read through `brief_facts`, before the builder starts: one row for the raised item of r1.1 (criterion 1), and one row for criterion 2 whose record saves, before r1.1's read of 0.89 against the bar, another finding's read of 0.95 against the bar under its own key and r1.1's comparison read of 0.93 against `docs/backlog/a-kept-finding-comes-back.md`, so that a reader that takes the first score it finds shows 0.95 or 0.93 and fails. Tests after, for criterion 3 (decision 10): the base already gives its result, so its proof is the "Same behavior" comparison of rule 2 of `agents/lem-tester.md`, which needs the code to break; the tester's run 2 makes it after the builder, with criterion 3's inputs only, as its line says, and never the raised item r1.1, whose brief differs between base and tip.

## Plan talk

Who argued the plan: the reviewer, Codex `gpt-6.3-astra` at high (its pane's status line: "GPT 6.3 Astra high"; seat `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml`, this machine's choice), one reviewer, no stand-in; the defender, Claude Code, Opus 5.5 at high (its pane's status line: "Opus 5.5 high"). Another family. Six turns; the turns are in the task directory's `talk-turns.md`.

The reviewer's say-back agreed with the criteria and with the code: no question 1.

2. Settled: refuted. The reviewer asked how the path alone tells that the item at the tip still holds r1.1's defect. The check it implied is an addition whose input is not realistic here: `filing_place.candidates` names an item's path from its defect and skips an occupied name for another defect, rule 6 of `agents/lem-builder.md` gives another defect another name, and `propose_filed.gone` refuses a removed item. The reviewer withdrew it. Settled by the two, not checked by the review.
3. Settled: repaired (9f1631857). Two rounds can name one item (r1.1, then r2.1 through `filing_place.itemized` with no write), and `Filed` keeps no commit for an item. The plan now gives one entry for each item path with each finding that passes the rule, each with its own score. The reviewer: closed, at the cause. Settled by the two, not checked by the review.
4. Design choice, open: the ladder of `stages/plan.md`, step 5, decides it after the talk. The talk's repair (9f1631857) gave criterion 3 the tester's "Same behavior" comparison in place of table rows, since the base already gives its result. The reviewer held it twice: with task 1 "tests first" no run 2 starts (`skills/lem/stages/build.md` step 4, `agents/lem-tester.md` "Run 2"), and the comparison's inputs named task 1's check, whose r1.1 differs between base and tip (build step 4, `prompts/review.md` step 7). The defender found both facts true and made no second repair. The two positions: the plan as the repair left it, against a scheduled run of criterion 3's comparison with inputs that agree on base and tip. The ladder took B at its first level, the gate, as checkable (decision 10): `build.md` step 4 runs no run 2 for A, `agents/lem-tester.md` rules 1 and 5 refuse C's rows, and B is the one option the rules allow. Task 1 is now also "tests after" for criterion 3, and the comparison takes criterion 3's inputs only.
5. Settled: repaired (9f1631857). Criterion 2's row saves another finding's read of 0.95 against the bar and r1.1's comparison of 0.93 before r1.1's 0.89, so a reader of the first score fails. The reviewer: closed, at the cause. Settled by the two, not checked by the review.
6. Settled: repaired (9f1631857), then a hold refuted. The new key `jev_raised` defaults to `msgspec.UNSET`, which msgspec 0.22.0 leaves out of the encoded brief. The reviewer held one wrong word of the repair's text: `moved` has no default, so `omit_defaults` would keep it; it drops only `load`, `stop_answer` and `scope_end` (the reviewer's probe). Correction: read "Rules and their places" as naming those three keys; the reason for `UNSET` stands. The reviewer: closed, at the cause. Settled by the two, not checked by the review.
7. Settled: repaired (9f1631857). Task 1 is "tests first" for criteria 1 and 2, with the key's name and shape fixed in "The decisions of the plan". The reviewer: closed, at the cause. Settled by the two, not checked by the review.

Mechanisms the repairs added: the default `msgspec.UNSET` of `jev_raised` (question 6), which sits on the decision that the new fact is a key of its own beside `filed` (criterion 3: "a branch that adds no item shows nothing new"); the reviewer: at the cause.

Raised after the first turn, not argued: none. Additions refused as unpriced: question 2's identity check of the item at the tip.

What changed in the plan: criterion 3's test line (question 4); "Rules and their places", two rules and the search's sources (questions 3 and 6); "The decisions of the plan", the key's name and shape and the place of its struct (questions 3 and 7); task 1, its mark, its rows and its check's inputs (questions 3, 5 and 7).
