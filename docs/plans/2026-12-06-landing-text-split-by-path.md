# The landing text, split by path

careful: yes, because "The landing lets through a change that should not land: one the checks or the review did not pass, one a person should merge, or one aimed at a protected branch": a rule of `skills/lem/stages/land.md` that task 1 moves into a part that no step names on its path, or drops, is a rule the session that lands a task never reads.

## Acceptance criteria

Size: full, because the rules of the landing move into several files, and other texts, tests and code comments point into them.

1. A landing that meets no stop reads only `skills/lem/stages/land.md`, and that file holds fewer than 9,000 words (13,506 at `087c87363`).
   1. A fast-track task is `ready`, and its checks pass at their first run.
   2. Its one read leaves no must-fix, and its pull request opens green.
   3. The merge agent says `Verdict: merge.`, the board's server merges it, and the session cleans up.
   4. The session read `land.md` and no part of the landing: no repair, no new round, no merge of the owner's.
2. Each part of the landing that only one path needs is a file beside `land.md`, and the step that chooses that path names the file in one line: a red run of the checks at step 4 names the file of the repairs, a merge that waits for the owner at step 7 names the file of the owner's merge, and a new round of an open task (another round on a moved base, a gap, a merge refused for a moved base or a moved tip) names the file of the new round.
3. No rule of the landing is lost or changed by the split: each sentence of `land.md` at `087c87363` is in exactly one of the new files with the same words, or is a sentence the split removes because it repeats another one or only pointed at a moved paragraph, and the report lists each such sentence with the one that keeps its rule.
4. The word table holds the split: `tests/unit/texts/word_limits.toml` has one line for `land.md` and one for each new part, each at its file's count, their sum is at or under 13,506, and the table's `total` does not go up.
5. Each text that points at a moved part names its new file: a stage file, a prompt, a harness file, a shipped skill, `docs/rulings/history.md`, a code comment of `src/lem/` and a test of `tests/` that reads a sentence of the landing. A pointer by step number to a step that stays in `land.md` stays as it is: `stages/land.md`, step 6, still finds `propose`.

## How it works

The session reads `land.md` for every landing, and a part only on the path that needs it.

```mermaid
flowchart TD
  A["The session starts the landing: land.md"] --> B{"A step stops for a repair?"}
  B -->|"no"| C{"The merge waits for the owner?"}
  B -->|"yes: a conflict at base, a red run, a must-fix, a refusal"| R["land-repair.md"]
  R --> C
  C -->|"no"| D{"An open task lands again?"}
  C -->|"yes"| O["land-owner.md"]
  O --> D
  D -->|"no"| E["The server merges, the session cleans up: land.md"]
  D -->|"yes: another round, a gap, a moved base, a refused merge"| G["land-again.md"]
  G --> E
```

## Tasks

1. **The split.** Move each part of `skills/lem/stages/land.md` that a landing with no stop does not need into one of three files beside it, and name each file in one line at the step that chooses its path, in the form step 3 uses for `stages/polish.md` ("read `stages/polish.md` now and follow it"). The nine steps keep their numbers and their bold names in `land.md`, so that a pointer by step number in another text still finds its step. A landing with no stop is the path of criterion 1, on either track: `start`, `base` with no refusal, the polish pass on the standard track, `checks` that pass, a review with no must-fix and its `file` of the defects outside the change, `propose` with no refusal, the merge agent's `merge` that the board's server runs, and step 9. The three parts, each a whole text for the session that reads it:
   - `skills/lem/stages/land-repair.md`: a step that stops for a repair, before the pull request is proposed: the refusals of `base` (a conflict and its builder, a failed setup, `git-refused`, `merge-only`, `rebase-in-progress`, `rebase-again`, `teammate`), a red or refused run of the checks (the repair builder, the limit of two builders, a red base and its repair task, `contract-moved`, "stop the checks"), a review's must-fix and its builder, a review with nobody who answered, `jev-over` at `read`, and the refusals of `propose` (`no-bar-call`, `jev-over`, `breaker`, `event-document`, `plan-talk`, `criteria-silent`, `own-item`).
   - `skills/lem/stages/land-owner.md`: the merge that is the owner's: the wait for him at step 7 with the explainer page, his word to merge at step 8 (`--by owner`, `inbox_tip`, his standing approval, its end and its return), the front of the merge line, and the refusals of a merge that go back to him (GitHub's line, `intent`, `target`).
   - `skills/lem/stages/land-again.md`: an open task that lands again: step 1's new landing of an `open` task and the start over, step 7's `Base: another round.`, the gap round, a second answer that cannot be recorded on a moved base (recorded as `another round`), a read carried over a new proposal, and the refusals of step 8 that start a round or a new read (`behind`, a conflict GitHub names for the merge agent's merge, `base`, `tip`, `checks-changed`).
   A part holds only what the session meets after the step that names the part chose its path. So two rules of step 7 and step 8 stay in `land.md`, since the first read of a first proposal and any merge meet them: the answer with no verdict on a base that did not move (the agent started once more on the same brief, and a second such answer or a second `--no-answer` recorded as a read that calls the owner, which step 7's line then sends to `land-owner.md`), and the paragraph of a merge on a moved base that a safe read covered and of `uncovered`, which `lem land merged` and `clean` give after any merge (question 1 of the plan talk).
   A paragraph that two parts need stays in `land.md`, and a paragraph that names a code no part takes stays where it is; the builder's report lists each such paragraph with why. Each part opens with one sentence that says when the session reads it, and names the step of `land.md` it comes back to. The cuts that keep the sum (criterion 4) take only sentences that repeat another sentence of the landing, or that pointed at a paragraph the split moved and now point at its file; no rule's words change. A script in the task directory (not committed) splits the base's `land.md` and the new files into sentences and lists each base sentence that is in none of the new files, and each new sentence that was in no base file; the report gives its output, and each listed sentence with the one that keeps its rule or the pointer it became. Update `tests/unit/texts/word_limits.toml` (one line for each of the four files at its count, and no line for a file that is gone), and make each test that reads a moved sentence read the file that holds it now: `tests/unit/texts/test_landing_texts.py`, `tests/unit/texts/test_feature_texts.py`, `tests/unit/cli/test_lines.py`, `tests/unit/guides/test_close.py`. Add one case to `tests/unit/texts/test_landing_texts.py` that each `stages/land-*.md` file is named in `land.md`, and that `land.md` holds fewer than 9,000 words. Serves criteria 1 to 4. Files: `skills/lem/stages/land.md`, `skills/lem/stages/land-repair.md`, `skills/lem/stages/land-owner.md`, `skills/lem/stages/land-again.md` (new), `tests/unit/texts/word_limits.toml`, the four test files above.
2. **The pointers.** Each text that points at a paragraph task 1 moved names its new file, with the same words around it: the stage files, prompts and harness files of `skills/lem/`, `skills/lem-linear/SKILL.md`, `skills/lem-github/SKILL.md`, `docs/rulings/history.md` (its "Kept in one place" lines that name `land.md` with a step whose paragraph moved), and the comments and docstrings of `src/lem/` that name `stages/land.md` (`app/landing/propose.py`, `app/landing/clean_done.py`, `cli/land/explainer.py`, `model/landing/green.py`, `model/landing/review_due.py`, `model/landing/green_review.py`, `model/task/item_kept.py`, `model/decisions/breaker.py`). A string the app prints that names `stages/land.md` with a moved paragraph names the new file, and a test that holds that string follows it. A pointer by step number to a step whose paragraph stays in `land.md` stays as it is. The plans of `docs/plans/` and the items of `docs/backlog/` are records of their day and stay; so does `tests/ledger/`, the ledger of the old Lem at `bf6d2836`. Serves criterion 5. Files: the texts above that name a moved paragraph, found by `grep -rn "land\.md"` over `skills/`, `agents/`, `docs/rulings/`, `src/` and `tests/unit/` after task 1.

## Decisions

- **The nine steps stay in `land.md` with their numbers.** About 40 pointers in other texts and code comments name `stages/land.md` with a step number (`grep -rho` over `skills/`, `agents/`, `docs/`, `src/`, 2026-12-06). A step that keeps its number and its bold name keeps each of them true, and only a pointer to a moved paragraph changes (task 2).
- **Three parts, named `land-` and the path.** A part is read on its path's first stop, so each part holds one path whole: the repairs before the pull request, the owner's merge, and the new round of an open task. The prefix keeps the parts beside `land.md` in a listing of `stages/`, where every other file is a subcommand or a path of another stage. `stages/conflict.md` and `stages/polish.md` stay as they are: each is a path that `land.md` names already.
- **The words that pay for the pointer lines come from repeated sentences.** The table's `total` and `land.md`'s line hold the sum at 13,506 (`docs/rulings/rulings.md`, "A text for agents grows past its limit ... only on the owner's word; a repair that adds a sentence removes one"). Each part's opening sentence and each pointer line adds words, so the split removes as many: a sentence that says a rule another sentence of the landing says already, or a pointer that the move made empty. This refines decision 1 of the task record (shortening the landing's rules is out of scope): the rules keep their words, and the report lists each cut.
- **A "stop" is any step that does not go on to the next one by itself.** A refusal, a red run, a must-fix, a wait for the owner and a new round each are a stop; the `file` of the defects outside the change and the board's server's merge are not, since a green landing meets them.
- **The task `no-checks-block-links-thread` edits step 1 too.** It changes the line of `blocked: no checks`, which stays in `land.md` (step 1, a stop with no part of its own: one line to the owner). Whichever lands second meets a conflict at its rebase, which the landing settles (`stages/new.md`, step 7).

## What this plan does not verify

- That a real landing reads the right part at each stop. Only real tasks show it; criterion 3's sentence list and the review are what this task can check.
- The word count a session reads on each other path: only criterion 1's path is counted.
