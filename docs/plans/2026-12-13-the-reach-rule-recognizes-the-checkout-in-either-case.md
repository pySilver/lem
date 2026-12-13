# The reach rule recognizes the checkout in either case

careful: yes, because the change is the guard of the topic "A builder or a lead works outside its brief: it edits the main checkout, another task's worktree or a branch it does not own", and of Lem's own records of a task ("A task's record is lost or wrong"); a defect in it lets an agent's write through.

## Acceptance criteria

Size: full, because the one rule of where an agent may write is read in two places, the edit tools and git, and each place gets the same fix.

1. On a volume where letter case does not tell two names apart, an edit tool's write to a file of the main checkout through a path in another case is refused, as with the path in its own case: a builder of the task `gift-note-in-export`, whose main checkout is `/tmp/w/repo`, that writes `/tmp/w/REPO/README.md` is refused with the same reason as for `/tmp/w/repo/README.md`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_reach.py::test_an_edit_of_the_main_checkout_in_another_case_is_refused_alike` in `tests/unit/hooks/test_reach.py`
2. A new file in an existing folder of the main checkout, written through a path in another case, is refused the same way: `/tmp/w/REPO/docs/new-note.md`, where `docs/` exists and `new-note.md` does not, is refused.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_reach.py::test_a_new_file_of_the_main_checkout_in_another_case_is_refused` in `tests/unit/hooks/test_reach.py`
3. On a volume where letter case does not tell two names apart, an edit tool's write of Lem's own records of the task (its `task.json`, its `.jsonl` journals and its `.lock` files) is refused through a path or a file name in another case: `/tmp/w/REPO/.lem/state/tasks/gift-note-in-export/task.json`, `Task.JSON` and `sessions.JSONL` there are refused, and another file of that folder, such as `notes.md`, stays writable, as it is today.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_reach.py::test_lems_records_of_the_task_in_another_case_are_refused` in `tests/unit/hooks/test_reach.py`
4. A git command that changes a repository, such as commit, checkout, reset, branch deletion or push, is refused when it points at the main checkout or at another task's worktree through a path in another letter case, the same as when the path is in its own case; a command that only reads, like status, goes through:
   1. `git -C /tmp/w/REPO commit -m x` is refused.
   2. `cd /tmp/w/REPO/.lem/worktrees/invoice-dates && git commit -m x` is refused.
   3. `git -C /tmp/w/REPO status` goes through, since it changes nothing.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_reach.py::test_a_git_change_of_another_checkout_in_another_case_is_refused` in `tests/unit/hooks/test_reach.py`
5. The task's own worktree, named in another case, stays the agent's: a write of `/tmp/w/REPO/.lem/worktrees/gift-note-in-export/src/app.py` goes through, and so does `git -C /tmp/w/REPO/.lem/worktrees/gift-note-in-export commit -m x`.
   - no test: its break (the task's own worktree, named in another case, still refused as OTHER, or refused by an edit) lets no write through and reaches no topic; the cases of criteria 1 and 4 run the same look on the same fixture and fail on a fault, and the builder checked its two inputs once as the clean pass {}.
6. On a volume where letter case tells two names apart, `/data/Repo` is a different folder from the checkout at `/data/repo`, so this rule does not stop a write of `/data/Repo/notes.md`.
   - no test: this Mac's temporary folder does not tell case apart, and a disk image made in a test leaves a mounted volume behind on a failure; it holds by construction (sameness by device and file number names one folder), and its break would refuse more, which reaches no topic.

## How it works

A place is the checkout, the task's worktree or the task's folder when its path names that folder, or when the folder that the path names, or the nearest folder above it that exists, is that same folder on the disk (the same device and the same file number). The name in another case is the same folder on a volume that does not tell case apart, and another folder on one that does.

```mermaid
flowchart TD
  A["An agent writes a path"] --> B{"Its text is under the checkout?"}
  B -->|"yes"| D["Under the checkout"]
  B -->|"no"| C{"It, or the nearest folder above it that exists, is the checkout's folder on the disk?"}
  C -->|"yes"| D
  C -->|"no"| E["Outside the checkout: it goes through"]
  D --> F{"Under the task's worktree, the same two ways?"}
  F -->|"yes"| G["It goes through"]
  F -->|"no"| H["Refused, but for a file of the task's folder that is not Lem's record"]
```

The text and the chart above are the approved criteria's explainer, and they stop too early: the nearest folder above the path that exists is where the look at the disk starts, not where it ends. The rule compares that folder and each folder above it, up to `/`, with the checkout (and with the task's worktree and its folder). Criterion 2 needs it: for `/tmp/w/REPO/docs/new-note.md` the nearest folder that exists is `REPO/docs`, which is not the checkout's folder, and only `REPO` one step up is. Criterion 3 needs it too: for `REPO/.lem/state/tasks/gift-note-in-export/task.json` the nearest folder is the task's folder, and `REPO` is three steps up.

## Tasks

1. **The reach rule compares folders by what they are on the disk** (criteria 1 to 6). Tests first: a red test of criteria 1 to 4 tells the builder what to make, on the fixtures of `tests/unit/hooks/reach_world.py` in a temporary folder.
   - `src/lem/hooks/reach_place.py`: `inside(path, folder)` holds when the text matches, as now, or when `path`, or any folder above it that exists, from the nearest one up to `/`, is the same file as `folder` (the walk goes on past the nearest existing folder: see "How it works") (`os.stat` device and file number, `os.path.samestat`); `kind_of` compares the checkout of the place with `task.main`, and its own checkout with the task's worktree, by the same test of sameness and not by text. The docstring says why.
   - `src/lem/hooks/reach_edit.py`: `recorded` reads the file's name with no regard to case (`casefold`), so that `Task.JSON` and `sessions.JSONL` are Lem's records too.
   - `docs/backlog/the-reach-rule-compares-checkout-paths-as-case-sensitive-text.md`: removed, since this task does the item's whole work.
   - two facts of today's code, read on 2026-12-13: `git commit` in another task's worktree named in another case (criterion 4, example 2) is refused today already only while the session's folder, `CLAUDE_PROJECT_DIR`, names the main checkout in its own case: `where.checkout_of` reads the main checkout from the `gitdir:` line of the worktree's `.git` file (`where.common_dir`), in its own case, and `task_of` takes `task.main` from `CLAUDE_PROJECT_DIR` as written. With `CLAUDE_PROJECT_DIR=/tmp/w/REPO`, `task.main` takes the case `REPO`, the other worktree's checkout read from its `gitdir` file is `/tmp/w/repo`, and `kind_of` calls the place `OUTSIDE`, so the commit goes through today (the reviewer's run in the plan talk, question 4). The fix holds for both, since sameness on the disk does not care which side carries which case. And `git commit` in the task's own worktree named in another case (criterion 5) is refused today as `OTHER`, since `kind_of` compares the worktree's path as text. So criterion 5 is a change too, and the case of example 2 of criterion 4 with the session's folder in its own case holds on the base.
   - a folder that does not stat (`folder` gone, or a worktree before its make) is no match, and the look returns False there and never raises: an `OSError` out of the rule faults the guard, and `reach.faulted` lets the call through with a warning.
   - criterion 5: no test, because its break (the task's own worktree, named in another case, still refused as `OTHER`, or refused by an edit) lets no write through and reaches no topic. A fault of the new look on that path would pass the call with a warning, but the cases of criteria 1 and 4 run the same look on the same fixture (`inside` of the task's worktree in `reach_edit.free`, and `kind_of`'s compare with the worktree for `git -C /tmp/w/REPO commit`) and fail on a fault, since a fault turns their refusal into a pass. The builder checks criterion 5 once on the fixture of `tests/unit/hooks/reach_world.py` (the edit of `REPO/.lem/worktrees/gift-note-in-export/src/app.py` and `git -C REPO/.lem/worktrees/gift-note-in-export commit -m x`) and writes the hook's two answers into its report: each is the clean pass `{}`, with no `systemMessage` of a fault.
   - the tests, by the tester: cases in `tests/unit/hooks/test_reach.py` for criteria 1 to 4, each in a disposable folder, criterion 2 also with a new file in a folder that does not exist yet (`REPO/newdir/note.md`, from the developer persona's second read), criterion 4's example 2 also with the session's folder in the other case (`CLAUDE_PROJECT_DIR=/tmp/w/REPO`, and `cd /tmp/w/REPO/.lem/worktrees/invoice-dates && git commit -m x`), the form of that example that goes through on the base; a case skips with its reason when the temporary folder's volume tells case apart, since there the path in another case names no checkout.

## Plan talk

Who argued the plan:

- the reviewer: Codex, GPT 6.3 Astra at high, as its pane's status line showed (the seat
  `codex/gpt-6.3-astra:high`, from `.lem/settings.toml`); one reviewer sat, with no stand-in.
  Another family than the defender's.
- the defender: Claude Code, Opus 5.5 at high, as its pane's status line showed.

The say-back agreed with the criteria and with the code (`reach_edit.free` by text prefix,
`reach_place.kind_of` by text, `where.checkout_of` keeping the case it is given), so there was no
question 1. Six turns: the reviewer's list, the defender's repairs, the reviewer's holds, the
defender's refutations, the reviewer's answers, the defender's close.

The list, as the reviewer gave it:

2. **"How it works" stops at the nearest existing folder.** For `REPO/docs/new-note.md` the
   nearest folder that exists is `REPO/docs`, which is not the checkout, so the text and the chart
   send that write outside, while Tasks 1 walks on to `REPO` (`reach_edit.free`,
   `path_refusal`); the same for the task's `task.json`. Repaired in 0352c39d8: a paragraph under
   the chart says the look starts at the nearest existing folder and walks up to `/`, and the
   Tasks bullet for `inside` says the same. The reviewer held the repair's count ("three steps"
   from the task folder to `REPO`; it is four: tasks, state, .lem, `REPO`); the defender refuted
   that the count changes the rule, which both texts state as the walk to `/`. Settled, `closed`:
   settled by the two, not checked by the review. The count is four.
3. **Nothing verifies criterion 5.** Tasks 1 gave cases to criteria 1 to 4 only; a fix of the
   main compare alone in `kind_of` leaves the task's own commit in another case at `OTHER`, and
   `reach.faulted` passes a call with a warning, so a pass must be a clean one. Repaired in
   9243af20d: a folder that does not stat is no match and the look never raises; criterion 5 gets
   `no test` with its reason (its break lets no write through), and the builder checks its two
   inputs once on the fixture and reports both answers as the clean `{}`. The reviewer held it,
   `layer over` decision 3 (a relative path from the worktree as cwd gives a clean `{}` on the
   base too); the defender refuted it with criterion 5's absolute inputs. Settled, `closed, layer
   over` decision 3: settled by the two, not checked by the review.
4. **The base result of criterion 4's example 2 depends on the session's folder.** `task_of`
   takes `task.main` from `CLAUDE_PROJECT_DIR` as written: with `CLAUDE_PROJECT_DIR=/tmp/w/REPO`
   the base calls the other worktree `OUTSIDE` and the commit goes through (the reviewer's run).
   Repaired in 9a4d8bee6: the fact line names its premise, and the tester gets the case of example
   2 with `CLAUDE_PROJECT_DIR=/tmp/w/REPO`, red on the base. The reviewer held the repair's name
   for the file the case comes from ("the worktree's `gitdir` file": in git, and in
   `tests/unit/hooks/reach_world.py:86-87` and `src/lem/app/landing/merge_world.py:92`,
   `base_checkout`, the file named `gitdir` is the reverse pointer, while `where.common_dir` reads
   the `gitdir:` line of the worktree's `.git` file). The defender refuted it with
   `src/lem/hooks/where.py:5`, whose docstring uses that word, and with a grep of
   `src/lem/hooks` that finds no read of `.git/worktrees/NAME/gitdir`. The reviewer held it a
   second time. **A design choice** of the plan's wording, the two agreeing on where the case
   comes from: the kept wording against the file named as `where.common_dir` reads it. The
   ladder's pick is under "Decisions in doubt" below.

Each mechanism a repair added: the rule that a folder which does not stat is no match and the look
never raises (question 3) sits on decision 3 ("The text match stays first"), which rests on
existing code (`reach.faulted`, and `task_of`'s worktree path before its make); the reviewer's
word: `layer over` decision 3, and it stayed. The added case of question 4 is a test case, no
mechanism.

No question was raised after the first turn, and no addition was refused as unpriced.

What changed in the plan: a paragraph under "How it works" (question 2); Tasks 1's bullet for
`inside` walks to `/` (question 2), a bullet on a folder that does not stat and one on criterion
5's `no test` with the builder's one check (question 3), the fact line on example 2 names
`CLAUDE_PROJECT_DIR` and the tests take its other case (question 4).

## Decisions

- **Sameness on the disk, not a folded name.** The rule asks the disk whether two paths are one folder (`samestat`), and never folds the case of a path. A folded compare would take `/data/Repo` for `/data/repo` on a volume that tells them apart (criterion 6), and would miss other names of the same folder (a firmlink of macOS, a bind mount). It rests on `os.stat`, which a hook may use (the standard library only).
- **A record's name is read with no regard to case.** On a volume that tells case apart, `Task.JSON` in the task's folder is no record of Lem's and its refusal costs nothing; on one that does not, it is `task.json`. One rule for both is simpler than a look at the disk.
- **The text match stays first.** A path whose text is under the folder needs no look at the disk, and a folder that does not exist yet (a worktree before its make) keeps today's answer.

## Decisions in doubt

The design choice of the plan talk, taken up the ladder after the talk (`stages/plan.md`, step 5),
with its pick written into Tasks 1 above:

- **Question 4: which file of git the fact line names.** Picked: B, "the `gitdir:` line of the
  worktree's `.git` file (`where.common_dir`)", in place of "the worktree's `gitdir` file";
  `--by gate` (checkable: `src/lem/hooks/where.py:52-55`, `common_dir`, reads the worktree's
  `.git` file and takes off its `gitdir:` prefix, and reads no file named `gitdir`;
  `tests/unit/hooks/reach_world.py:86-87` writes `.git/worktrees/NAME/gitdir`, the reverse
  pointer, as a file of its own). One phrase changed; nothing builds from it.

## What it will not verify

- Criterion 6 on a real volume that tells case apart: this Mac's temporary folder does not, and a disk image made in a test leaves a mounted volume behind on a failure. It holds by construction (sameness by device and file number names one folder), and its break would refuse more, which reaches no topic.
- Names of the same folder other than letter case (Unicode forms, firmlinks): the same test of sameness covers them, but no criterion asks for them (out of scope, decision 2 of the task).
- A file that a shell command writes (`sed -i`, `cat >`): the edit rule does not see it today, and this task does not change that.
