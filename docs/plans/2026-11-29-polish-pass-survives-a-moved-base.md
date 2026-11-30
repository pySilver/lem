# The polish pass survives a moved base

careful: yes, because the change edits what the landing's record keeps as the polish pass's start and what `lem land polish --done` accepts after a rebase, which reaches "A task's record is lost or wrong" and "The landing lets through a change that should not land" (the `rewritten` refusal guards the pass's contract check).

## Acceptance criteria

Size: full, because the fix changes how `lem land base` carries the polish pass, what `--done` accepts after it, and the text of one refusal.

1. A polish pass that started before the base moved is recorded after `lem land base` rebases the branch.
   1. The landing of a task starts its polish pass at the task's tip, commit A.
   2. The polish builder commits one fix, commit P.
   3. `main` moves, so `lem land polish --done` says that the base step comes first.
   4. `lem land base` rebases the branch: A and P get new ids, A2 and P2.
   5. `lem land polish --done` records the pass: it started at A2 and made one commit, P2.
   - test: `.venv/bin/python -I -B tests --level journeys tests/journeys/landing/test_checks.py::test_a_pass_that_started_before_the_base_moved_is_recorded_after_base` in `tests/journeys/landing/test_checks.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_polish_rebase.py::test_a_pass_that_is_not_done_starts_on_its_start_after_base_rebased_it` in `tests/unit/landing/test_polish_rebase.py`
2. A rebase in which git leaves out one of the branch's commits, because `main` already holds the same change, drops a polish pass that is not done: the next `lem land polish` starts the pass again at the rebased tip, and the commits of the first run stay on the branch as the task's own.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_polish_rebase.py::test_a_rebase_that_leaves_out_a_commit_drops_a_pass_that_is_not_done` in `tests/unit/landing/test_polish_rebase.py`
3. A branch that something other than `lem land base` rewrote is still refused as `rewritten`, and the refusal does not say that the polish builder rewrote it: after a `git rebase -i` by hand that removes commit A, `--done` refuses with "the branch no longer holds A, the tip the polish pass started at", says that something other than `lem land base` rewrote the task's commits, and names `git reflog` as the way back.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_polish.py::test_a_rewritten_branch_names_the_commit_the_pass_must_keep` in `tests/unit/landing/test_polish.py`
   - test: `.venv/bin/python -I -B tests --level journeys tests/journeys/landing/test_checks.py::test_a_hand_rebase_that_removes_the_start_is_still_refused_as_rewritten` in `tests/journeys/landing/test_checks.py`

## How it works

The pass's start follows a rebase of `lem land base` when git keeps each commit of the branch.

```mermaid
flowchart TD
  S["The polish pass starts at the tip"] --> M{"Did main move before --done?"}
  M -->|"no"| D["--done records the pass"]
  M -->|"yes"| B["lem land base rebases the branch"]
  B --> K{"Did git keep each commit?"}
  K -->|"yes"| R["The pass's start follows the rebase"]
  R --> D
  K -->|"no"| A["The pass starts again at the new tip"]
```

## The cause

`src/lem/app/landing/base_polish.py`, `polish()`: it returns the pass unchanged when `polished.after` is `None`, so a pass that started and is not done keeps `before` = A. After the rebase A is no longer an ancestor of the tip, and `polish_done.before_of` refuses `rewritten`. A finished pass is carried: its `after` is renamed to the commit as far from the new tip as it was from the tip before (`renamed()`), when `kept_each()` says the rebase kept each commit.

## Tasks

1. **Carry a pass that is not done through `base`'s rebase, and say the truth in `rewritten`.** Serves criteria 1, 2 and 3.
   - `src/lem/app/landing/base_polish.py`: when the pass is not done (`after is None`), the tip before comes from this run of `base` (`polish()`'s `before` argument is `None`: the tip `base` read before its own rebase, or the tip before a conflict that the record's `resolution` names), and `before` is an ancestor of that tip, rename `before` the way `renamed()` renames `after`; when `kept_each()` is false, give `None`, as for a finished pass. When the tip before comes from `base_after.recovered` (`before` is not `None`: the record's mark and `ORIG_HEAD` only infer it), give the pass that is not done back unchanged, neither renamed nor dropped, so `--done` refuses `rewritten`. `renamed()` counts the distance from `start` back to `last` along first parents, read from the `parents` of the commits `git.commits(last, start)` gives (no new port method), not the number of all those commits: with git's `rebase.rebaseMerges` a merge commit that someone made in the branch after the start stays, and `tip~N` walks first parents (question 3). When the first-parent walk from the tip before does not meet the start (the start is on a second parent of a merge), give `None`: the pass is dropped and starts again at the new tip, as for a dropped commit (decision 6, the gate). This also corrects the carry of a finished pass through such a merge; a finished pass on a line of commits keeps today's behavior. Update the module's docstring.
   - `src/lem/model/landing/polish.py`, `rewritten()`: the `why` says that something other than `lem land base` rewrote the task's commits after the pass started (the words of the `checks` refusal for a rewritten pass are the example: "by something else than `lem land base`"), or a run of `lem land base` that did not record its rebase (one a stop cut between its rebase and its record, or one of a Lem release before this fix). It no longer says that the builder did. Criterion 3's sentence stays word for word as the first cause (decision 7, the gate). The `fix` keeps `git reflog` and names the next command, `lem land next SLUG`, which names the due step: after the branch is back on its tip before a rebase onto a base that moved since, that step is `lem land base SLUG`, not `--done` (question 5; the developer and the newcomer personas asked for a next command; it changes no criterion).
   - Tests: a journey case in `tests/journeys/landing/` with real git for criterion 1 (start the pass, a builder's commit, an outside commit on `main`, `--done` refused for the base, `lem land base`, `--done` records the pass with `before` on the rebased start and `commits == 1`); a unit case for criterion 2 beside `tests/unit/landing/test_polish_rebase.py`; a unit case there that a tip before from `recovered` (`polish(context, tip, before)` with `before` set) gives the pass that is not done back unchanged, also when the counts of `kept_each()` differ; a unit case that `renamed()` counts first parents across a merge commit, and one that a start on a second parent drops the pass; the unit case of `rewritten` in `tests/unit/landing/test_polish.py` for criterion 3, plus a case that a hand rewrite after the pass started is still refused.
   - Files expected: `src/lem/app/landing/base_polish.py`, `src/lem/model/landing/polish.py`, `tests/journeys/landing/test_base.py` or `tests/journeys/landing/test_checks.py`, `tests/unit/landing/test_polish_rebase.py`, `tests/unit/landing/test_polish.py`.

## Plan talk

Who argued the plan:

- Reviewer: Codex, model GPT 6.2 Sol, effort high, as its pane's status line showed them (seat `codex/gpt-6.2-sol:high`, from `.lem/settings.toml`). Another family than the defender's.
- Defender: Claude Code, model Opus 5.5, effort high, from its pane's status line.

Seven turns: the request, the reviewer's list of five, and two answers of each side, then `nothing further`. The turns are in the task directory's `talk-turns.md`.

The list, as the reviewer gave it:

1. **What proves that Lem made the rebase?** `base_after.recovered` takes a held base record (`before == tip`) for the mark of a cut rebase, so a hand `git rebase -i origin/main` after a held base moved the start onto the rewrite. Repaired at the cause (f19da935): the start of a pass that is not done follows only a rebase of the same run of `base`, or the tip before a conflict that the record's `resolution` names, never a tip `recovered` infers. The reviewer held it a second time: a hand reword made inside a conflict repair passes on the `resolution` record, which shows that Lem asked for a repair and not who rewrote A. My refutation: the conflict repair is a hand rebase that Lem's own flow asks for (`agents/lem-builder.md` rule 5), the same `entry()` carries a finished pass today, and refusing that path brings back the defect for each conflict met while a pass is open. **A design choice**: the ladder's gate judged it cheap and kept the plan's decision, decision 5 (the start follows the conflict repair on the `resolution` record).
2. **Does a count difference prove that git dropped a commit?** After a cut rebase and a builder's commit Q, `kept_each()` counted a drop that git did not make, and the pass started again at Q, outside `frozen`. Repaired by the same commit, f19da935: a tip from `recovered` gives the pass back unchanged, and `kept_each()` is not asked. Settled, at the cause, same decision as 1; settled by the two, not checked by the review.
3. **Does the distance find the start when git keeps merges?** With `rebase.rebaseMerges`, a merge commit made in the branch stays, `git.commits` counts both sides, and `renamed()` walks first parents too far. My refutation (no agent of a task merges; a feature takes no pass) held: the owner can merge. Repaired at the cause (880d9e64): `renamed()` counts first parents from the commits' `parents`. The reviewer held it a second time with an issue of the repair: when A is the second parent of a merge, A is off the first-parent line, and the repair leaves that shape's result unsaid. **A design choice**: the gate judged it cheap and took decision 6, the first-parent count with a stated end (a start off the first-parent line drops the pass, which starts again), now in Task 1.
4. **Which tip after a cut rebase and a second move of origin?** The retry's mark writes over the first one and the start stays stale. Refuted: that is the decision of question 1's chosen outcome, a loud `rewritten` with the way back, and the reviewer closed it. Settled; settled by the two, not checked by the review.
5. **What does the refusal say for a start that Lem itself left stale?** A 0.4.3 record, or a run of `base` cut before its record, leaves A stale after Lem's own rebase, and `rewritten` says that something other than `lem land base` rewrote the commits. Repaired in part (d4157944): the `fix` names `lem land next SLUG`, since `lem land base` can be due first. The reviewer held it for the `why`. My refutation: those words are approved criterion 3's, and both inputs were written as a scope ("What it will not verify") and a price (the decision of question 1). A second repair in 880d9e64 broke the rule of one repair per question and ac9c8cb3 took it back. The reviewer held it a second time. **A design choice**: the gate judged it cheap and took decision 7, the reviewer's side: the `why` names both causes, with criterion 3's sentence word for word as the first, now in Task 1.

Mechanisms the repairs added:

- The start of a pass that is not done moves only on a tip the same run of `base` read or the record's `resolution` names (questions 1 and 2): at the cause, a changed decision of Task 1.
- `renamed()` counts first parents (question 3): at the cause, the count of `renamed()` itself.

Raised, not argued: none. Refused as unpriced: none.

What changed in the plan, by question, all in Task 1 and its Decisions: question 1 and 2, Task 1's first bullet, a new decision and a unit case; question 3, `renamed()`'s count in Task 1's first bullet and a unit case; question 5, the `fix` of `rewritten` in Task 1's second bullet and the way on in "What it will not verify". After the talk, the ladder: decision 6 added the stated end to `renamed()` and its unit case, and decision 7 the second cause to the `why` of `rewritten`.

## Decisions

- **A start over keeps the pass's start** (`model/task/ending.py`, `started_over`, does not touch `polished`). Clearing an unfinished pass there would count the polish builder's commits as the task's own, and they would skip the `frozen` check of the contract. With task 1, Lem's own rebase no longer leaves a stale start, so a start over has nothing to clear. Rests on: `polish.md`'s rule that a second start "never takes the builder's first commits for the task's own".
- **The start of a pass that is not done follows only a rebase that `base` knows it made.** That is the rebase of the same run of `lem land base`, or the tip before a conflict that the record's `resolution` names. The tip that `base_after.recovered` infers from the record's mark and `ORIG_HEAD` is no such proof: a base step that held writes `before == tip`, the same shape as the mark, so a hand `git rebase -i origin/main` after it looks like a rebase of Lem's that a stop cut (question 1), and a commit made after a cut makes `kept_each()` count a dropped commit that git kept (question 2). With an inferred tip the pass stays as it is and `--done` refuses `rewritten`, with the way back in its `fix`. The price: a run of `base` that a stop cuts between its rebase and its record leaves the start where it was; putting the branch back on its tip before that rebase (`git reflog`) and `lem land next SLUG` carry it. Rests on: criterion 3, and `base_after.recovered`'s docstring, which says it infers the tip.
- **A dropped commit drops an unfinished pass, as it drops a finished one.** Rests on: the existing rule for a finished pass (`base_polish.py`, `polish.md` "a rebase of `base` in which git leaves out one of the branch's commits").
- **No change of the record's form.** `Polished` keeps its fields; only the value of `before` changes. So no two-release step.
- **No documentation task.** `skills/lem/stages/polish.md` says that a rewrite after the pass asks for it again and describes `rewritten` by its condition; neither becomes false. The polish pass checks it again.

## What it will not verify

- The landing of board-card-opens-at-once. It runs on the installed Lem 0.4.3 until a release carries this fix. Its way on after the release: put the branch back on its tip before the rebase (`git reflog`), then `lem land next SLUG` names `lem land base SLUG`, whose own rebase carries the start.
