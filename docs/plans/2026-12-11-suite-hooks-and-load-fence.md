# The correction hook and the load fence have their tests

careful: yes, because the tests hold topic 3 ("A developer's typed messages leave the machine without his yes") and topic 11 ("The correction hook breaks the developer's session"), and a new test that cannot fail lowers the bar of topic 1 ("A pull request says green when it should not").

## Acceptance criteria

Size: full, because it writes the tests of thirteen areas and the browser set of the merged list (`.claude/reviews/2026-12-08/minimal-suite/merged-list.md` of the main checkout), in fourteen parts.

1. Each rule of the correction hook and the load fence has a test that fails when the rule breaks: only `collect = true`, the boolean, in `machine.toml` lets Lem collect the owner's typed words; `collect = "yes"` collects none, and the test goes red when a value that is not the boolean true counts as his yes.
   - no test: the change of this criterion is the tests themselves, of rules that hold on the base, so no test of them can fail before it; the landing's unit and hooks levels run them. The collect rule is the `collect = "yes"` assert of `tests/unit/sessions/test_hook_rules.py::test_corrections_need_the_machines_yes_in_a_home_of_this_lem`, which went red (`assert True is False`) when the tester broke `corrections.machine_says_yes` to take the text "yes" for a yes; each other row's case went red on its own one-line break (28 breaks, in the tester's report `.lem/state/tasks/suite-hooks-and-load-fence/reports/tests-first.md`). The one code change, the load fence on a `load` that is no table (d9b3659aa), is a rule of the load fence, not of collect: `tests/hooks/test_load_fence.py::test_a_machine_file_the_app_refuses_holds_no_call[load-no-table]` holds it, and it is red on the base

## How it works

Area 9 of the merged list has nineteen rows, C140 to C158, and the input X072. The feature
branch at 91630d727 holds seven of them whole. The other twelve rows and the input get a new test,
or a new case or assert in a test that is there. Each "kept" test was read against a one-line break of its rule, and goes red on it
(the read of 2026-12-11, in the task directory as the lead's map; one break run, the others read
from the code).

| Row | The rule | Held by |
| --- | --- | --- |
| C140 | only `collect = true`, the boolean, says yes | partial: `tests/hooks/test_machine_yes.py::test_the_hook_and_the_app_say_yes_to_the_same_machine_files` gives no for `collect = 'yes'` through `machine_yes.said_yes` only, and the hook's own read (`corrections.machine_says_yes`) is checked on `collect = 1` only; new assert, task 1 |
| C141 | consent only from `machine.toml` in a marked home | kept: `tests/hooks/test_corrections.py::test_nothing_is_handed_on_without_the_machines_yes_or_where_lem_0_3_keeps_its_files`, `::test_the_repositorys_team_and_local_yes_do_not_start_the_hook_worker`, `::test_a_machine_file_main_would_refuse_says_no` |
| C142 | the worker reads the consent again | kept: `tests/unit/addons/flow/test_corrections.py::test_with_no_yes_of_the_machine_nothing_is_sent_and_the_words_leave_no_file` |
| C143 | the worker sends nothing when the worktree left the repository | partial: the kept cases remove only the team file; new case, task 1 |
| C144 | an empty, slash or machine prompt is not handed on | kept: `tests/unit/sessions/test_hook_rules.py::test_a_correction_is_words_the_owner_typed` |
| C145 | a turn of machine origin is never sent | kept: `tests/unit/addons/flow/test_corrections_turn.py::test_a_prompt_no_person_typed_goes_nowhere` |
| C146 | the worker refuses an arbitrary or linked hand-off path | partial: no case puts a link in the real waiting folder; new case, task 1 |
| C147 | the hand-off file is exclusive, mode 0600, no link followed | partial: only the mode is checked; new case, task 1 |
| C148 | a failed worker start removes the file and frees the claim | kept: `tests/hooks/test_corrections.py::test_a_worker_that_cannot_start_leaves_no_words_and_no_claim` |
| C149 | one message is claimed once | kept: `tests/hooks/test_corrections.py::test_a_hook_registered_twice_judges_each_message_once` (a guard of `docs/rulings/history.md`), `::test_a_claim_older_than_its_time_gives_way`, `::test_claims_distinguish_the_session_and_prompt_and_skip_an_unknown_session` |
| C150 | stdin: a whole event needs no end of file; no event at the deadline | none; new, task 2 |
| C151 | the hook returns at once; the worker is detached | none that can fail; new, task 1 |
| C152 | no key, or a request over 32,000 bytes, makes no HTTP call | partial: `tests/unit/addons/flow/test_corrections.py::test_a_low_score_queues_nothing_and_a_message_too_long_for_jev_is_queued_unjudged` and `::test_a_failure_of_jev_is_a_line_of_the_log_and_the_list_counts_it_first` hold "no key"; the long case is 41,108 bytes (the reviewer's probe with `judge_jev_wire.size_of`), so a limit of 33,000 stays green; new boundary case, task 4 |
| C153 | only the agreed fields go out; a 500 or a time-out is a log line | partial: the `state` is checked, the top-level and `questions` keys and a time-out are not; new, task 4 |
| C154 | the real `hooks/run` exits 0 and passes output only after exit 0 | kept: `tests/hooks/test_manifest.py::test_the_output_is_passed_on_only_when_the_app_exited_0` |
| C155 | a raised failure, an unknown selector or an absent app: exit 0, no output | partial: only a missing binary is checked; new, task 2 |
| C156 | the load fence | none; new, task 3 |
| C157 | the serve hook starts nothing when off, with no team file, or with an old state | partial: `tests/unit/sessions/test_hook_rules.py::test_the_server_starts_for_the_main_checkout_of_a_repository_of_lem_unless_it_is_off` holds the rule of `serve.wanted`, but every assert calls `wanted` itself, so `answer` may pass it another environment; new case, task 2 |
| C158 | each hook imports only the standard library and `lem.hooks` | partial: `lem.*` imports are checked, an outside package is not; new, task 2 |
| X072 | the load fence's parse table of shell lines | none; new rows of C156, task 3 |

The load fence, the rule of C156 and X072:

```mermaid
flowchart TD
  A["An agent runs a Bash command"] --> B{"In a task's session?"}
  B -->|"no"| R["The command runs"]
  B -->|"yes"| C{"machine.toml reads?"}
  C -->|"no: a value of the wrong kind"| R
  C -->|"yes"| D{"Test runs counted, or the load at or above start?"}
  D -->|"no"| R
  D -->|"yes"| E{"A part of the line starts with an entry of the team's checks.tests?"}
  E -->|"no"| R
  E -->|"yes"| F["Denied: the reason gives the line with lem fence -- before each test part"]
```

## How it holds the load

The approval's load is the whole feature's: about 159 new test functions, and the six fast levels
of a landing in their time on main plus 1 to 2 minutes. This part adds about 13 functions
(unmeasured estimate), in `tmp_path`, with no Claude Code, `gh`, agterm or network. No case asserts
a time: the stdin case of C150 sets `raw.WAIT` to 0.2 and asserts the result, and its join bound
of 10 seconds only turns a hang into a red (about 0.4 seconds for its two inputs, an unmeasured
estimate), and
the detached start of C151 is checked on the arguments of `subprocess.Popen`, with no worker run.
Each case runs in-process but those of the real `hooks/run`, which are there already. The tester
reports the time of the files it runs.

## Tasks

Each task is tests only. The tester writes them all in its run 1 ("tests first": the task is its
tests). A builder starts for a task only when one of its tests is red on the branch, which is a
defect of the code (decision 1). Each new case comes with its break in the tester's report: the
one-line change of the code that holds the rule, run once, the case red on it, and the code put
back. The candidate commit 3c6f30c58 (the local tag `archive/portable-lem`; the read of it in
`.claude/reviews/2026-12-10/codex-extraction/verdicts-suite-and-building.md` of the main checkout)
may be taken case by case where this list says so, and each case taken is checked by its break as
any other.

1. **The hand-off and the worker.** Serves criterion 1, rows C140, C143, C146, C147 and C151.
   Tests first. Files: `tests/hooks/test_corrections.py`, `tests/unit/addons/flow/test_corrections.py`,
   `tests/unit/sessions/test_hook_rules.py`.
   - C140: `test_corrections_need_the_machines_yes_in_a_home_of_this_lem` takes one more assert,
     beside its `collect = 1` one: a marked home whose `machine.toml` is `[corrections]` with
     `collect = "yes"` gives `corrections.machine_says_yes` False. This is the criterion's own
     example on the hook's own read, which `answer` calls before any hand-off. Red when
     `machine_says_yes` takes the string "yes" for a yes, which the case of `machine_yes.said_yes`
     alone does not see.
   - C143: the correction's `cwd` is a worktree of another repository that has its own
     `.lem/settings.toml`: the worker sends nothing (`switch.repository_uses_lem` compares
     `common_dir(...).parent` with the checkout). The case goes red when that comparison is taken
     out; the kept cases do not, since they only remove the team file.
   - C146: a link in the workspace's own waiting folder that points at an ordinary text file of
     the owner's: the worker refuses it with the code `not-waiting` (`worker.state_of`,
     `given.is_symlink()`), the link is still there, and its target keeps its bytes. Without the
     `is_symlink` check the worker reads the target, removes the link and refuses with
     `correction-form` (`worker.taken`), so the case asserts the code and the link, not only
     a refusal and the target's bytes. Red when the `is_symlink` check is taken out.
   - C147: the hand-off write (`handoff.py`, `O_CREAT | O_EXCL`) on a path where a file is already
     there, and on a path that is a link to a file of the owner's: each refused, and the file or
     the link's target keeps its bytes; the mode 0600 is checked already. Take the case of
     3c6f30c58 (`test_handoff_file_is_private_exclusive_and_never_follows_a_link`). Red when
     `O_EXCL` is taken out. `O_NOFOLLOW` beside `O_EXCL` shows nothing a test can see: with
     `O_CREAT | O_EXCL` a link at the path fails with `EEXIST` whatever the flag (POSIX `open`),
     so no case claims it (decision 3).
   - C151: the case calls `handoff.handed`, the hook's own path, never `handoff.started` alone,
     with `subprocess.Popen` stood in. The stand-in records its one call and each method called
     on the object it returns, and `subprocess.run`, `call` and `check_call` are stood in to
     record a call too. Asserted: exactly one `Popen` call, with `stdin`, `stdout` and `stderr`
     each `DEVNULL` and `start_new_session=True`; no `wait` or `communicate` on its object; no
     call of `run`, `call` or `check_call`. Take the arguments check of the case of 3c6f30c58
     (`test_hook_starts_a_detached_worker_without_pipe_or_wait`), moved onto `handed`. Red when
     the start inherits a stream, waits for the worker, or `handed` starts it by another call
     than `started`'s `Popen`.
2. **The hook's entry and its event.** Serves criterion 1, rows C150, C155, C157 and C158. Tests
   first. Files: a new `tests/hooks/test_entry.py`, and `tests/unit/addons/flow/test_corrections.py`
   for C158.
   - C157, the wiring: `serve.answer` in-process, with `raw.event` giving the `cwd` of a main
     checkout that holds Lem's settings (the kept case's repository) and `serve.start` stood in
     to record its calls. With `LEM_SERVE=off` in the environment it gives to `answer`: no call.
     With the same environment and no `LEM_SERVE`: one call, for that checkout. Red when
     `answer` does not pass its own environment to `wanted`.
   - C150: `raw.event` on an OS pipe whose write end stays open, with `raw.WAIT` set to 0.2 in
     the case and the real clock (no stand-in clock: the candidate's makes `select` return at
     once, so its half-object case stays green with the guard taken out). `raw.event` runs in a
     thread that the case joins with a bound of 10 seconds, and the case asserts that the thread
     ended and what it returned. The bound is no timing assertion: it only turns a hang into a
     red. Two inputs:
     - a whole JSON object and no end of file: that object;
     - half an object, then nothing: `{}`. Red when the read waits for the end of the file, or
       when `select` gets no time limit: the thread is still alive at the bound.
     No input claims the deadline guard of `next_chunk` (`left <= 0`): no input reaches it
     reliably (the ladder's decision of question 6; see "What it will not verify").
     The case of 3c6f30c58 (`test_stdin_returns_one_whole_event_or_stops_at_deadline`) gives
     only the first input.
   - C155: `main.main` in-process, with `sys.argv` and `os._exit` stood in: a selector whose
     `answer` raises one of `FAILURES` exits 0 with no output; with `versions.app_root` giving
     None, a selector that would print says nothing. The case of 3c6f30c58 for the absent app uses
     `stop`, which says nothing anyway: use a selector that prints on that event. An unknown
     selector gives `""` from `run` itself; its case asserts `run`, since `main` hides any fault.
     Red when the `try` of `main` is taken out, and when the check of `app is None` is.
   - C158: the import check that is there (`::test_the_hooks_reach_no_writer_of_lems_home`)
     takes one more assert: each top-level module a file of `src/lem/hooks/` imports is in
     `sys.stdlib_module_names` or is `lem.hooks`. Fold the check of 3c6f30c58 into it, with no
     second walk of the files. The same walk (`imported`) also takes each call of
     `import_module` whose argument is a text literal, and asserts that each such module, and
     each module that `main.SELECTORS` names (the one import by name the hooks make, in
     `main.run`), is `lem.hooks` or under it. Red when a hook imports `msgspec`, by an import
     line or by `importlib.import_module("msgspec")`, and when a selector names a module outside
     `lem.hooks`.
3. **The load fence.** Serves criterion 1, row C156 and the input X072. Tests first. File: a new
   `tests/hooks/test_load_fence.py`.
   - C156: `load_fence.answer` on a `PreToolUse` event of Bash whose command is an entry of the
     team's `[checks] tests`, with `[load] slots = 1` in the marked home's `machine.toml`: denied,
     the reason holding the line with `lem fence -- ` before the test. The same event with no
     `LEM_TASK`: nothing. A command that is no test run: nothing. A `machine.toml` whose
     `[load] slots` is `"two"`: nothing from `main`, on that same Bash event of a test run, never
     on an empty event (the flaw of the case of 3c6f30c58). The same for a `machine.toml` whose
     `load` is no table at all (`load = "two"`): nothing from `main`. The app refuses both files
     (`settings.machine.Load`), and the row's rule is "nothing on a bad machine file". Red when
     the check of the task's name goes, when the deny goes, and when `levels_of` falls back to
     the defaults on a bad file.
     The load's own path, on a machine that counts no places (`[load] slots = 0`, `start = 40`),
     with `load_fence.load_now` stood in and the same Bash event of a test run: a load of 40.0
     is denied, the reason naming the load; 39.9 gives nothing; `start = 0` at a load of 99
     gives nothing. Red when `answer` returns at once for `slots <= 0`, and when the compare
     moves off "at or above".
     The case of `load = "two"` is red on the branch today: `levels_of` takes a `load` that is
     no table for an empty one and gives the defaults (40.0, 2), so the fence denies (the
     defender's probe of 2026-12-11 printed `(40.0, 2)`). That is a defect of the code, so by
     decision 1 a builder starts for task 3. Its change: `levels_of` raises TypeError for a
     `load` that is no table, as it does for `slots = "two"`, and the module's docstring ("on
     any failure, it prints nothing") then holds.
   - X072: a table of shell lines and the line the fence offers, one row each (ids for each row),
     with the one entry `pytest` in the team's `[checks] tests`: a plain test run, `A=1` before
     it, each wrapper the fence reads past (`wrapper_words.py`: `env A=1`, `timeout 900`, `time
     -p`) before it, two test runs joined by `&&`, a test run after a pipe, and a line with no
     test run (None). `uv run` is no wrapper of the fence: `uv run pytest -q` gets no offer with
     this entry (the reviewer's probe), so it is no row. Take the rows of 3c6f30c58
     (`test_load_fence_inserts_one_prefix_at_each_test`) and add the rest. Red when `fenced`
     puts the prefix once only, and when `test_start` drops the walk past the wrapper (the rows
     of `timeout 900` and `time -p` then get None).
4. **The request to Jev.** Serves criterion 1, rows C152 and C153. Tests first. File:
   `tests/unit/addons/flow/test_corrections.py`.
   - C152, the limit: two corrections whose requests are, by `judge_jev_wire.size_of`, exactly
     32,000 and 32,001 bytes (the owner's text padded to the size). The first goes to the
     stand-in Jev once; the second makes no call and is queued with no probability. The test
     writes the number 32,000 itself, never `wire.LIMIT_BYTES`, so a moved limit or a `>=` for
     `>` in `question.asked` goes red.
   - The request the worker sends is exactly the agreed one: its whole JSON body equals a value
     the test writes out, `{"model": M, "state": {"the agent's last message": PREVIOUS, "the
     owner's reply": OWNER}, "questions": {"lesson": {"instructions": ASKED, "criteria":
     {"true": LESSON, "false": NO_LESSON}, "type": "noul"}}}`, with M, PREVIOUS and OWNER the
     case's own texts and the three question texts from `question.ASKED`, `LESSON` and
     `NO_LESSON`. No part of it comes from `question.request_of`, so a break in it is not
     copied into the expected value. The kept case checks the `state` alone. Red when a key or a
     value is added anywhere in the body, the question's `criteria` too (a `cwd` there), and
     when a text of the correction other than the two goes out.
   - A time-out of the call is one line of the correction log, the message queued nothing, and
     the worker ends with no fault. Take the time-out part of the case of 3c6f30c58
     (`test_only_agreed_request_fields_reach_the_judge_and_failure_is_logged`), not its 500 part,
     which the kept cases hold. Red when the worker lets the time-out through. No case imports
     from another test module (a flaw of 3c6f30c58's `test_correction_request.py`).

## Decisions of the plan

1. A task of this plan is tests only, so the tester writes it, and a builder starts only for a
   test that is red on the branch. Rests on `stages/build.md` (a builder writes code only) and on
   the ask, which changes no behavior.
2. The new cases of the hooks go in `tests/hooks`, where the area's tests are, and not in
   `tests/unit` as the merged list names the level, so one area stays in one folder. Both
   levels run in every landing (`tests/levels.py`, `FAST`). The cost is not the same: `unit`
   runs on four xdist workers and `hooks` in one process (`tests/levels.py`, `parallel`), so the
   new cases there run one after the other. They are in-process cases of milliseconds, but the
   C150 case, about 0.4 seconds (unmeasured estimate). So the level `hooks` gets about one
   second more in all, against a part of that on the unit level's workers. The tester reports
   the measured time of `tests/hooks` before and after its run.
3. C147 claims no case for `O_NOFOLLOW`: no test can tell it apart while `O_EXCL` is there. The
   report names it under what is not verified.
4. The rows C152 and C157 take no case of 3c6f30c58: the candidate's cases check again what
   the kept tests check. Each row gets the one case the kept tests lack instead (the limit's
   boundary of C152, task 4; the wiring of `serve.answer` of C157, task 2).

## What it will not verify

- `O_NOFOLLOW` of the hand-off write (decision 3).
- The real Claude Code's stdin: C150 uses an OS pipe, which is what Claude Code writes to.
- The deadline guard of `raw.next_chunk` (`left <= 0`). It only keeps `select` from a negative
  time limit when a chunk came after the deadline. Its own break (the guard taken out) went red
  in 2 of 10 runs of a trickle input, with ValueError; the other 8 gave `{}`. With the guard, all
  10 gave `{}` (the defender's probe, 2026-12-11). A case that is red only now and then on its
  break proves nothing, so none claims it. Input 2 of C150 holds the row's rule.

## Plan talk

Who argued the plan:

- the reviewer: Codex, seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`; its status line
  showed "GPT 6.2 Sol high". It sat alone, and it is another model family than the defender's.
- the defender: Claude Code, Opus 5.5 at effort high (its status line).

Seven turns, thirteen questions, within the bound of 4 × 13 + 2. Each "settled" line was settled
by the two, not checked by the review.

1. C140: the hook's own read (`corrections.machine_says_yes`) was never checked on
   `collect = "yes"`. Repaired (ca01bd42d): an assert in task 1. Settled by the two, not checked
   by the review.
2. C153: a key-set check lets a local path inside the question's `criteria` go out. Repaired
   (f2214c6de): the whole body equals a value the test writes. Settled by the two, not checked by
   the review.
3. C146: without `is_symlink` the worker still refuses (`correction-form`) after it reads the
   target and removes the link. Repaired (fd6e03c9d): the case asserts `not-waiting` and the link.
   Settled by the two, not checked by the review.
4. C152, decision 4: the kept long case is 41,108 bytes, so a moved limit stays green. Repaired
   (e5c586a97): a boundary case at 32,000 and 32,001 bytes; decision 4 changed. Settled by the
   two, not checked by the review.
5. C156: a `load` that is no table gives the defaults and a deny. Repaired (d05885c41): the case
   is red on the branch, and a builder of task 3 makes `levels_of` refuse it. Its change sits on
   no decision of the plan: on the row's rule "nothing on a bad machine file", the app's refusal
   of the file (`settings.machine.Load`) and the module's docstring. The reviewer: closed, at the
   cause. Settled by the two, not checked by the review.
6. C150: the deadline guard of `raw.next_chunk`. Repaired once (327fd9fb6: the real clock, a join
   bound, three inputs); the reviewer held the third input: a gap between writes can span the
   deadline, and without the guard 4 of 5 of its probe runs still returned `{}`. The defender had
   no refutation. A design choice: the plan as the talk left it (input 3 kept, with its claim)
   against input 3 and its claim taken out, input 2 holding "no event at the deadline". It goes
   to `stages/plan.md`, step 5. Decision 5 (`--by gate`, checkable): B. The defender's probe of 10
   runs went red without the guard in 2 only, so input 3 and its claim left task 2, and the guard
   is under "What it will not verify".
7. C157, decision 4: every kept assert calls `serve.wanted`, so `answer` may pass another
   environment. Repaired (bedb59b5b, 309f0c596): a case of `serve.answer` in task 2; decision 4
   changed. Settled by the two, not checked by the review.
8. C151: the candidate's case calls `started` alone. Repaired (332c5b7e5): the case goes through
   `handoff.handed`. Settled by the two, not checked by the review.
9. C156: no row reaches the load threshold with `slots = 0`. Repaired (12a1fe946): three rows with
   `load_now` stood in. Settled by the two, not checked by the review.
10. C158: an `importlib.import_module("msgspec")` passes the AST check. Repaired (e17564239): the
    walk takes `import_module` calls with a literal, and the modules of `main.SELECTORS`, and
    each must be under `lem.hooks`. The reviewer held: that refuses a literal of the standard
    library, which C158 allows. The defender refuted: the one call is `main.py:65`, with a
    variable. The reviewer held again: a rule for future code that C158 does not state. A design
    choice: the repaired check against the check without the literal rule (SELECTORS only). It
    goes to `stages/plan.md`, step 5. Decision 6 (`--by gate`, cheap): the repaired check stays.
11. X072: `uv run` is no wrapper of the fence. Repaired (db01c3e6c): the rows take `env A=1`,
    `timeout 900` and `time -p`, with the entry `pytest`. Settled by the two, not checked by the
    review.
12. Decision 1: the reviewer read the worktree's older `stages/build.md`; the defender refuted
    with the installed one (lines 22-24: the tests are the tester's). The reviewer held: step 2
    gives each code task a builder and does not make a red test its condition; decision 1
    supplies it. The defender refuted with step 1's marks and step 2's brief ("its code makes
    pass each test the tester wrote first"). The reviewer held again. A design choice: decision
    1 as it stands against a builder for each task whatever its tests show. It goes to
    `stages/plan.md`, step 5. Decision 7 (`--by gate`, cheap): decision 1 stays.
13. Decision 2: "the cost is the same" was false (`unit` on four workers, `hooks` in one
    process). Repaired (4fd0ba0c4): decision 2 states the cost, about 1 second (unmeasured
    estimate), and the tester reports the time. Settled by the two, not checked by the review.

Mechanisms a repair added: one, the change of `levels_of` (question 5), at the cause by the
reviewer's word. The other repairs add test cases, not mechanisms.

Raised, not argued (turn 4): the new C140 assert passes on the base with the same hook code, so as
its own test line `lem criteria red` refuses it there (task 1, C140;
`src/lem/model/landing/checks_red.py::problem_of`). The same holds for most cases of this plan,
which add tests to code that does not change. The review before the pull request checks it.

No addition was refused as unpriced.

What changed in the plan: task 1 takes C140 and checks C146 by its code and the link, and C151
through `handed`; task 2 takes C157's wiring, the real clock of C150 and the literal imports of
C158; task 3 takes the bad `load`, the load threshold and the fence's own wrappers; task 4 takes
C152's boundary and the whole body of C153; decisions 2 and 4 changed; e60bb6a16 corrects the
counts of the rows; decision 5 of the ladder took input 3 out of C150.
