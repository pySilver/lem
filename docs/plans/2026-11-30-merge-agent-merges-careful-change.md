# The merge agent merges a careful change it finds right

careful: yes, because the task changes who merges a careful change ("The landing lets through a change that should not land: … one a person should merge"), adds a setting that says who merges ("Lem reads a project's settings wrong: … who lands"), and changes the owner's ruling of 2026-11-20 ("A change bends a ruling of the owner"), on his answer C1 of 2026-11-30.

## Acceptance criteria

Size: full, because the merge rule, the settings, the merge agent's brief and verdict, the landing, the board and the docs all change.

1. In a repository whose settings say `careful = "agent"` under `[branch]`, a careful pull request that is green and that the merge agent finds right is merged by the merge agent, and the owner is not called for it.
   1. The task `serve-restart-verb` is careful, and its settings say `land = "agent"` and `careful = "agent"`.
   2. Its landing gives it the project's full review set, as for every careful change, and its pull request is green.
   3. The merge agent reads it and writes `Verdict: merge.`
   4. The board's server merges it within a minute, and "Waits for you" shows no "Read the merge review" for it.
2. With `careful = "agent"`, the merge agent still calls the owner for a careful change in three cases: a look that only he can give, a criterion that must change, or a change that is not what he asked for. A pull request that is not green calls him as today, careful or not.
   1. The careful task `board-colors` is green, and its criterion says the board reads well on a phone.
   2. The tests cannot show how the page looks on a phone, so the merge agent writes `Verdict: call.` and names that look.
   3. "Waits for you" shows "Read the merge review" for it, the review names the one look it needs, and nothing merges until the owner merges it, on the board or with `/lem land`.
3. Where the settings do not say `careful = "agent"`, a careful change calls the owner as today. `land = "owner"` makes the owner merge every task whatever `careful` says, and the owner's own word that a task is careful (`/lem be-careful`) makes him merge that task whatever the settings say.
   1. A repository has no `careful` line under `[branch]`.
   2. Its careful task is green, and the merge agent finds it right.
   3. The merge waits for the owner, with the why "the request is careful: the owner merges it".
4. `lem settings show` prints `branch.careful`, its value and the file it came from; with no line, the value is `"owner"`, from Lem's default.
5. A gap in a careful change that a builder can close, such as a missing test, goes to a builder once, and then a fresh merge agent reads the new tip; a second gap in the same task calls the owner.
   1. The careful task `serve-restart-verb` is green, and its settings say `careful = "agent"`.
   2. The merge agent finds the change right but names a missing test of the new verb as a gap a builder can close.
   3. A builder adds the test on the task's branch, the checks run on the new tip, and the pull request is updated.
   4. A fresh merge agent reads the new tip, finds it right, and the board's server merges it.
   5. Had the second merge agent named another gap, it would have called the owner.
6. After the merge agent merges a careful change, "Waits for you" shows one row for each merged careful change, "Read what merged", with the merge agent's review and each of its notes; the owner's "Seen" clears that row, and a change that is not careful gets no such row, as today.
   1. The merge agent merges the careful task `serve-restart-verb` at 03:10.
   2. At 08:30 the owner opens the board, and "Waits for you" shows "Read what merged: serve-restart-verb", with the review that says the change is right and its one note.
   3. He presses "Seen", and the row goes.
7. The owner's ruling of 2026-11-20 in `docs/rulings/rulings.md` ("A fresh merge agent reads every proposed task, and merges it or calls him.") says his ruling of 2026-11-30 in its words, and the docs that say who merges a careful change say the new rule.
8. Lem's own `.lem/settings.toml` says `careful = "agent"` from the first commit after the release that reads the key, and this pull request does not write that line, because Lem 0.4.3 refuses the whole settings file when `[branch]` holds a key it does not know.
   1. This pull request merges to `main` with no `careful` line in Lem's `.lem/settings.toml`.
   2. The owner's Mac still runs Lem 0.4.3, and every `lem` command in Lem's repository still works.
   3. The release that reads `branch.careful` ships, and the next commit adds `careful = "agent"`, as the backlog item of this task says.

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
3. **The gap.** The merge agent may name a gap a builder can close: its review's first line stays `Verdict: call.`, and a line `Gap: SENTENCE` follows (after the base line on a moved base). A reply asks for one action. Lem records a gap only when the verdict line is `Verdict: call.` with no sentence of its own, the next line is `Gap: SENTENCE`, and on a moved base the base line is `Base: safe`: a call with a reason on its verdict line (`Verdict: call. Confirm the phone layout.`) is the owner's, and its `Gap:` line is only text of the review; `Base: another round` goes first, as today, and the fresh merge agent of the new round names the gap again if it is still there. On a base that did not move, Lem 0.4.3 reads the `Gap:` line as the call's why. `carry.moved()` carries the gap with the verdict over a clean rebase. `lem land merge-review` records the gap beside the verdict as a new key of `MergeRead` (`src/lem/records/landing/propose.py`), so that Lem 0.4.3 still reads the record as a call; when the task has no gap round yet and `owner_merges` is null but for the call, the gap is the task's session's, not the owner's: one function of `src/lem/model/landing/mergeread.py`, beside `another_round()`, says whether a gap is due, and both paths read it, as both read `another_round()` today. `phases.opened()` (so `merge.due()`, `lem land next` and the `next` of `lem land merge-review`, through `following()`) makes it a due step of the session that names a builder of the job `gap`, in place of the owner's wait; `merging.proposed_wait()` gives it to the task's session (as `RELANDS`) and `calling()` gives no review row, so "Waits for you" shows no merge for the owner while the gap is due. The builder's commit moves the tip, and `phases.opened()` already makes a moved tip a new round: the landing runs `start` to `propose` and a fresh merge agent on the new tip. A second gap of the task is the owner's wait. The gap round is a record of its own: the due step is `lem land gap SLUG`, which writes a new key of `Landing` (`src/lem/records/landing/record.py`), the gap round with the read's tip, its sentence and the moment, and prints the builder's spawn with the gap as its job, as `lem land review` prints the review's. A gap is due only while that key is empty. `begin.again()` does not touch it, so a conflict or a moved base does not use the gap round, and `relands` does not count it; `ending.started_over()` does not clear it, so a start over does not give a second round. A builder that ends with no commit leaves the tip where it was: the read is still a call with the key written, so it is the owner's wait, never a second builder; a session that stops after `lem land gap` finds the same. The new tip gets its review: the limit of two review rounds (`review_due.ROUNDS`, read by `review_cover.gone_on()` and `green.review()`) counts only the answered reviews after the gap round's moment, as `gone_on()` already counts only the full reviews after the owner's careful word, so a careful task that used both rounds before the merge agent's read still gets the full review of the gap's fix and can be green. The merge agent's brief (`skills/lem/prompts/merge.md`) says when a careful change merges and when it calls, and what a gap is; `skills/lem/stages/land.md`, step 7, says what the landing does on a gap. Unit tests of the parse and of `next`, and one journey of the gap round. The test of the two releases (`AGENTS.md`, "A change of the form of a record"): a landing of Lem 0.4.3's form, a `MergeRead` with no gap and a `Landing` with no gap round, reads in the new code; and the landing the new code writes after a gap's read and `lem land gap` holds every key that 0.4.3's `MergeRead` and `Landing` read, with `verdict` still `"call"`. Serves criteria 2 and 5.
4. **The list of what merged.** A careful change that the merge agent merged puts one row "Read what merged" into the owner's list (`lem waiting` and the board's "Waits for you"), with the merge agent's review, until his "Seen" on the board or in a session clears it. The task is `landed`, so the row is a kind of its own in `rows_of()` of `src/lem/model/owner/waiting.py`, made before the stop for an ended task, from the record: the landing's merge `by` the merger, the careful call, and no Seen yet. "Seen" writes a new key of `Landing`, its moment. The row's card shows `merge-review.md` for a landed task (`src/lem/board/views/panel/review.py:review()` asks for `open` today). The review it shows is the one the merge followed: `act()` of `src/lem/app/landing/mergeread.py` writes `merge-review.md` before the record (today the record goes first), so a stop between the two leaves a newer file and no verdict, and the read is due again. Retention keeps the review while the row waits: `src/lem/store/retention/rules.py` calls a landed task with an unseen row `young`, so the 30 days of `state.keep_days` (`KEEP_DAYS` of `src/lem/settings/shared.py`) start at his Seen. The test of the two releases: a landed landing of 0.4.3's form, with no Seen, reads in the new code, and the one the new code writes after "Seen" holds every key that 0.4.3's `Landing` reads. Serves criterion 6.
5. **The words.** The bullet of 2026-11-20 in `docs/rulings/rulings.md` takes his ruling of 2026-11-30; `docs/merge.md` (its chart too), `docs/flow.md`, `docs/pull-request.md`, `docs/features.md`, `docs/index.md`, the "One merge" and "What must not go wrong" parts of `skills/lem/SKILL.md`, step 8 of `skills/lem/stages/land.md` (its `merger-rule` refusal "for a careful request"), the two places of `skills/lem/stages/init.md` that say the merge agent calls the owner for a careful change, the setup page's line in `skills/lem/assets/handover.html`, and the comment over `land` in Lem's `.lem/settings.toml` say the new rule; a backlog item says that the first commit after the release that reads the key adds `careful = "agent"` to Lem's `.lem/settings.toml`. Serves criteria 7 and 8.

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
