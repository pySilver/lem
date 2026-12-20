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
  C -->|"yes"| E["The record is written, the lock is let go, then the run's files that it names are written"]
  E --> P["Old branch logs are pruned, then the check lock is let go"]
```

The approved criteria's chart says "The run's files are written, then the record that names them": the plan talk turned that order (question 4), and no criterion's text changed.

## Rules and their places

**The files of a run's output are written only after its record was written, never while a test runs and never under the record lock; the record, the write and the prune of a run all come under the task's check lock, so no other run of the task removes them.** Searched with `heard.write`, `End.write`, `whole(`, `write_whole`, `kept` and `base_output` in `src/lem`, and one layer up at the callers of `checks_criteria.red` (`cli/criteria/red.py`, the landing's checks and the polish pass, which all call `checks_criteria.red`) and of `Run.side` (`checks_criteria.again`). Places:

- `src/lem/app/landing/checks_criteria.py`, `red` and `tested`: task 1.
- `src/lem/app/landing/checks_red_run.py`, `Run.tried` (the write of a failed test's whole output at once) and `Heard.write`: task 1.
- `src/lem/app/landing/checks_red_words.py`, `End`, `End.write`, `whole` and `pruned`: task 1.
- `src/lem/app/landing/checks_red_places.py`, `ready`: the check lock, which task 1 holds to the prune; task 2 changes the same function, so task 2 runs after task 1.
- `src/lem/app/landing/checks_criteria.py`, `again` and `again_run`: they write under `again/` and write no record; task 1 has `again` write the whole output of each test that failed there once its side ran, so that it keeps the file it writes today.
- `src/lem/store/tasks.py`, `applied`, and the rule "The record lock covers read, `revision` check and write, never an effect" (`docs/plans/2026-11-25-lem-built-again.md`, "Locks"; `src/lem/app/landing/step.py`): the change `red` gives `applied` stays pure, task 1.

**A stop's words say what the stop leaves, read while the check lock is held.** Searched with `REMOVED`, `STOPPED`, `stopped(`, `InterruptedError`, `ignore_errors` and `rmtree` in `src/lem/app/landing` and `src/lem/cli/criteria`. Places:

- `src/lem/app/landing/checks_red_places.py`, `ready`, `removed`, `stays` and `stopped`: task 2.
- `src/lem/cli/criteria/red.py`, `run`, the one caller of `checks_red_places.stopped`: task 2 keeps its order and its call.
- `src/lem/app/landing/checks_group.py`, `trapped`, and `src/lem/app/landing/checks_stop.py`, `Stopper.__call__`: a second stop while the first is handled does nothing; task 2 relies on them as they are and changes neither.
- `tests/contract/test_probes.py`, `checked`, a direct caller of `ready` that expects both worktrees gone after it: task 2 keeps that true.

## Tasks

1. **The run's record is written first, as a pure change under the record lock, the run's files after it, and the task's check lock holds until the prune.** In `checks_criteria.red`, the ends that `Heard.write` writes today before `tasks.applied` are written after `tasks.applied` returned. `tasks.applied` holds the record lock and refuses a record of a form or a release this Lem does not write (`tasks.writable`) before it calls the change (`src/lem/store/tasks.py`, `applied`), and the change `with_red` refuses `contract-moved` when the criteria moved, so a refused write writes no file. The change stays pure, as the rule of the record lock says ("The record lock covers read, `revision` check and write, never an effect", `docs/plans/2026-11-25-lem-built-again.md`, "Locks"; `src/lem/app/landing/step.py`): a decision that another writer logs while the check runs waits only for the record's own write, never for the sync of a large output (`kernel/files.py`, `write_whole`, syncs each file and its folder). The tests and the removal of the worktrees stay before `tasks.applied`. The task's check lock (`red.lock`, `checks_red_places.ready`) is held today only while the tests run, so the record, the write and `pruned` of run A can come after a whole run B: A's prune then removes the branch log that B's record names (Astra's probe on `main`, 2026-12-20: run A paused at `pruned`, run B ran to its end, then A pruned B's `branch-bbbbbbbbbbbb.log`, and `red/criterion-1.1-base.log` held B's words under no record of B's). The check lock is held from before the removal of a dead run's worktrees to after `pruned`, in this order: tests, worktrees removed, the record (the form check and `with_red` under the record lock), the run's files, `pruned`. No second lock: the check lock is the kernel's non-blocking `locks.tried` (`src/lem/kernel/locks.py`), so a second check of the task is refused, as today, and never waits. The callers that run `red` (`cli/criteria/red.py`, `polish_run.py`, `checks_judge.py`) call it outside `tasks.applied`, so the record lock is not taken twice. A run with no test takes the same order. The whole output of a test that fails on the branch, which a run writes into `red/` today while its tests run (`checks_red_words.whole` into `kept_files`, from `Run.tried` in `checks_red_run.py`), goes the same way: it is kept in memory with that test's end (`checks_red_words.End`, beside `whole`, under its name of `kept_files`) and written with the ends after the record, so a refused run writes no file into `red/` and leaves the kept file of a recorded run at the same tip as it was. The run again at an earlier commit keeps the file it writes today: `checks_criteria.again` writes the whole output of each test that failed on its side, from that side's ends, as soon as the side ran; it writes no record, so nothing comes between. The log of a setup command that fails (`set_up` into `setup_file`) stays as it is: `Run.setup` refuses the run at once and its refusal names that file, so no record write comes after it, and the record names no setup log (Fable, as an expert on criterion 1). Remove `docs/backlog/a-refused-record-write-leaves-the-base-output-of-a-test-that-no-recorded-run.md`. Serves criteria 1, 2, 3 and 6. Files: `src/lem/app/landing/checks_criteria.py` (`red`, `tested`, `again`), `checks_red_run.py` (`tried`, `Heard`), `checks_red_words.py` (`End`, `whole`), `checks_red_places.py` (`ready`), the docstrings of `checks_red_words.py` and `checks_red_run.py` that say "just before its record". Tests first: the case of criterion 1 can be written now, and its red test tells the builder what to make.
2. **A stop names the worktree of the check that stays, read while the check lock is held.** The context that holds the check lock (task 1: from the removal of a dead run's worktrees to after `pruned`) catches a stop (`InterruptedError`) that comes inside it: during the removal of a dead run's worktrees, during the run, during `kept`'s removal after it, or during the record, the files and the prune. Still under the lock, it reads which of the two worktrees git still lists or whose folder is still there (`stays`), and passes the stop on as a stop of its own kind, a subclass of `InterruptedError` that carries the names of those that stay, so the landing's checks and the polish pass, which take an `InterruptedError` as their own stop, keep it as stopped. `checks_red_places.stopped` reads those names: each one is named in the refusal with the words that the next `lem criteria red SLUG` removes it, and only with none does it say `its worktrees are removed`. A plain `InterruptedError`, a stop before the check lock was taken, gets the words of a stop alone: no worktree of this run exists yet, and the check did not look for a dead run's. `removed` no longer lets `shutil.rmtree` swallow a stop: in place of `ignore_errors=True`, an `onexc` that raises an `InterruptedError` again and ignores every other error as today (Astra's reproduction on this plan's talk, 2026-12-20: a term at `os.lstat` inside `rmtree` after the base removal was taken as an `OSError`, `removed` returned `()`, and `Stopper.stopping` stayed true, so later signals did nothing). The read of what stays runs inside `checks_group.trapped()` in `lem criteria red`, where the `checks_stop.Stopper` that raised the first stop ignores a second one; `cli/criteria/red.py` keeps its order and its call. Remove `docs/backlog/a-stop-during-the-cleanup-before-the-run-says-the-worktrees-are-removed-when.md`. Serves criteria 4, 5 and 6. Files: `src/lem/app/landing/checks_red_places.py`. Tests first: the stop between the two removals is staged twice, from the git of the check after the first `worktree remove`, and from inside the `rmtree` of the first worktree; `tests/contract/test_probes.py`, `checked`, still finds both worktrees gone after `ready`.

## Decisions of the plan

- **The record is written first, as a pure change, and the run's files after it.** Two other ways were priced. The files written inside the change of `tasks.applied` (this plan before its talk) break the rule of the record lock, "never an effect", and hold that lock while a large output is synced, with no bound but the test's output (`End.whole`). A base file named by the run's digest, as the branch files are, leaves the record's form as it is, but the review reads the base file by the record's name, and an older release prunes only branch files, so base files of the new names would gather in `red/`. The cost of this way: between the record and the last file, the record names the run's files while the base file still holds the words of the run before (below).
- **The check lock holds to the prune.** A run's prune removes every branch log that its own record does not name, so a prune with no check lock around it can remove the files of a later run's record (task 1 cites the probe). One lock that the run holds already, kept longer, closes it.
- **The stop reads what stays under the check lock, and does not guess.** A fixed sentence "a worktree may stay" would be true but would also show after a stop during the tests, when `kept` removed both. One `git worktree list` after the stop, while no other run of the task can make or remove a worktree of the check, gives the fact. When git cannot list, `stays` names both, the safe side: the words never say that a worktree is removed when Lem could not look, and the next run's removal of a worktree that is gone changes nothing.

## What it will not verify

- A stop (Ctrl-C, a term or a hangup) or a crash (power, a kill with no term) between the write of the record and the last file of the run: the record names the run's files, and the base file holds the words of the run before, or a branch file is missing, until the next run writes both again. The write is a few file writes after one record write; no mechanism guards that moment (it would hold the signals off), and nothing of Lem's can order a file write against a power cut.
- A worktree of the developer's at exactly `SLUG.red-tip` or `SLUG.red-base`: the check takes these two names as its own and removes them, as on `main`. This task changes no name.
- A `git worktree list` that hangs past git's time limit (`TIMEOUT`, 300 s, `src/lem/adapters/git_cli_shell.py`) while a stop is read: the stop ends as a fault (exit 3) and not in the words of a stop. The removal before it runs git with the same limit and faults the same way on `main`.

## Plan talk

Who argued the plan: the reviewer, Codex on the seat `codex/gpt-6.3-astra:high` (from `.lem/settings.local.toml`, this machine's choice; status line: GPT 6.3 Astra, high), one reviewer, no stand-in; the defender, Claude Code (status line: Opus 5.5, high). Not one family. Four turns; the say-back agreed with the criteria and the code, so there is no question 1.

The list, as the reviewer gave it:

2. **A stop inside `shutil.rmtree` is lost** (`checks_red_places.removed`, `ignore_errors=True`). Repaired in 56e01bd9d: an `onexc` that raises an `InterruptedError` again. The reviewer held it at the cause: Python 3.14's own `except OSError` around `entry.is_dir` in `rmtree` (shutil.py:782-788) and `os.path.exists` in `stays` still take the stop, so the run can go on with `Stopper.stopping` true. No refutation. **Design choice**: the plan as repaired (the onexc in `removed`) against a check, after the removal and the read of what stays, that a stop came while the check lock was held. `stages/plan.md`, step 5, takes it.
3. **The stop read what stays after the check lock was let go** (`ready`, `stopped`), so run B could remove or make worktrees before A named them. Repaired in 56e01bd9d: the context that holds the check lock reads `stays` and passes the stop on as a subclass of `InterruptedError` with the names. Settled, closed, settled by the two, not checked by the review.
4. **Task 1 wrote files inside the change of `tasks.applied`**, against "The record lock covers read, `revision` check and write, never an effect" (`docs/plans/2026-11-25-lem-built-again.md`, "Locks"; `step.py`). Repaired in 56e01bd9d at the root: the record first, as a pure change, the run's files after it, under the check lock. The reviewer held the changed decision: a write error after the record (a full disk) leaves a run that `checks_judge.taken` takes (checks_judge.py:52-64 reads no file of the run) with the run before's base log, with no stop and no crash. No refutation. **Design choice**: the record first and the files after it (the record lock's rule kept) against the files written inside the change (that state cannot come, the lock held across an effect). `stages/plan.md`, step 5, takes it.
5. **`again` loses its failure log** when `Run.tried` stops writing the whole output at once (`checks_criteria.again` takes only `side.codes`). Repaired in 56e01bd9d: `End` keeps the failed whole output, and `again` writes it once its side ran. Settled, closed at the cause, settled by the two, not checked by the review.
6. **When git cannot list the worktrees, `stays` names both**, a removed one too, and a `subprocess.TimeoutExpired` escapes. Refuted: naming both is the plan's stated safe side, and a timeout is git past `TIMEOUT` = 300 s (`adapters/git_cli_shell.py:25`), a fault that shows, which `removed` gives on `main` the same way. The reviewer closed it as a design choice on the decision question 3 named, and as a question of what a person sees. **Open**: `stages/plan.md`, step 5, takes it, with both positions.
7. **Places missing from "Rules and their places"** (`Run.tried`, `Heard.write`, `End.write`, `removed`, `stays`, `trapped`, `Stopper.__call__`, `tests/contract/test_probes.py` `checked`). Repaired in 56e01bd9d. Settled, closed, settled by the two, not checked by the review.

Mechanisms a repair added:

- The `onexc` of `removed` (question 2) sits on the existing code's `ignore_errors=True`, and changes it at that place: at the cause, as the reviewer said, but not enough (the design choice above).
- The stop's own kind, a subclass of `InterruptedError` with the names of what stays (question 3), sits on the plan's decision "The stop reads what stays", which criterion 4 cites: a layer over that decision, which stays.
- The record first and the files after it (question 4) changed a decision of the plan (root): it reversed "The files are written in the change of `tasks.applied`".

Raised, not argued: none. Refused as unpriced: none.

What changed in the plan, by question and by task:

- Task 1: the record first as a pure change, the files after it under the check lock (question 4); `End` keeps a failed test's whole output and `again` writes it (question 5).
- Task 2: what stays is read under the check lock and carried by the stop (question 3); `removed`'s `rmtree` passes a stop on (question 2); the reorder in `cli/criteria/red.py` is dropped; a second staged stop inside `rmtree`.
- "Rules and their places": the places of question 7 and the rule of the record lock (questions 4 and 7).
- "Decisions of the plan" and "What it will not verify": the new order, the stop read under the lock, and git's time limit (questions 4 and 6).
