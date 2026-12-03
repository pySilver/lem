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
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_moved_base.py` in `tests/unit/landing/test_moved_base.py`
2. The fresh read of that tip on the new base is recorded and decides as any read does: Lem does not refuse it as "another round". In the case of criterion 1, a read of T on Y that says merge is followed by the merge, and one that calls the owner calls him.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_mergeread.py` in `tests/unit/landing/test_mergeread.py`
3. The fresh read of the tip on the new base gives merge or a call of the owner, as any read on a base that did not move: Lem asks it for no base call, so the landing ends in a merge or a call. In the case of criterion 1, a reply on T and Y with "Verdict: merge." and "Base: another round." counts as the merge, and one with "Verdict: call." calls the owner.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_mergeread.py` in `tests/unit/landing/test_mergeread.py`
4. The second way in ends the same way: when two unusable answers of the merge agent on a moved base write "another round" for a tip that holds the new base, the landing takes criteria 1 to 3 and does not loop.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_moved_base.py tests/unit/landing/test_mergeread.py` in `tests/unit/landing/test_moved_base.py`, `tests/unit/landing/test_mergeread.py`
5. Once the fresh read is in, the owner's views stop showing T as "another round": the task's review panel shows the fresh read, in the case of criterion 1 the read of T on Y, and no row of "Waits for you" shows T as "another round".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_open_waits.py tests/unit/board/views/test_cases_merge.py` in `tests/unit/owner/test_open_waits.py`, `tests/unit/board/views/test_cases_merge.py`, `tests/unit/landing/test_moved_base.py`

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

1. **An "another round" read is answered by a passed run of its tip in a later round.** Serves criteria 1 to 4.
   - A run of the checks keeps the landing's round: a new key `round: int | None = None` on `Checked`, beside the old keys, which the run's record writes from `landing.round` (`app/landing/checks_verdict.py:Evidence.evidence`). `mergeread.another_round` finds no read when `landing.checked` is a passed run of the read's tip whose `round` is later than the round of the read's dispatch (`MergeRead.dispatch` names a `MergeDispatch` of `landing.dispatches`, the same lookup as the count below). A read with no dispatch on record, or a run with no `round` (a record of Lem 0.4.18 or before), falls back to the base and the time: a passed run of the read's tip on the read's base (`Checked.base` is `MergeRead.base`), or one that began after the read (`Checked.at` later than `MergeRead.at`). With it, `phases.opened`, the refusal of `mergeread.decide` and `moved_base.strict` stop naming the round, with no edit of their own.
   - `mergeread.latest` with a `tree` returns None when the newest settled read of the proposed tip is such an answered read: it stays the newest settled read, and it covers no tree. So its own verdict (often `merge`) does not stand in for a read of T on Y (the investigation shows `latest(landing, Y_tree)` returns it today, and `merge.due` merges with no fresh read: `investigation.md`, "Reach"), and no older read of the tip covers a base again. With no `tree`, `latest` returns it as today, the merge agent's word for the tip of any base.
   - The count of unusable answers in `mergeread.made` counts only the answers of the same tip and base whose dispatch is of the landing's round now (`MergeRead.dispatch` names a `MergeDispatch` of `landing.dispatches`, whose `round` it has); a read with no dispatch on record counts as today. Today it counts each unsettled one of the whole landing (`mergeread.py:109-113`), so in the second way in the fresh agent's first unusable answer counts as its second and calls the owner at once. Check this place before the edit: the grilling (Fable 1, Astra 2) found it, and I read it at those lines.
   - Tests: the investigator's case in `tests/unit/landing/test_moved_base.py` (commit 39645f84d) passes and goes on to name `merge-review` after the proposal; a fresh reply on T and Y is recorded, and "Verdict: merge." with "Base: another round." is a merge, "Verdict: call." a call (`tests/unit/landing/test_mergeread.py`); the second way in, two unusable answers on T and Y moved, then the round, then a fresh agent with two tries; one unusable answer on T and Y, the owner's careful word, and a fresh agent with two tries; a base back at the tree of an older `safe` read after an answered round, with `merge-review` due and no merge (question 1); a read and the start of its round's run in the same second, and a run whose start is before the read by the clock (a wall clock set back), each with `merge-review` due after the proposal (question 2); a record of the old form, a `Checked` with no `round`, read and written again with each old key (the two-release rule of `AGENTS.md`).
   - Files: `src/lem/model/landing/mergeread.py` and its module docstring ("A read of the tip that says another round is answered by a new round alone" becomes false), `src/lem/model/landing/moved_base.py` docstring where it says the strict round holds, `src/lem/records/landing/checks.py` (`Checked.round`), `src/lem/app/landing/checks_verdict.py`, `tests/unit/landing/test_moved_base.py`, `tests/unit/landing/test_mergeread.py`.
2. **The owner's views show the fresh read of T on Y.** Serves criterion 5.
   - `owner/merging.py:proposed_wait` and `refused_wait`, and `board/views/panel/review.py:review`, ask `mergeread.another_round` first; task 1 makes it answer None once the run is in. This task proves it with tests, and changes code only where a test shows a view that still names the round.
   - Tests: with the records of criterion 1 after the fresh read, `merge_wait` gives no `relands` for T, and the review panel shows the read of T on Y (`tests/unit/owner/test_open_waits.py`, the panel's test beside `board/views/panel/review.py`).
   - Files: those tests; `src/lem/model/owner/merging.py` and `src/lem/board/views/panel/review.py` only if a test fails.
3. **The merge agent's brief says what a round on a tip that holds the base does.** No criterion; the brief would be incomplete.
   - `skills/lem/prompts/merge.md`, the paragraph "On `Base: another round.` nothing merges" (lines 114 to 120): it says the verdict goes on to the new tip after a rebase. Add one sentence: when the tip already holds the new base, no new tip comes; the checks run on that base, and a fresh merge agent reads the same tip, with no call on the base.

## Plan talk

**Who argued the plan.** The reviewer: Codex, model GPT 6.2 Sol, effort high (its pane's status line; the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`), one reviewer, no stand-in. The defender: Claude Code, model Opus 5.5, effort high (its pane's status line). Two families. Seven turns; the bound is 18.

**The list, as the reviewer gave it, and how each ended:**

1. *An answered read leaves `latest`: an older verdict takes its place.* After a `merge` and `safe` read of T on X, an answered round on Y and origin's base back at X's tree, the skip made the X read the newest, and the merge went on its old `safe` call. Settled: repaired at the cause, by a change of the decision (now "An answered read stays the newest settled read of its tip, and covers no tree"); its hold, the board's look with no tree, was refuted: such a look needs origin's ref to be absent after a fetch (`git_cli_facts.remote_head`, `world.py:135-136`), takes any base's newest read for every task today, and authorizes no merge (`phases.opened`, `merge_standing.NOT_DUE`, `merge.authority`). Settled by the two, not checked by the review.
2. *A later pass of T answers the read by time: the pass that completes the round.* The clock is to the second, so a read and the start of its round's run in one second left `start` due. Repaired at the cause (now "a passed run of its tip on its base, or one that began after it"); a base that moves again during the run is a moved base like any other (refuted with the `moved_base.py` docstring, and written as a decision). It held twice: an origin move to a commit T holds, and the start of the run, in the read's second; then a backward step of the wall clock between the read and the run's start, with no later move of origin. A design choice: the plan's base and time rule (its cite: `Checked.base`, `Checked.at` from `checks_step.py:placed`, `MergeRead.at`, `kernel/clock.py:now`) against a rule by the landing's round and the read's dispatch (its cite: `MergeDispatch.round`, `dispatches.py:started`, `start.round_of`). Step 5 of the plan stage took it: the question gate picked the round rule (the reversed decision), and the plan now holds it, under "Decisions of the plan", "What answers the read".
3. *The newest settled read of the same tip and base resets the count: the owner's careful word.* One unusable answer, then the careful word, left the fresh agent one try. Settled: repaired at the cause, by a change of the decision (now "The count of unusable answers is of one round"). Settled by the two, not checked by the review.
4. *Task 2: the review panel shows the fresh read, after a stop between the record and `merge-review.md`.* Settled: refuted; the gap between the two writes of `app/landing/mergeread.py:act` is in every read today, and a reply command that ends writes the text the panel reads. Settled by the two, not checked by the review. It is a defect outside the change, for the polish pass.

**Mechanisms the repairs added.** None: each repair changed a decision of the plan (questions 1, 2 and 3, at the cause); no layer over a decision stayed.

**Raised, not argued.** None. **Additions refused as unpriced.** None.

**What changed in the plan.** Task 1: the rule of `latest` (question 1), the rule of what answers the read (question 2), the count of unusable answers by round (question 3), and four test cases (questions 1, 2 and 3). Decisions: "An answered read stays the newest settled read of its tip, and covers no tree", "What answers the read", "A base that moves again during the round's run is a moved base like any other", and "The count of unusable answers is of one round". Tasks 2 and 3: no change.

## Decisions of the plan

- **What answers the read: a passed run of its tip in a later round than the read's dispatch.** The round of an open task only grows (`start.round_of`), and a dispatch keeps its round (`dispatches.py:started`), so no clock is in the rule. A rule by the time fails when the wall clock (`kernel/clock.py:now`, to the second) gives the run's start a moment at or before the read's: a read and its round's run in one second, or a clock set back between them; then `begin.again` keeps the pass, `checks.holds` takes it on the unchanged base, and the loop of today comes back with no signal until origin's base moves again (question 2 of the plan talk, which held twice). The base and the time stay only as the rule of a read or a run of an older record, which keeps no round. Its cost: a new key of a record (`Checked.round`), beside the old ones, and the dispatch lookup that the count of unusable answers makes too. Decision 2 of the record, by the question gate (level 0 of the ladder): checkable by the rule "Correct by construction where possible; otherwise fail loudly. No silent fallbacks, no quiet degradation." (the owner's engineering defaults), against the base and time rule the talk left.
- **A base that moves again during the round's run is a moved base like any other.** The run on Y answers the read, and once it passed, a move of origin to Z with no conflict starts no rebase: a passed run counts on a base that moved with no conflict (`moved_base.py` docstring). The fresh merge agent reads T on Z as a moved base and gives its base call; another round there is a read on Z that the run on Y does not answer, and its round puts T on Z.
- **An answered read stays the newest settled read of its tip, and covers no tree.** A skip of it in `latest` would make the read before it the newest: with a `merge` and `safe` read of T on X, then the answered round on Y, and origin's base back at X's tree, that older read covers the base and the merge goes on its old `safe` call, against the module's rule that only the newest settled read of the tip covers a base (`mergeread.py` docstring, `latest`; `test_phases.py::test_a_read_covers_one_base_by_its_tree_and_a_moved_base_is_read_first`; question 1 of the plan talk). The callers with no tree (`board/duties/merge.py:key_of`, `board/duties/merge_wakes.py:reads`, `merge.py` with no world) keep the newest read as today. An unanswered read stays as today: while it is unanswered, `another_round` comes first in every caller, so no caller reaches its verdict.
- **The count of unusable answers is of one round.** A count from the newest settled read misses the owner's careful word after one unusable answer: the full review leaves T as it was, the new proposal starts a new dispatch on T and Y, and with no settled read between, the fresh agent's first unusable answer is its second (question 3 of the plan talk; `phases.py:pending`, `dispatches.py:started`). Each path that reads the same tip and base again starts a new round of an open task (`start.round_of`: the round on a tip that holds the base, and the careful word's round), and a dispatch keeps its round (`dispatches.py:started`), so each fresh agent of a new round has two tries. Two unusable answers in one round still settle the read.
- **The owner's earlier approval** (Astra, `merge.py:122-135`): his standing merge goes through after any read of the base as it is now, also one that calls him. This task changes no part of that rule: the fresh read "decides as any read does" (criterion 2).
- **No row of "Waits for you" for a fresh read that merges** (Astra, `owner/merges.py:18-27`): criterion 5 asks that no row shows T as "another round", and the merge agent's merge has no row. The review panel shows the read.

## What it will not verify

- A real landing in a throwaway repository (a journey) that reaches a tip which holds the new base while its run is on an older base. The investigation reasoned that path from the code and did not run it; the unit cases build the records and worlds of the model, as the investigator's case does.
