# Keep the recorded output of the criteria check

careful: yes, because task 1 reaches "A task's record is lost or wrong" and "A criterion's test is taken as its proof when it is not" (the base output is the evidence that the review reads for the red side of a criterion), and task 2 reaches "Lem changes a developer's repository without his word: a removed worktree" (the cleanup of a dead run removes worktrees).

## Acceptance criteria

Size: full, because two defects of `lem criteria red` change two places: the write of the run's output beside its record, and the words of a stop during its cleanup.

1. A check of the criteria whose record write is refused leaves the output on record as the last recorded run wrote it.
   1. The record of task `gift-note` names the base log of run A, which ends with run A's `AssertionError`.
   2. An older Lem starts `lem criteria red gift-note`.
   3. While its tests run, a newer Lem writes the record of `gift-note` at a form the older Lem does not write.
   4. The older Lem's record write is refused with `record-form`.
   5. The base log that the record names still holds run A's words, byte for byte, and no file of the refused run is in `red/`.
2. After a check that saves its result, the test output holds that run's words, and the saved result names that same run's output files: after run B, the base log and the branch log that the task names both hold run B's words.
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
  B --> F["The run's logs are written, each under a name of its own; a name that is there already stays"]
  F --> C{"The record lock is held: may this Lem write the record?"}
  C -->|"no: record-form, a newer release or criteria that moved"| D["Refused: the logs this run made new are removed, the output on record stays"]
  C -->|"yes"| E["The record that names the run's logs is written"]
  E --> P["Old logs that the record does not name are pruned, then the check lock is let go"]
```

The approved criteria's chart says "The run's files are written, then the record that names them", and this order is that chart's again (decision 15, after the plan talk had turned it in question 4).

## Rules and their places

**Each log a run writes has a name that no other bytes ever take, and is written before the record that names it, never over a file that is there; a refused record removes only the logs this run made new; the logs, the record and the prune of a run all come under the task's check lock, so no other run of the task removes them (decision 15).** Searched with `heard.write`, `End.write`, `whole(`, `write_whole`, `kept` and `base_output` in `src/lem`, and one layer up at the callers of `checks_criteria.red` (`cli/criteria/red.py`, the landing's checks and the polish pass, which all call `checks_criteria.red`) and of `Run.side` (`checks_criteria.again`). Places:

- `src/lem/app/landing/checks_criteria.py`, `red` and `tested`: task 1.
- `src/lem/app/landing/checks_red_run.py`, `Run.tried` (the write of a failed test's whole output at once) and `Heard.write`: task 1.
- `src/lem/app/landing/checks_red_words.py`, `End`, `End.write`, `whole` and `pruned`: task 1.
- `src/lem/app/landing/checks_red_places.py`, `ready`: the check lock, which task 1 holds to the prune; task 2 changes the same function, so task 2 runs after task 1.
- `src/lem/app/landing/checks_criteria.py`, `again` and `again_run`: they write under `again/` and write no record; task 1 has `again` write the whole output of each test that failed there once its side ran, so that it keeps the file it writes today.
- `src/lem/store/tasks.py`, `applied`, and the rule "The record lock covers read, `revision` check and write, never an effect" (`docs/plans/2026-11-25-lem-built-again.md`, "Locks"; `src/lem/app/landing/step.py`): the change `red` gives `applied` stays pure, task 1.

**A stop's words say what the stop leaves, read while the check lock is held.** Searched with `REMOVED`, `STOPPED`, `stopped(`, `InterruptedError`, `ignore_errors` and `rmtree` in `src/lem/app/landing` and `src/lem/cli/criteria`. Places:

- `src/lem/app/landing/checks_red_places.py`, `ready`, `removed`, `stays` and `stopped`: task 2.
- `src/lem/cli/criteria/red.py`, `run`, the one caller of `checks_red_places.stopped`: task 2 keeps its order and its call.
- `src/lem/app/landing/checks_group.py`, `trapped`, and `src/lem/app/landing/checks_stop.py`, `Stopper` and `Stopper.__call__`: a second stop while the first is handled does nothing, and `stopping` says that a stop came; task 2 reads `stopping` from the handler that `signal.getsignal(signal.SIGTERM)` gives, and changes neither (decision 12). The other places that install a `Stopper` with `Stopper.held`, `src/lem/app/landing/checks_step.py` (`run`, `placed`) and `src/lem/app/tasks/sync_checks.py`, are found by a search for `Stopper` in `src/lem` and stay as they are: under them the check reads the same `stopping`.
- `tests/contract/test_probes.py`, `checked`, a direct caller of `ready` that expects both worktrees gone after it: task 2 keeps that true.

## Tasks

1. **The run's logs are written first, each under a name of its own, then the record as a pure change, and the task's check lock holds until the prune (decision 15).** Under the task's check lock (`red.lock`, `checks_red_places.ready`), in this order: the tests; the removal of the worktrees; the run's logs; the record; the prune.
   - **The names.** The base log takes the digest of its own bytes in its name, `red/criterion-N.M-base-DIGEST.log` (`checks_red_words.tail` takes a digest already; `checks_red_run.py:294` writes it today under the fixed name `red/criterion-N.M-base.log`). The branch log keeps its name of today, by the digest of all the test printed, masked (`checks_red_words.End.branch`), and so does its whole output (`whole_of`). The whole output of a test that fails on the branch, written today at once into its file of `kept_files` (`checks_red_words.whole`, from `Run.tried`), is kept in memory with that test's end and written with the other logs, under a name that holds the digest of its bytes beside the tip, so that a run at the same tip with other words never writes over the file a recorded run's refusal names (`checks_red.py`, the problem's words).
   - **The logs before the record.** Each log is written whole (`files.write_whole`) unless a file of that name is there already, which stays as it is: for the base log and the kept output that is the same bytes; for a branch log it is the same masked output, whose file a recorded run may name. The run keeps the list of the files it made new.
   - **The record, pure.** `tasks.applied` with `with_red`, as today: the record lock covers read, form check, `with_red` and write, never an effect (`docs/plans/2026-11-25-lem-built-again.md`, "Locks"; `src/lem/app/landing/step.py`). A decision that another writer logs while the check runs waits only for the record's own write.
   - **A refused or failed record.** When `tasks.applied` raises (`record-form` or `newer-release` from `tasks.writable`, `contract-moved` from `with_red`, an error of the write), the run removes each file it made new, and no other, then raises as before. A stop, a full disk or a crash while the logs are written, or before the record, leaves at most files that no record names; the next run of a newer Lem prunes them.
   - **The prune after the record.** After a record that went through, the run removes each file of `red/` of its own name patterns (the base logs, by today's fixed name too; the branch logs; the kept outputs of failed tests) that the record just written does not name (`checks_red_words.pruned`, which today removes branch logs only). The check lock is held from before the removal of a dead run's worktrees to after the prune: today it ends with the tests, so the record, the write and the prune of run A can come after a whole run B, and A's prune removes the branch log that B's record names (Astra's probe on `main`, 2026-12-20: run A paused at `pruned`, run B ran to its end, then A pruned B's `branch-bbbbbbbbbbbb.log`, and `red/criterion-1.1-base.log` held B's words under no record of B's). No second lock: the check lock is the kernel's non-blocking `locks.tried` (`src/lem/kernel/locks.py`), so a second check of the task is refused, as today, and never waits. The callers that run `red` (`cli/criteria/red.py`, `polish_run.py`, `checks_judge.py`) call it outside `tasks.applied`, so the record lock is not taken twice. A run with no test takes the same order.
   - **The release before.** The record's form does not change: `base_output` is a path of the task's folder, which Lem 0.4.37 reads by any name (`review_proof.py:51`, the one reader of the base log). Lem 0.4.37 writes its own base log under the fixed name and prunes only branch logs, so base logs named by their bytes stay in `red/` while only that release runs the check; the next run of a newer Lem prunes them.
   - **The run again at an earlier commit** keeps the files it writes today: `checks_criteria.again` writes the whole output of each test that failed on its side, from that side's ends, as soon as the side ran, under `again/`; it writes no record.
   - **The setup log** (`set_up` into `setup_file`) stays as it is: `Run.setup` refuses the run at once and its refusal names that file, so no record write comes after it, and the record names no setup log (Fable, as an expert on criterion 1).
   - Remove `docs/backlog/a-refused-record-write-leaves-the-base-output-of-a-test-that-no-recorded-run.md`. Serves criteria 1, 2, 3 and 6. Files: `src/lem/app/landing/checks_criteria.py` (`red`, `tested`, `again`), `checks_red_run.py` (`tried`, `Heard`, `named`), `checks_red_words.py` (`End`, `tail`, `kept_files`, `whole`, `pruned`), `checks_red_places.py` (`ready`), the docstrings of `checks_red_words.py` and `checks_red_run.py` that say "just before its record" or that the base end keeps one name. Tests first: the case of criterion 1 can be written now, and its red test tells the builder what to make; beside it, a write error after the first log (no record, no file of the run left), and a record of this release read by the code of the release before (`tests/unit/store/before.py`, `BEFORE`).
2. **A stop names the worktree of the check that stays, read while the check lock is held.** The context that holds the check lock (task 1: from the removal of a dead run's worktrees to after `pruned`) catches a stop (`InterruptedError`) that comes inside it: during the removal of a dead run's worktrees, during the run, during `kept`'s removal after it, or during the record, the files and the prune. Still under the lock, it reads which of the two worktrees git still lists or whose folder is still there (`stays`), and passes the stop on as a stop of its own kind, a subclass of `InterruptedError` that carries the names of those that stay, so the landing's checks and the polish pass, which take an `InterruptedError` as their own stop, keep it as stopped. `checks_red_places.stopped` reads those names: each one is named in the refusal with the words that the next `lem criteria red SLUG` removes it, and only with none does it say `its worktrees are removed`. A plain `InterruptedError`, a stop before the check lock was taken, gets the words of a stop alone: no worktree of this run exists yet, and the check did not look for a dead run's. `removed` no longer lets `shutil.rmtree` swallow a stop: in place of `ignore_errors=True`, an `onexc` that raises an `InterruptedError` again and ignores every other error as today (Astra's reproduction on this plan's talk, 2026-12-20: a term at `os.lstat` inside `rmtree` after the base removal was taken as an `OSError`, `removed` returned `()`, and `Stopper.stopping` stayed true, so later signals did nothing). Python's own code takes a stop the same way in two more places, around `entry.is_dir` inside `rmtree` (shutil.py:782-788, Python 3.14) and in `os.path.exists`, which `stays` calls; so after the removal of a dead run's worktrees, and again after the read of what stays, the check asks whether a stop came, and raises it then, whatever caught it inside: the handler of `SIGTERM`, `signal.getsignal(signal.SIGTERM)`, is a `checks_stop.Stopper` both under `checks_group.trapped` and under the landing's `Stopper.held`, and its `stopping` is true once it raised (decision 12, the ladder's pick after the plan talk). The read of what stays runs inside `checks_group.trapped()` in `lem criteria red`, where the `checks_stop.Stopper` that raised the first stop ignores a second one; `cli/criteria/red.py` keeps its order and its call. Remove `docs/backlog/a-stop-during-the-cleanup-before-the-run-says-the-worktrees-are-removed-when.md`. Serves criteria 4, 5 and 6. Files: `src/lem/app/landing/checks_red_places.py`. Tests first: the stop between the two removals is staged three times, from the git of the check after the first `worktree remove`, from inside the `rmtree` of the first worktree, and from a place that catches `OSError` and goes on (the `os.path.exists` of `stays`); `tests/contract/test_probes.py`, `checked`, still finds both worktrees gone after `ready`.

## Decisions of the plan

- **The logs first, each under a name that no other bytes take, then the record as a pure change (decision 15).** Decision 13 kept the record first and the files after it; Astra and Opus showed that a stop, a full disk or a power cut between the two leaves a record that names run B while the base log under its fixed name holds run A's failure, which the review reads as run B's proof with nothing on its page (the topic "A criterion's test is taken as its proof when it is not"). The gate held the question, and both personas picked the logs first, sure. The files written inside the change of `tasks.applied` (this plan before its talk) stay refused: they break the record lock's rule "never an effect". The cost: base logs of the new names stay in `red/` while only the release before runs the check, and criteria 1 and 2 changed their examples (changes 16 and 17).
- **The check lock holds to the prune.** A run's prune removes every branch log that its own record does not name, so a prune with no check lock around it can remove the files of a later run's record (task 1 cites the probe). One lock that the run holds already, kept longer, closes it.
- **The stop reads what stays under the check lock, and does not guess.** A fixed sentence "a worktree may stay" would be true but would also show after a stop during the tests, when `kept` removed both. One `git worktree list` after the stop, while no other run of the task can make or remove a worktree of the check, gives the fact. When git cannot list, `stays` names both, the safe side: the words never say that a worktree is removed when Lem could not look, and the next run's removal of a worktree that is gone changes nothing.

## What it will not verify

- A crash (power, a kill with no term) after the logs and before the record, or after the record and before the prune: files that no record names stay in `red/` until the next run of a newer Lem prunes them. No record ever names a file that holds another run's words.
- A worktree of the developer's at exactly `SLUG.red-tip` or `SLUG.red-base`: the check takes these two names as its own and removes them, as on `main`. This task changes no name.
- A `git worktree list` that hangs past git's time limit (`TIMEOUT`, 300 s, `src/lem/adapters/git_cli_shell.py`) while a stop is read: the stop ends as a fault (exit 3) and not in the words of a stop. The removal before it runs git with the same limit and faults the same way on `main`.

## The bar

- tests/journeys/landing/test_checks.py: 1 test removed (`test_a_criterion_with_no_test_and_no_reason_is_refused_before_the_first_command`), a rule that cannot break silently: a criterion with no test and no reason is refused with `criteria` whatever the order of the commands, and the unit row `c017-a-criterion-with-no-test-and-no-reason` of `test_proof` in `tests/unit/landing/green/test_proof.py` holds that refusal; it makes room in the budget of 1,181 functions for `test_the_files_of_red_are_the_recorded_run_s`.

## Plan talk

Who argued the plan: the reviewer, Codex on the seat `codex/gpt-6.3-astra:high` (from `.lem/settings.local.toml`, this machine's choice; status line: GPT 6.3 Astra, high), one reviewer, no stand-in; the defender, Claude Code (status line: Opus 5.5, high). Not one family. Four turns; the say-back agreed with the criteria and the code, so there is no question 1.

The list, as the reviewer gave it:

2. **A stop inside `shutil.rmtree` is lost** (`checks_red_places.removed`, `ignore_errors=True`). Repaired in 56e01bd9d: an `onexc` that raises an `InterruptedError` again. The reviewer held it at the cause: Python 3.14's own `except OSError` around `entry.is_dir` in `rmtree` (shutil.py:782-788) and `os.path.exists` in `stays` still take the stop, so the run can go on with `Stopper.stopping` true. No refutation. **Design choice**: the plan as repaired (the onexc in `removed`) against a check, after the removal and the read of what stays, that a stop came while the check lock was held. The ladder: the gate judged it checkable (criterion 4 fails under the onexc alone), and took B, the check of the `Stopper` after the removal and after the read of what stays (decision 12), written into task 2.
3. **The stop read what stays after the check lock was let go** (`ready`, `stopped`), so run B could remove or make worktrees before A named them. Repaired in 56e01bd9d: the context that holds the check lock reads `stays` and passes the stop on as a subclass of `InterruptedError` with the names. Settled, closed, settled by the two, not checked by the review.
4. **Task 1 wrote files inside the change of `tasks.applied`**, against "The record lock covers read, `revision` check and write, never an effect" (`docs/plans/2026-11-25-lem-built-again.md`, "Locks"; `step.py`). Repaired in 56e01bd9d at the root: the record first, as a pure change, the run's files after it, under the check lock. The reviewer held the changed decision: a write error after the record (a full disk) leaves a run that `checks_judge.taken` takes (checks_judge.py:52-64 reads no file of the run) with the run before's base log, with no stop and no crash. No refutation. **Design choice**: the record first and the files after it (the record lock's rule kept) against the files written inside the change (that state cannot come, the lock held across an effect). The ladder: the gate judged it cheap, and the kept order stands (decision 13); "What it will not verify" names the write error.
5. **`again` loses its failure log** when `Run.tried` stops writing the whole output at once (`checks_criteria.again` takes only `side.codes`). Repaired in 56e01bd9d: `End` keeps the failed whole output, and `again` writes it once its side ran. Settled, closed at the cause, settled by the two, not checked by the review.
6. **When git cannot list the worktrees, `stays` names both**, a removed one too, and a `subprocess.TimeoutExpired` escapes. Refuted: naming both is the plan's stated safe side, and a timeout is git past `TIMEOUT` = 300 s (`adapters/git_cli_shell.py:25`), a fault that shows, which `removed` gives on `main` the same way. The reviewer closed it as a design choice on the decision question 3 named, and as a question of what a person sees. **Open** after the talk; the ladder: the gate judged it cheap, and the plan's words stand, both named (decision 14).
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
