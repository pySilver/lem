# Keep the recorded output of the criteria check

careful: yes, because task 1 reaches "A task's record is lost or wrong" and "A criterion's test is taken as its proof when it is not" (the base output is the evidence that the review reads for the red side of a criterion), and task 2 reaches "Lem changes a developer's repository without his word: a removed worktree" (the cleanup of a dead run removes worktrees).

## Acceptance criteria

Size: full, because two defects of `lem criteria red` change two places: the write of the run's output beside its record, and the words of a stop during its cleanup.

1. A check of the criteria whose record write is refused leaves the output on record as the last recorded run wrote it.
   1. The record of task `gift-note` names `red/criterion-1.1-base.log` of run A, which ends with run A's `AssertionError`.
   2. An older Lem starts `lem criteria red gift-note`.
   3. While its tests run, a newer Lem writes the record of `gift-note` at a form the older Lem does not write.
   4. The older Lem's record write is refused with `record-form`.
   5. `red/criterion-1.1-base.log` still holds run A's words, byte for byte, and no file of the refused run is in `red/`.
2. After a check that saves its result, the test output holds that run's words, and the saved result names that same run's output files: after run B, red/criterion-1.1-base.log holds run B's words, and the task names run B's log of the branch side.
3. While a test of the check runs, a decision logged for the task is saved at once, and the check saves its own result after it without removing that decision.
4. A stop of lem criteria red (Ctrl-C, SIGTERM or a hangup) during the removal of a dead run's worktrees names each worktree of the check that stays and says that the next run removes it, and says that its worktrees are removed only when none stays.
   1. A dead run of `lem criteria red gift-note` left `gift-note.red-tip` and `gift-note.red-base`.
   2. The developer runs `lem criteria red gift-note` again.
   3. A stop (SIGTERM) comes after `gift-note.red-base` is removed and before `gift-note.red-tip` is.
   4. The refusal says that the check was stopped, names `gift-note.red-tip` as a worktree that stays, and says that the next `lem criteria red gift-note` removes it.
   5. With no worktree of the check left, the refusal says that its worktrees are removed.
5. The next run after such a stop removes only the check's two worktrees, by their exact names gift-note.red-tip and gift-note.red-base: gift-note.red-tip goes, and a developer's worktree gift-note.red-mine, every other worktree and every branch of the repository stay.
6. The two backlog items of these defects leave `docs/backlog/`.

## How it works

```mermaid
flowchart TD
  L["The task's check lock is taken"] --> A["The tests run on both sides, the record lock free"]
  A --> B["The worktrees of the check are removed"]
  B --> C{"The record lock is held: may this Lem write the record?"}
  C -->|"no: record-form or a newer release"| D["Refused: no file of the run is written, the output on record stays"]
  C -->|"yes"| E["The run's files are written, then the record that names them"]
  E --> P["Old branch logs are pruned, then the check lock is let go"]
```

## Rules and their places

**The files of a run's output are written only once the record write may go through, and never while a test runs; the write, the record and the prune of a run all come under the task's check lock, so no other run of the task removes them.** Searched with `heard.write`, `End.write`, `write_whole` and `base_output` in `src/lem`, and one layer up at the callers of `checks_criteria.red` (`cli/criteria/red.py`, the landing's checks and the polish pass, which all call `checks_criteria.red`). Places:

- `src/lem/app/landing/checks_criteria.py`, `red` and `tested`: task 1.
- `src/lem/app/landing/checks_red_places.py`, `ready`: the check lock, which task 1 holds to the prune; task 2 changes the words of the same module, so task 2 runs after task 1.
- `src/lem/app/landing/checks_red_words.py`, `pruned`: runs under the check lock, task 1.
- `src/lem/app/landing/checks_criteria.py`, `again` and `again_run`: they write under `again/` and write no record; they keep what they do, task 1 leaves them.

**A stop's words say what the stop leaves.** Searched with `REMOVED`, `STOPPED`, `stopped(` and `InterruptedError` in `src/lem/app/landing` and `src/lem/cli/criteria`. Places:

- `src/lem/app/landing/checks_red_places.py`, `stopped` and `ready`: task 2.
- `src/lem/cli/criteria/red.py`, `run`, the one caller of `checks_red_places.stopped`: task 2.

## Tasks

1. **The run's output is written under the record's lock, after the form check, and the task's check lock holds until the prune.** In `checks_criteria.red`, the ends that `Heard.write` writes today before `tasks.applied` are written inside the change that `tasks.applied` runs, after `with_red` gave the new record: `tasks.applied` holds the record lock and refuses a record of a form or a release this Lem does not write (`tasks.writable`) before it calls the change (`src/lem/store/tasks.py`, `applied`), so a refused write writes no file. The tests and the removal of the worktrees stay before `tasks.applied`, outside the record lock. The task's check lock (`red.lock`, `checks_red_places.ready`) is held today only while the tests run, so the write, the record and `pruned` of run A can come after a whole run B: A's prune then removes the branch log that B's record names (Astra's probe on `main`, 2026-12-20: run A paused at `pruned`, run B ran to its end, then A pruned B's `branch-bbbbbbbbbbbb.log`, and `red/criterion-1.1-base.log` held B's words under no record of B's). The check lock is held from before the removal of a dead run's worktrees to after `pruned`, in this order: tests, worktrees removed, then under the record lock the form check, `with_red` and the write of the files, then the record, then `pruned`. No second lock: the check lock is the kernel's non-blocking `locks.tried` (`src/lem/kernel/locks.py`), so a second check of the task is refused, as today, and never waits. The callers that run `red` (`cli/criteria/red.py`, `polish_run.py`, `checks_judge.py`) call it outside `tasks.applied`, so the record lock is not taken twice. A run with no test takes the same order. The whole output of a test that fails on the branch, which a run writes into `red/` today while its tests run (`checks_red_words.whole` into `kept_files`, from `Run.tried` in `checks_red_run.py`), goes the same way: it is kept in memory as an end is (`checks_red_words.End`) and written with the ends under the record lock, after `with_red` (whose `contract-moved` refusal then writes no file either), so a refused run writes no file into `red/` and leaves the kept file of a recorded run at the same tip as it was. The log of a setup command that fails (`set_up` into `setup_file`) stays as it is: `Run.setup` refuses the run at once and its refusal names that file, so no record write comes after it, and the record names no setup log (Fable, as an expert on criterion 1). Remove `docs/backlog/a-refused-record-write-leaves-the-base-output-of-a-test-that-no-recorded-run.md`. Serves criteria 1, 2, 3 and 6. Files: `src/lem/app/landing/checks_criteria.py`, `checks_red_run.py` (`tried`, `Heard`), `checks_red_words.py`, `checks_red_places.py` (`ready`), the docstrings of `checks_red_words.py` and `checks_red_run.py` that say "just before its record". Tests first: the case of criterion 1 can be written now, and its red test tells the builder what to make.
2. **A stop names the worktree of the check that stays.** `checks_red_places.stopped` takes what it needs to find the two worktrees of the check (the workspace and the slug, as `ready` finds them), and on a stop reads which of them git still lists or whose folder is still there (`stays`): each one that stays is named in the refusal with the words that the next `lem criteria red SLUG` removes it, and only with none left does it say `its worktrees are removed`. `cli/criteria/red.py` passes the workspace, and puts `stopped` inside `checks_group.trapped()`: today `trapped` is the inner context (`with checks_red_places.stopped(call.slug), checks_group.trapped():`), so its handlers are gone before `stopped` reads what stays, and a second Ctrl-C or term cuts that read. Inside `trapped`, the `checks_stop.Stopper` that raised the first stop ignores a second one while the read runs. Remove `docs/backlog/a-stop-during-the-cleanup-before-the-run-says-the-worktrees-are-removed-when.md`. Serves criteria 4, 5 and 6. Files: `src/lem/app/landing/checks_red_places.py`, `src/lem/cli/criteria/red.py`. Tests first: the stop between the two removals can be staged now (a `git` of the check that raises `InterruptedError` after the first `worktree remove`).

## Decisions of the plan

- **The files are written in the change of `tasks.applied`, not under a name of their own.** The other way, a base file named by the run's digest as the branch files are, leaves the record's form as it is, but the review reads the base file by the record's name and an older release prunes only branch files, so base files of the new names would gather in `red/`. The write under the record lock costs the time of writing the run's files while that lock is held: each end is at most 64 KiB (`TAIL` in `checks_red_words.py`), but a test that passed on the branch past that end also keeps all it printed (`End.whole`), with no bound but the test's output. That time is unmeasured; the tests stay outside the lock in any case.
- **The check lock holds to the prune.** A run's prune removes every branch log that its own record does not name, so a prune with no check lock around it can remove the files of a later run's record (task 1 cites the probe). One lock that the run holds already, kept longer, closes it.
- **The stop reads what stays, and does not guess.** A fixed sentence "a worktree may stay" would be true but would also show after a stop during the tests, when `kept` removed both. One `git worktree list` after the stop gives the fact; when git cannot list, `stays` names both, which is the safe side.

## What it will not verify

- A stop (Ctrl-C, a term or a hangup) in the moment the run writes its files under the record lock: the files written so far stay, and the record names the run before. The write is a few file writes; no mechanism guards that moment (it would hold the signals off), and the next run writes the files and the record again.
- A worktree of the developer's at exactly `SLUG.red-tip` or `SLUG.red-base`: the check takes these two names as its own and removes them, as on `main`. This task changes no name.
- A crash of the process between the write of the files and the write of the record (power, a kill with no term): the record then names the files of the run before, and the base file holds the new run's words. Nothing of Lem's can order two file writes against a power cut; the next run writes both again.
