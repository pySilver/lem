# The merge agent merges a careful change it finds right

> **Status: built** in `5b93b2425`. Its setting `branch.careful` went in step 6c of the repair round
> of 2026-12-01 (`feat(landing): a careful topic no longer makes the merge the owner's, and
> branch.careful goes`): a careful topic alone makes no merge the owner's in any project, and the
> merge agent merges a green careful change it finds right wherever `branch.land` lets it. Its
> row "Read what merged" and the owner's Seen (task 4) went earlier, in `63d145287` (pull request
> #153): a careful change the merge agent merged waits for nothing, and stands in Done as any
> landed task.

careful: yes, because the task changes who merges a careful change ("The landing lets through a change that should not land: … one a person should merge"), adds a setting that says who merges ("Lem reads a project's settings wrong: … who lands"), and changes the owner's ruling of 2026-11-20 ("A change bends a ruling of the owner"), on his answer C1 of 2026-11-30.

## Acceptance criteria

Size: full, because the merge rule, the settings, the merge agent's brief and verdict, the landing, the board and the docs all change.

1. In a repository whose settings say `careful = "agent"` under `[branch]`, a careful pull request that is green and that the merge agent finds right is merged by the merge agent, and the owner is not called for it.
   1. The task `serve-restart-verb` is careful, and its settings say `land = "agent"` and `careful = "agent"`.
   2. Its landing gives it the project's full review set, as for every careful change, and its pull request is green.
   3. The merge agent reads it and writes `Verdict: merge.`
   4. The board's server merges it within a minute, and "Waits for you" shows no "Read the merge review" for it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_careful_merger.py tests/unit/landing/test_briefs.py tests/unit/landing/test_propose.py` in `tests/unit/landing/test_careful_merger.py`, `tests/unit/landing/test_briefs.py`, `tests/unit/landing/test_propose.py`
2. With `careful = "agent"`, the merge agent still calls the owner for a careful change in three cases: a look that only he can give, a criterion that must change, or a change that is not what he asked for. A pull request that is not green calls him as today, careful or not.
   1. The careful task `board-colors` is green, and its criterion says the board reads well on a phone.
   2. The tests cannot show how the page looks on a phone, so the merge agent writes `Verdict: call.` and names that look.
   3. "Waits for you" shows "Read the merge review" for it, the review names the one look it needs, and nothing merges until the owner merges it, on the board or with `/lem land`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_careful_merger.py tests/unit/landing/test_gap.py` in `tests/unit/landing/test_careful_merger.py`, `tests/unit/landing/test_gap.py`, `tests/unit/landing/releases.py`
3. Where the settings do not say `careful = "agent"`, a careful change calls the owner as today. `land = "owner"` makes the owner merge every task whatever `careful` says, and the owner's own word that a task is careful (`/lem be-careful`) makes him merge that task whatever the settings say.
   1. A repository has no `careful` line under `[branch]`.
   2. Its careful task is green, and the merge agent finds it right.
   3. The merge waits for the owner, with the why "the request is careful: the owner merges it".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_careful_merger.py tests/unit/landing/test_rules.py tests/unit/landing/test_propose.py` in `tests/unit/landing/test_careful_merger.py`, `tests/unit/landing/test_rules.py`, `tests/unit/landing/test_propose.py`
4. `lem settings show` prints `branch.careful`, its value and the file it came from; with no line, the value is `"owner"`, from Lem's default.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/test_show.py` in `tests/unit/settings/test_show.py`
5. A gap in a careful change that a builder can close, such as a missing test, goes to a builder once, and then a fresh merge agent reads the new tip; a second gap in the same task calls the owner.
   1. The careful task `serve-restart-verb` is green, and its settings say `careful = "agent"`.
   2. The merge agent finds the change right but names a missing test of the new verb as a gap a builder can close.
   3. A builder adds the test on the task's branch, the checks run on the new tip, and the pull request is updated.
   4. A fresh merge agent reads the new tip, finds it right, and the board's server merges it.
   5. Had the second merge agent named another gap, it would have called the owner.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_gap.py` in `tests/unit/landing/test_gap.py`, `tests/unit/landing/releases.py`
   - test: `.venv/bin/python -I -B tests --level journeys tests/journeys/landing/test_gap.py` in `tests/journeys/landing/test_gap.py`
6. After the merge agent merges a careful change, "Waits for you" shows one row for each merged careful change, "Read what merged", with the merge agent's review and each of its notes; the owner's "Seen" clears that row, and a change that is not careful gets no such row, as today.
   1. The merge agent merges the careful task `serve-restart-verb` at 03:10.
   2. At 08:30 the owner opens the board, and "Waits for you" shows "Read what merged: serve-restart-verb", with the review that says the change is right and its one note.
   3. He presses "Seen", and the row goes.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_what_merged.py tests/unit/board/views/test_what_merged.py tests/unit/board/acts/test_seen.py tests/unit/landing/test_what_merged.py` in `tests/unit/owner/test_what_merged.py`, `tests/unit/board/views/test_what_merged.py`, `tests/unit/board/acts/test_seen.py`, `tests/unit/landing/test_what_merged.py`, `tests/unit/owner/merged_tasks.py`, `tests/unit/landing/releases.py`
   - test: `.venv/bin/python -I -B tests --level journeys tests/journeys/landing/test_what_merged.py` in `tests/journeys/landing/test_what_merged.py`
7. The owner's ruling of 2026-11-20 in `docs/rulings/rulings.md` ("A fresh merge agent reads every proposed task, and merges it or calls him.") says his ruling of 2026-11-30 in its words, and the docs that say who merges a careful change say the new rule.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_repairs.py tests/unit/guides/test_contracts.py` in `tests/unit/guides/test_repairs.py`, `tests/unit/guides/test_contracts.py`
8. Lem's own `.lem/settings.toml` says `careful = "agent"` from the first commit after the release that reads the key, and this pull request does not write that line, because Lem 0.4.3 refuses the whole settings file when `[branch]` holds a key it does not know.
   1. This pull request merges to `main` with no `careful` line in Lem's `.lem/settings.toml`.
   2. The owner's Mac still runs Lem 0.4.3, and every `lem` command in Lem's repository still works.
   3. The release that reads `branch.careful` ships, and the next commit adds `careful = "agent"`, as the backlog item of this task says.
   - no test: the criterion is a line this pull request leaves out of Lem's own settings, and a backlog item; `git diff` of `.lem/settings.toml` shows comment lines only

## How it works

Who merges a proposed pull request, after the merge agent's read. The order of the questions is the order of `authority()` in `src/lem/model/landing/merge.py`.

```mermaid
flowchart TD
  A["The merge agent reads the pull request"] --> B{"Is it green?"}
  B -->|"no"| O["The owner reads the review and merges"]
  B -->|"yes"| C{"branch.land says owner?"}
  C -->|"yes"| O
  C -->|"no"| D{"Is the change careful?"}
  D -->|"no"| V{"What does the merge agent say?"}
  D -->|"yes"| E{"The owner said be careful, or branch.careful says owner?"}
  E -->|"yes"| O
  E -->|"no"| V
  V -->|"merge"| M["The board's server merges it"]
  V -->|"call"| O
  V -->|"a gap a builder can close, the first time"| G["A builder closes it, the checks run, a fresh merge agent reads"]
  G --> A
  V -->|"a gap again"| O
```

## Tasks

1. **The setting.** `branch.careful`, `"owner"` (Lem's default) or `"agent"`: the `Branch` struct of `src/lem/settings/team.py`, the landing's `Rules` of `src/lem/model/landing/world.py` and where they are built from the settings, `lem settings show`, the commented line that `lem init` writes for a new project (`src/lem/app/init/template.py`), and `docs/settings.md`, which `tests/unit/settings/` holds one to one with the structs. Serves criteria 4 and 3.
2. **The merge rule.** In `authority()` of `src/lem/model/landing/merge.py`, a careful proposal or shape gives the reason `CAREFUL` only when `branch.careful` is `"owner"`; the owner's own careful word (`owner_careful`) gives it always; `land = "owner"` and every other reason stay as they are. The owner list's call (`owner_reason` of `src/lem/model/owner/merging.py`) passes the setting the same way it passes `land`. The merge agent's brief (`src/lem/app/landing/merge_facts.py`) gives the setting beside `land`, so that the agent knows why `owner_merges` is null for a careful change. The proposal's actor takes the same rule: `made()` of `src/lem/model/landing/propose.py` writes `who_acts` from `merge.who` with the careful setting, in place of its own `"owner" if careful`, so that the board's timeline (`waits_for_merge` of `src/lem/board/views/timeline/moves.py`), `reconcile_queue.py` and the owner list's fallback in `authority()` (which reads `who_acts` when no `land` is passed) say who merges as `authority()` does. Unit tests of the rule with the switch on and off, and with `owner_careful`, and of `who_acts` with the switch on and off. Serves criteria 1, 2 and 3.
3. **The gap.** The merge agent may name a gap a builder can close: its review's first line stays `Verdict: call.`, and a line `Gap: SENTENCE` follows (after the base line on a moved base). A reply asks for one action. Lem records a gap only when the verdict line is `Verdict: call.` with no sentence of its own and the next line is `Gap: SENTENCE` (on a moved base, the line after the base line): a call with a reason on its verdict line (`Verdict: call. Confirm the phone layout.`) is the owner's, and its `Gap:` line is only text of the review. Beside `Base: another round` the gap is recorded too, and the new round goes first, as today: `carry.read_carries()` and `carry.moved()` carry the call and its gap onto the rebased tip, so the gap is due there as any other (the gate's pick, decision 10: criterion 5 has no exception for a moved base). On a base that did not move, Lem 0.4.3 reads the `Gap:` line as the call's why. `lem land merge-review` records the gap beside the verdict as a new key of `MergeRead` (`src/lem/records/landing/propose.py`), so that Lem 0.4.3 still reads the record as a call; when the task has no gap round yet and `owner_merges` is null but for the call, the gap is the task's session's, not the owner's: one function of `src/lem/model/landing/mergeread.py`, beside `another_round()`, says whether a gap is due, and both paths read it, as both read `another_round()` today. `phases.opened()` (so `merge.due()`, `lem land next` and the `next` of `lem land merge-review`, through `following()`) makes it a due step of the session that names a builder of the job `gap`, in place of the owner's wait; `merging.proposed_wait()` gives it to the task's session (as `RELANDS`) and `calling()` gives no review row, so "Waits for you" shows no merge for the owner while the gap is due or its builder works. The builder's commit moves the tip, and `phases.opened()` already makes a moved tip a new round: the landing runs `start` to `propose` and a fresh merge agent on the new tip. A second gap of the task is the owner's wait. The gap round is a record of its own: the due step is `lem land gap SLUG`, which writes a new key of `Landing` (`src/lem/records/landing/record.py`), the gap round with the read's tip, its sentence and the moment, and prints the builder's spawn with the gap as its job, as `lem land review` prints the review's. A gap is due only while that key is empty. `begin.again()` does not touch it, so a conflict or a moved base does not use the gap round, and `relands` does not count it; `ending.started_over()` does not clear it, so a start over does not give a second round. `lem land gap` starts the span of the builder of the close of a gap in the same write, and the gap stays the session's while that span is open and the newest read is still a call of the round's tip (review 1, finding 1): the session ends the span when the builder replies. A builder that ends with no commit leaves the tip where it was: once its span ends, the read is still a call with the key written, so it is the owner's wait, never a second builder. The new tip gets its review: the limit of two review rounds (`review_due.ROUNDS`, read by `review_cover.gone_on()` and `green.review()`) counts only the answered reviews after the gap round's moment, as `gone_on()` already counts only the full reviews after the owner's careful word, so a careful task that used both rounds before the merge agent's read still gets the full review of the gap's fix and can be green. The merge agent's brief (`skills/lem/prompts/merge.md`) says when a careful change merges and when it calls, and what a gap is; `skills/lem/stages/land.md`, step 7, says what the landing does on a gap. Unit tests of the parse and of `next`, and one journey of the gap round. The test of the two releases (`AGENTS.md`, "A change of the form of a record"): a landing of Lem 0.4.3's form, a `MergeRead` with no gap and a `Landing` with no gap round, reads in the new code; and the landing the new code writes after a gap's read and `lem land gap` holds every key that 0.4.3's `MergeRead` and `Landing` read, with `verdict` still `"call"`. Serves criteria 2 and 5.
4. **The list of what merged.** A careful change that the merge agent merged puts one row "Read what merged" into the owner's list (`lem waiting` and the board's "Waits for you"), with the merge agent's review, until his "Seen" on the board or in a session clears it. The task is `landed`, so the row is a kind of its own in `rows_of()` of `src/lem/model/owner/waiting.py`, made before the stop for an ended task, from the record: the landing's merge `by` the merger, the careful call, and no Seen yet. "Seen" writes a new key of `Landing`, its moment. The review it shows is the one the merge followed (the gate's pick, decision 11: criterion 6 shows the review of the read that merged): each read keeps its own review file, its path a new key of `MergeRead` beside `brief`, and the row's card shows the file of the read the merge record names, by its tip and base tree, for a landed task (`src/lem/board/views/panel/review.py:review()` asks for `open` today). `merge-review.md` stays the newest read's text, as today. `act()` of `src/lem/app/landing/mergeread.py` writes the read's file before the record (today the record goes first), so a stop between the two leaves a file that no read names, and the read is due again. Retention keeps the review while the row waits: `src/lem/store/retention/rules.py` calls a landed task with an unseen row `young`, so the 30 days of `state.keep_days` (`KEEP_DAYS` of `src/lem/settings/shared.py`) start at his Seen. The test of the two releases: a landed landing of 0.4.3's form, with no Seen and no review key on its reads, reads in the new code, and the one the new code writes after "Seen" holds every key that 0.4.3's `Landing` and `MergeRead` read. Serves criterion 6.
5. **The words.** The bullet of 2026-11-20 in `docs/rulings/rulings.md` takes his ruling of 2026-11-30; `docs/merge.md` (its chart too), `docs/flow.md`, `docs/pull-request.md`, `docs/features.md`, `docs/index.md`, the "One merge" and "What must not go wrong" parts of `skills/lem/SKILL.md`, step 8 of `skills/lem/stages/land.md` (its `merger-rule` refusal "for a careful request"), the two places of `skills/lem/stages/init.md` that say the merge agent calls the owner for a careful change, the setup page's line in `skills/lem/assets/handover.html`, and the comment over `land` in Lem's `.lem/settings.toml` say the new rule; a backlog item says that the first commit after the release that reads the key adds `careful = "agent"` to Lem's `.lem/settings.toml`. Serves criteria 7 and 8.

## Plan talk

Who argued the plan, in the order they sat:

- the reviewer: Codex, GPT 6.2 Sol at high (its pane's status line), the seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`; another family than the defender.
- the defender: Claude Code, Opus 5.5 at high (its pane's status line).

Six turns, eight questions, all in the reviewer's first list.

The list, as the reviewer numbered it:

1. **Who owns the first gap after Lem records the review?** `lem land next` (through `following()`) and the owner's list (`merging.proposed_wait()`, `merges.merge_rows()`) read two paths, so a change of `next` alone starts a builder and still asks the owner to merge. Settled: one function beside `mergeread.another_round()`, read by `phases.opened()` and by `proposed_wait()`/`calling()` (Task 3). Settled by the two, not checked by the review.
2. **Does the new tip get its full review after the gap fix?** With two review rounds used, `review_cover.gone_on()` holds and `green.review()` makes the new proposal not green. Settled: the two-round limit counts only the reviews after the gap round's moment (Task 3). Settled by the two, not checked by the review.
3. **What uses the task's one gap round?** `begin.again()` counts a conflict or a moved base in `relands`; `ending.started_over()` clears `reads`; a builder with no commit leaves the first gap's read in place. Repaired: the gap round is a key of `Landing`, written by `lem land gap SLUG` (Task 3). The repair held: a session that stops after the key and before the builder starts sends the first gap to the owner with no builder run, where `app/landing/review.py` (`briefed`, `taken`) records a review's attempt only after its reply. A design choice: the defender's position, the owner's wait with the review that names the gap, today's state, in a window of one tool call; the reviewer's, criterion 5 asks the first gap to reach a builder. Step 5 logged decision 9: the gate judged it cheap, and the plan's rule stays (the round counts when `lem land gap` writes its key).
4. **What does a gap mean when the same review also asks for another action?** Repaired: a reply asks for one action, and Lem records a gap only beside a bare `Verdict: call.` and, on a moved base, `Base: safe` (Task 3). The repair held: `carry.read_carries()` and `carry.moved()` carry the `call` of a `Base: another round` read over a clean rebase and drop the base call, so no fresh merge agent names the gap again, and the repair's sentence that one does is false. A design choice: the gap dropped beside `Base: another round` (the owner's call after the round), against the gap kept beside it and carried with the verdict. Step 5 logged decision 10: the gate judged it checkable by criterion 5, which has no exception for a moved base, and the plan took the reversed decision: the gap is kept and carried (Task 3).
5. **What keeps the review available until Seen?** Repaired (Task 4): a row kind of its own for a landed task, a Seen key of `Landing`, the card for a landed task, `merge-review.md` written before the record, and retention that calls a landed task with an unseen row `young`. The retention part closed as a layer over the owner's pick A1 and criterion 6. The write order held: with both writes done, a `merge` read on base tree A, a `call` read with `Base: safe` on base B, and a revert back to tree A, `mergeread.latest()` picks A's verdict and the row reads B's `merge-review.md`. A design choice: the defender's position, the input needs a moved base and a revert to the very tree, and the row shows a later read of the same tip; the reviewer's, the row must show the review the merge followed. Step 5 logged decision 11: the gate judged it checkable by criterion 6, and the plan took the reversed decision: each read keeps its own review file, named in `MergeRead`, and the row shows the file of the read that merged (Task 4).
6. **Which actor does the proposal record before the merge agent reads it?** `propose.made()` writes `who_acts="owner"` for every careful proposal. Settled: `who_acts` comes from `merge.who` with the careful setting (Task 2). Settled by the two, not checked by the review.
7. **Which instructions describe the new rule at the point of use?** Settled: Task 5 names step 8 of `stages/land.md`, two places of `stages/init.md` and `assets/handover.html`. Settled by the two, not checked by the review.
8. **Which check proves that both releases can read the records?** Settled: Tasks 3 and 4 carry the test of the two releases for `MergeRead` and `Landing`. Settled by the two, not checked by the review.

Each mechanism a repair added, with the decision it sits on and the reviewer's word:

- the review rounds counted from the gap round (question 2): a layer over "The full review stays for a careful change", which cites the owner's C1 and criterion 5; closed.
- the gap round's key of `Landing` and the step `lem land gap` (question 3): at the cause, on "One gap round for each task" (criterion 5); held, a design choice that the gate kept (decision 9).
- the review file of each read, a key of `MergeRead` (decision 11, after the talk): on criterion 6; not argued in the talk.
- the retention of a landed task with an unseen row (question 5): a layer over "The list is one row for each careful merge" (the owner's A1) and criterion 6; closed.

Raised, not argued: `app/landing/merge_brief.py:FOLLOW` still asks for a reason on the verdict line, and Task 3 takes a gap only when that line has none (the merge agent's brief and its follow line).

No addition was refused as unpriced.

What changed in the plan, by question and by task: Task 2 took question 6; Task 3 took questions 1, 2, 3, 4 and 8, and decision 10; Task 4 took questions 5 and 8, and decision 11; Task 5 took question 7.

## Decisions of the plan

- **The list is one row for each careful merge in "Waits for you".** The owner's pick A1 on 2026-11-30; the review is not posted on the merged pull request (his A2 was not taken).
- **A key of its own, `branch.careful`, and not a third value of `branch.land`.** `land` keeps its two values and its meaning, "who merges"; `careful` says only who merges a careful change, and `land = "owner"` wins over it. Either form makes Lem 0.4.3 refuse the settings file (a probe of both on 2026-11-30: "branch.careful is no key of [branch]", and "Invalid enum value 'careful'"), so the form does not change the release path.
- **The owner's own careful word still makes him merge.** `/lem be-careful` says "a person merges it whatever the settings say" (`skills/lem/stages/correct.md`); his answer C1 is about the call that Lem and its agents make, not about his own word.
- **The full review stays for a careful change.** His option says so in its first sentence.
- **One gap round for each task.** Without a bound, a merge agent that names a new gap at each read sends the task to a builder again and again, and the owner never hears of it; the second gap calls him, as a merge agent's call does today. It costs a small task nothing: a task with no gap never meets it.
- **The gap is a line beside `Verdict: call.`, not a third verdict.** `MergeRead.verdict` keeps its two values, so that a record the new release writes still reads in Lem 0.4.3 ("A change of the form of a record … takes two releases", `AGENTS.md`).
- **Lem's own switch waits for the release.** The probe above shows that the line breaks every `lem` command of this repository while Lem 0.4.3 is installed.

## What it will not verify

- A real careful task of this repository merged by the merge agent: that needs the release and the line of criterion 8, after this pull request.
- That the merge agent tells a gap from a call well: its brief says it, and a real task shows it.
