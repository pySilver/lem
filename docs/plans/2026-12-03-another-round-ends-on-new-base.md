# Another round on a tip that holds the new base ends in a fresh read

careful: yes, because the topic "The landing lets through a change that should not land" is in reach: task 1 changes which read of the merge agent counts for the proposed tip, and a wrong rule there lets an old read's verdict merge the tip with no read of the base it merges on.

## Acceptance criteria

Size: full, because the change touches the merge agent's read, the landing's next step and the owner's views, in reach of the topic "The landing lets through a change that should not land".

1. After the merge agent asks for another round on a tip that already holds origin's base, one round runs the checks on that base, and then a fresh merge agent reads the same tip on that base: Lem starts no second round for the same tip and the same read.
   1. Task A's tip is commit T, and T already holds origin's `main` at commit Y.
   2. The checks passed on T when `main` was at X.
   3. The merge agent reads T and answers "Base: another round."
   4. Lem starts one round: no rebase comes, and the checks run on T with base Y and pass.
   5. Lem proposes T, and `lem land next` names the fresh merge read of T on Y, not `start`.
2. The fresh read of that tip on the new base is recorded and decides as any read does: Lem does not refuse it as "another round". In the case of criterion 1, a read of T on Y that says merge is followed by the merge, and one that calls the owner calls him.
3. The fresh read of the tip on the new base gives merge or a call of the owner, as any read on a base that did not move: Lem asks it for no base call, so the landing ends in a merge or a call. In the case of criterion 1, a reply on T and Y with "Verdict: merge." and "Base: another round." counts as the merge, and one with "Verdict: call." calls the owner.
4. The second way in ends the same way: when two unusable answers of the merge agent on a moved base write "another round" for a tip that holds the new base, the landing takes criteria 1 to 3 and does not loop.
5. Once the fresh read is in, the owner's views stop showing T as "another round": the task's review panel shows the fresh read, in the case of criterion 1 the read of T on Y, and no row of "Waits for you" shows T as "another round".

## How it works

A read that says another round stays in force only until a passed run of the checks on its own tip comes after it. A round that rebases makes a new tip, so the read no longer names the proposal; a round on a tip that holds the base keeps the tip, and the passed run answers the read.

```mermaid
flowchart TD
  A["The merge agent reads T on Y: another round"] --> B["Lem starts one round"]
  B --> C{"Does T hold Y?"}
  C -->|"no"| D["The branch goes onto Y: a new tip, read as any new tip"]
  C -->|"yes"| E["The checks run on T with base Y"]
  E --> F{"Did they pass?"}
  F -->|"no"| G["A repair, as for any red run"]
  F -->|"yes"| H["The run answers the read: Lem proposes T"]
  H --> I["A fresh merge agent reads T on Y, a base that did not move"]
  I --> J{"Its verdict"}
  J -->|"merge"| K["The merge"]
  J -->|"call"| L["The owner is called"]
  J -->|"two answers with no verdict"| L
```

## Tasks

1. **An "another round" read is answered by a passed run of its tip after it.** Serves criteria 1 to 4.
   - `mergeread.another_round` finds no read when `landing.checked` is a passed run of the read's tip on the read's base (`Checked.base` is `MergeRead.base`), or one that began after the read (`Checked.at` later than `MergeRead.at`). With it, `phases.opened`, the refusal of `mergeread.decide` and `moved_base.strict` stop naming the round, with no edit of their own.
   - `mergeread.latest` with a `tree` returns None when the newest settled read of the proposed tip is such an answered read: it stays the newest settled read, and it covers no tree. So its own verdict (often `merge`) does not stand in for a read of T on Y (the investigation shows `latest(landing, Y_tree)` returns it today, and `merge.due` merges with no fresh read: `investigation.md`, "Reach"), and no older read of the tip covers a base again. With no `tree`, `latest` returns it as today, the merge agent's word for the tip of any base.
   - The count of unusable answers in `mergeread.made` counts only the answers of the same tip and base whose dispatch is of the landing's round now (`MergeRead.dispatch` names a `MergeDispatch` of `landing.dispatches`, whose `round` it has); a read with no dispatch on record counts as today. Today it counts each unsettled one of the whole landing (`mergeread.py:109-113`), so in the second way in the fresh agent's first unusable answer counts as its second and calls the owner at once. Check this place before the edit: the grilling (Fable 1, Astra 2) found it, and I read it at those lines.
   - Tests: the investigator's case in `tests/unit/landing/test_moved_base.py` (commit 39645f84d) passes and goes on to name `merge-review` after the proposal; a fresh reply on T and Y is recorded, and "Verdict: merge." with "Base: another round." is a merge, "Verdict: call." a call (`tests/unit/landing/test_mergeread.py`); the second way in, two unusable answers on T and Y moved, then the round, then a fresh agent with two tries; one unusable answer on T and Y, the owner's careful word, and a fresh agent with two tries; a base back at the tree of an older `safe` read after an answered round, with `merge-review` due and no merge (question 1); a read and the start of its round's run in the same second, with `merge-review` due after the proposal (question 2).
   - Files: `src/lem/model/landing/mergeread.py` and its module docstring ("A read of the tip that says another round is answered by a new round alone" becomes false), `src/lem/model/landing/moved_base.py` docstring where it says the strict round holds, `tests/unit/landing/test_moved_base.py`, `tests/unit/landing/test_mergeread.py`.
2. **The owner's views show the fresh read of T on Y.** Serves criterion 5.
   - `owner/merging.py:proposed_wait` and `refused_wait`, and `board/views/panel/review.py:review`, ask `mergeread.another_round` first; task 1 makes it answer None once the run is in. This task proves it with tests, and changes code only where a test shows a view that still names the round.
   - Tests: with the records of criterion 1 after the fresh read, `merge_wait` gives no `relands` for T, and the review panel shows the read of T on Y (`tests/unit/owner/test_open_waits.py`, the panel's test beside `board/views/panel/review.py`).
   - Files: those tests; `src/lem/model/owner/merging.py` and `src/lem/board/views/panel/review.py` only if a test fails.
3. **The merge agent's brief says what a round on a tip that holds the base does.** No criterion; the brief would be incomplete.
   - `skills/lem/prompts/merge.md`, the paragraph "On `Base: another round.` nothing merges" (lines 114 to 120): it says the verdict goes on to the new tip after a rebase. Add one sentence: when the tip already holds the new base, no new tip comes; the checks run on that base, and a fresh merge agent reads the same tip, with no call on the base.

## Decisions of the plan

- **What answers the read: a passed run of its tip on its base, or one that began after it.** The base comes first because the clock is to the second (`kernel/clock.py:now`): a read and the start of the run of its round in one second would leave `start` due, and the loop would stay (question 2 of the plan talk). The run on the read's base is always a later run: the read says another round only on a moved base, that is, a base whose tree is not the tree of the run on record when the read was made (`app/landing/mergeread.py:briefed`), and the record keeps one run (`landing.checked`). The time covers a run on a base that moved again after the read, also to a commit with the same tree: the strict round runs it on origin's base as it is now (`checks.holds`, `moved_base.strict`). It rests on `Checked.base`, `Checked.at` (the run's start, `checks_step.py:placed`) and `MergeRead.at`, from the same clock. The landing's round number was the other way: it needs the dispatch of the read to find its round, and the base and the time need no lookup.
- **A base that moves again during the round's run is a moved base like any other.** The run on Y answers the read, and once it passed, a move of origin to Z with no conflict starts no rebase: a passed run counts on a base that moved with no conflict (`moved_base.py` docstring). The fresh merge agent reads T on Z as a moved base and gives its base call; another round there is a read on Z that the run on Y does not answer, and its round puts T on Z.
- **An answered read stays the newest settled read of its tip, and covers no tree.** A skip of it in `latest` would make the read before it the newest: with a `merge` and `safe` read of T on X, then the answered round on Y, and origin's base back at X's tree, that older read covers the base and the merge goes on its old `safe` call, against the module's rule that only the newest settled read of the tip covers a base (`mergeread.py` docstring, `latest`; `test_phases.py::test_a_read_covers_one_base_by_its_tree_and_a_moved_base_is_read_first`; question 1 of the plan talk). The callers with no tree (`board/duties/merge.py:key_of`, `board/duties/merge_wakes.py:reads`, `merge.py` with no world) keep the newest read as today. An unanswered read stays as today: while it is unanswered, `another_round` comes first in every caller, so no caller reaches its verdict.
- **The count of unusable answers is of one round.** A count from the newest settled read misses the owner's careful word after one unusable answer: the full review leaves T as it was, the new proposal starts a new dispatch on T and Y, and with no settled read between, the fresh agent's first unusable answer is its second (question 3 of the plan talk; `phases.py:pending`, `dispatches.py:started`). Each path that reads the same tip and base again starts a new round of an open task (`start.round_of`: the round on a tip that holds the base, and the careful word's round), and a dispatch keeps its round (`dispatches.py:started`), so each fresh agent of a new round has two tries. Two unusable answers in one round still settle the read.
- **The owner's earlier approval** (Astra, `merge.py:122-135`): his standing merge goes through after any read of the base as it is now, also one that calls him. This task changes no part of that rule: the fresh read "decides as any read does" (criterion 2).
- **No row of "Waits for you" for a fresh read that merges** (Astra, `owner/merges.py:18-27`): criterion 5 asks that no row shows T as "another round", and the merge agent's merge has no row. The review panel shows the read.

## What it will not verify

- A real landing in a throwaway repository (a journey) that reaches a tip which holds the new base while its run is on an older base. The investigation reasoned that path from the code and did not run it; the unit cases build the records and worlds of the model, as the investigator's case does.
