# The fixes of the review of go alone

careful: yes, because task 1 decides whether Lem takes a question's option for the owner or sends it to him ("A decision that is the owner's is taken without him"), task 2 decides which tasks get the owner's merge mark and so whether a pull request says it ran without him and whose merge it is ("A pull request says green when it should not", "The landing lets through a change that should not land: one a person should merge"), and task 3 moves the test that stands as a criterion's proof ("A criterion's test is taken as its proof when it is not").

The merge review of pull request 216 (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`,
squash commit `2c74b36df`, base `bbb77cbc3`) confirmed must-fix 1, 2 and 3 and should 4 of its
review 2. This plan fixes those four and nothing else of that review.

## Acceptance criteria

Size: full, because the four fixes reach three rules of pull request 216: the night's path, the take of the owner's word on a joined machine, and the merge mark of "busy".

1. A night's task that the owner took back with "with me" and then sent on with "go alone" goes alone by his word: its next question takes its recommended option, and after his No to its criteria Lem approves them without him. His "go alone" on a night's task with no "with me" before it does the same from his word on. A night's task with no word of his since its open keeps the night's path.
   1. The night opens task tidy-export-names at 02:00.
   2. At 08:00 the owner says "with me" on it.
   3. At 08:30 he says No to its criteria.
   4. At 09:00 he says "go alone" on it.
   5. Its next question takes its recommended option, is logged as a decision of Lem's, and does not reach his Inbox.
   6. `lem criteria approve tidy-export-names --alone` approves its criteria without him.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_alone_rule.py` in `tests/unit/owner/test_alone_rule.py`, `tests/unit/owner/alone_world.py`, `tests/unit/asks/world.py`, `tests/fakes/plannotator.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_alone_criteria.py` in `tests/unit/owner/test_alone_criteria.py`
2. A question that still waits on a joined machine after it took the owner's "busy" is taken at a later look of the two machines, also when both already hold the same "busy", whichever of the two joined the other.
   1. The MacBook and the Mac mini are joined; the mini sleeps, and its task export-notes-in-order waits on a question in the owner's Inbox.
   2. He types `/lem busy` on the MacBook at 08:00.
   3. The mini wakes at 09:00 and takes "busy" before its Inbox answers, so the question stays open.
   4. At a later look of the two machines, the mini takes the same "busy" again: the question leaves his Inbox with "No longer asked: you are busy", and takes its recommended option.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_busy_peers.py` in `tests/unit/addons/outside/test_busy_peers.py`, `tests/unit/owner/alone_world.py`, `tests/unit/asks/world.py`, `tests/fakes/plannotator.py`
3. The proof of criterion 4 of pull request 216 (the breaker still stops a task that went alone) is a test of its own: on the base of pull request 216 it fails in the breaker's case itself, not at the import of a module that the case does not use.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_breaker_proof.py` in `tests/unit/owner/test_breaker_proof.py`
4. A "busy" that reaches a machine after the owner's newer "with me" on a task leaves that task without the owner's merge mark: its pull request does not say that it ran without him, and its merge goes as for any task he was with.
   1. At 10:00 the owner says "with me" on gift-note-in-export.
   2. A "busy" of 09:00 reaches this machine later, from the joined Mac mini.
   3. gift-note-in-export gets no merge mark from that "busy", and the merge agent reads it as a task of his.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_busy_marks.py` in `tests/unit/owner/test_busy_marks.py`, `tests/unit/owner/alone_world.py`, `tests/unit/asks/world.py`, `tests/fakes/plannotator.py`

## How it works

Whether a night's task takes the night's path, after this plan:

```mermaid
flowchart TD
  A["The night opens the task"] --> B{"A word of his on it since its open"}
  B -->|"none"| N["The night's path"]
  B -->|"with me, the newest"| W["It asks him"]
  B -->|"go alone, the newest"| G["It goes alone by his word: its questions take their options"]
```

## Tasks

1. **The night's path ends at the owner's first word on a night's task.** Criterion 1.
   `src/lem/model/owner/alone.py`: `night_path` holds only while the task's word is the one the
   night's open wrote (`app/tasks/opening.py` writes `mode` `alone` with `mode_since` equal to
   `opened`), or while a record of a release before has no moment (`mode_since` none). A later
   "go alone" makes `alone(...).by` `"word"`, so `takes_options` is true and
   `model/criteria/approvers.py` takes `--alone` over his No as for a task of the day. Read each
   caller of `night_path` (`model/owner/turns.py`, `model/criteria/approvers.py`,
   `model/criteria/alone_approval.py`, `model/criteria/skip.py`) and say in the report what each
   does for the run of criterion 1.
   The stages must take the same path as the code (question 3 of the plan talk): after his word
   on a night's task its criteria take the path of a task of the day (`alone_approval.of_the_day`,
   which refuses `not-read` without the personas' read), but two stage lines still route by
   `night` in `lem task show`, which stays set for ever (`app/tasks/listing.py`, `Row.night`).
   Change them to route by the night's path, `alone_by` is `night`, as
   `skills/lem/stages/interview.md` already does in its "Without him" part: the fast track's list
   of who gets no approval in his name in `skills/lem/stages/new.md` (the bullet "A task of the
   night" and the line before the list), and the read again on a changed text "In a task of the
   day" in `skills/lem/stages/plan.md`, step 1, which is every task whose path is not the
   night's. A night's task with no word of his keeps `alone_by` `night`, so its path in the
   stages does not change. Tests: the run of criterion 1 as a unit case in
   `tests/unit/owner/test_alone_rule.py` (the rule) and `tests/unit/owner/test_alone_criteria.py`
   (the approval over his No), each failing on `main` before the fix. Also a case that a night's
   task with no word since its open keeps the night's path. Step 6 of criterion 1 stays in the
   owner's words; the command it names takes its file, as `cli/criteria/approve.py`, `wrong`,
   requires (question 7 of the plan talk). So the case of the approval over his No in
   `tests/unit/owner/test_alone_criteria.py` takes the command's own words for step 6, `lem
   criteria approve tidy-export-names --file FILE --alone` with the task's criteria file: `wrong`
   of `cli/criteria/approve.py` finds nothing wrong in them, and `run` of the same module with
   their `Call` (`slug`, `path`, `alone`) returns the approval by `alone` and writes it in the
   record. On `main` that `run` is refused with `said-no`. No test of this repository calls a
   command through Click's runner, so the case calls the command's `Call`, `wrong` and `run`, as
   the command does after Click parses the line.
2. **"busy" between joined machines: the same word sweeps again, and a late "busy" marks no task
   whose "with me" is newer.** Criteria 2 and 4.
   - `src/lem/addons/peers/busy_take.py` and `busy_word.py`: at a look that finds the same
     "busy" on both machines, each machine's take runs the sweep again, on the side that looks
     and on the side it reaches: the look sends its word by the `POST` of `/api/busy` also when
     the two words are the same "busy", so the existing case of
     `tests/unit/addons/outside/test_busy_peers.py` that counts the looker's `POST`s changes with
     it. A word that is older stays untaken as today, and a same "back" sends and runs nothing.
   - The same word runs the sweep only, never the marks of `busied` (question 6 of the plan
     talk): a new function beside `busied` in `app/owner/busy.py` runs `busy_repos.sweep_of` in
     each repository, on the tasks of `busy_marks.going` that go alone by "busy" and whose asks
     still owe him something: a question of his open in their record, or an effect still due
     (`ask.due`, a withdrawal that failed); and nothing else; `busy_repos.reached` does not run.
     A task with only an effect due gets the run of its due effects alone (`app/asks/due.py`,
     `ran`, as `alone_acts.ran` calls it), with no read of his replies and no write but the one
     that clears an effect that ran (question 5 of the plan talk): the Inbox look runs due effects
     only for a task with no live session (`addons/inbox/asks.py`, `one`), so a withdrawal that
     failed in the sweep and again in the live session's `lem ask show` waited for his next reply
     until now. Each due effect keeps its idempotency key, so a run beside the session's own
     changes nothing a second time (`app/asks/due.py` docstring).
     A task that takes no sweep gets its mark when it acts alone, as every act of a task that goes
     alone writes it (`model/task/merge_mark.py`, `acted`), and the same word on the machine that
     first heard it is `lem owner busy` typed again, which keeps `busied` as it is.
   - A "back" said while a sweep reads the Inbox wins (question 1 of the plan talk). The sweep of
     "busy" on one task (`app/owner/busy_task.py`, `one_swept`, through `app/tasks/alone_one.py`,
     `gone`) reads his replies in the Inbox first and writes after; nothing reads the machine's
     word between the two. So the make that `committed` runs for a word of "busy" reads
     `busy.json` (`store/busy.py`, `read`) on the record's write and changes nothing, with no
     pick and no withdrawal, when the word in force is no longer that "busy": a "back", or a
     newer word. One rule for every sweep of "busy", the first one too. What it sits on: the
     same-word sweep of this task, which starts with no new word of his (the ask's fix 2,
     criterion 2). The failure it prevents: a question withdrawn and its option taken after he
     said "back", which no decision's log gives back to him as a question. The input: "back"
     typed in the seconds of the sweep's Inbox read; rare, and the same-word sweep runs it
     unasked, at each look. What stays: "back" written between that read and the record's write,
     a span of one local write with no lock shared by `busy.lock` and the record's lock (an
     unmeasured estimate), which the plan accepts. A unit case plays it: "back" written by the
     fake Inbox's read of replies, and the sweep's write leaves the question open and takes no
     pick.
   - The cost bound: a look may run every 5 seconds (`addons/peers/look.py`, `LIST_FRESH`), so the
     sweep of the same word reaches only a task that goes alone by "busy" and still has a question
     of his open or an effect due in its record; with neither, it reads no Inbox and writes no
     record. A unit case holds that: a same "busy" taken twice with no open question and nothing
     due reads the Inbox's fake zero times and leaves each record's revision as it was, also for
     a task with no merge mark. Another case plays the run of question 5: the sweep closes the
     question and its withdrawal fails, the fake Inbox answers again, and the next take of the
     same "busy" sends the withdrawal.
   - `src/lem/app/owner/busy_marks.py`: `marked` skips a task whose "with me" is newer than the
     heard "busy" (the rule of `alone.busy_holds`). Keep the mark for every other task that did
     not end, as today. The skip is read on the record the write is given, inside the change that
     `app/decisions/writing.py`, `updated`, runs under the record's lock, not only in the filter
     of the list read before it (question 2 of the plan talk): a "with me" written between the
     list and the write then still wins. The change gives the record back unchanged for such a
     task, and `marked` names only the tasks it marked.
   - Tests: the run of criterion 2 in `tests/unit/addons/outside/test_busy_peers.py`, in both
     directions of the join, and the run of criterion 4 in `tests/unit/owner/test_busy.py`, each
     failing on `main` before the fix; the cost bound as a unit case.
3. **Criterion 4 of pull request 216 gets its own proof.** Criterion 3.
   Move the case `test_a_task_that_goes_alone_and_trips_the_breaker_holds_and_its_message_goes_out`
   out of `tests/unit/owner/test_lem_takes_options.py` into a file of its own
   (`tests/unit/owner/test_alone_breaker.py`), with only the imports it uses, and change the test
   line of criterion 4 in `docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md` to that file.
   Run it on `bbb77cbc3` (the base of pull request 216) with the file laid over it, as the landing's
   check of the criteria does, and put the exact line where it fails, and why, into the report.
   What it can fail on there (question 4 of the plan talk): criterion 4 of pull request 216 says
   the breaker stops a task that went alone "as it does today", and the breaker's rule is the same
   on that base: `model/owner/held.py`, `hold_rows`, returns the breaker's row before it reads
   whose turn it is, on `bbb77cbc3` and on `2c74b36df` alike, and the reviewer's run of the hold,
   the row and the Inbox's draft gave the same result on both. So no form of the case fails on
   the base at the breaker's rule, and the plan does not try one. What pull request 216 added to
   that criterion is the task that goes alone by the owner's "busy": `records/busy.py` and the
   `busy` of `model/owner/looks.py`, `Look`, which are not on that base. The new file imports
   only what the case uses, so on the base it fails at that part of the case, the owner's
   "busy" (the import of `lem.records.busy`, which the case's `busy` run uses), and at nothing
   the case does not use: that is criterion 3 as the owner approved it. The case keeps both runs,
   by his word and by his "busy"; the report quotes the base run's last lines. The ladder took
   this reading (decision 5, by the personas). Two facts the brief check of that decision found:
   the case also uses `unit/owner/alone_world.py`, which pull request 216 added, so on the base
   the file fails at `lem.records.busy` first and at that helper after it; and the landing's proof
   (`lem criteria red`) runs each test line on this task's own base, `main`, where the breaker
   case passes, so the moved case is refused there as a proof (`model/landing/checks_red.py`,
   `PASSED`). So criterion 3's test line in this plan is not the moved case: it is a test that
   fails on `main`, such as a check that the test line of criterion 4 in
   `docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md` names the new file and that the
   file holds the case, or else `- no test: REASON` with the run on `bbb77cbc3` that the report
   quotes. The lead chooses which, by `stages/build.md`, "the criteria".

## Plan talk

Who argued the plan:

- The reviewer: Codex, GPT 6.2 Sol at high, as its pane's status line showed (the seat
  `codex/gpt-6.2-sol:high` of `.lem/settings.toml`); it sat alone, with no stand-in. Another family
  than the defender's.
- The defender: Claude Code, Opus 5.5 at high, as its pane's status line showed.

Seven turns, under the bound of 30 (4 × 7 questions + 2). Agreement carries no authority: the
review before the pull request reads each settled position as a claim.

The list, as the reviewer numbered it:

1. **Can an equal "busy" take a pick after "back"?** A same-word sweep reads the Inbox, then
   writes with the old word. Design choice. The defender refuted it first (the same window is in
   every sweep of `busied` today, and "back" keeps the picks, `app/owner/busy.py` docstring); on
   its hold, repaired it (`86950badb`): the sweep's write reads `busy.json` and takes nothing when
   the word in force is no longer that "busy". The reviewer held it again, a layer over the
   same-word sweep: `app/decisions/writing.py`, `committed`, runs the make before
   `store/tasks.py`, `update`, takes the task's lock, and a wait on that lock (`app/sessions/log.py`,
   `reached`) leaves "back" a gap. Goes to `stages/plan.md`, step 5: the decision it logs is below.
2. **Which task record controls the merge mark?** The skip of a newer "with me" read only in the
   list's filter misses one written before the write. Settled: repaired (`a46134b4f`), the skip is
   read on the record the locked write is given; the reviewer: closed, a layer over Task 2's
   merge-mark pass, which rests on criterion 4. Settled by the two, not checked by the review.
3. **Which stage path does Task 1 use after his first "go alone"?** Two stage lines route by
   `night`, which stays set, while the code takes the day's path that needs the personas' read.
   Settled: repaired (`a6b8211ca`), task 1 changes `stages/new.md` and `stages/plan.md` to route by
   `alone_by` is `night`, as `stages/interview.md` does; the reviewer: closed, at the cause.
   Settled by the two, not checked by the review.
4. **What base failure can Task 3 use as proof?** The breaker's rule is the same on `bbb77cbc3`
   and `2c74b36df` (`model/owner/held.py`, `hold_rows`). Design choice. The defender repaired it
   first (`3a6c45723`): the new file imports only what the case uses, and on the base it fails at
   `lem.records.busy`, which the case's `busy` run uses; criterion 3 rules out only "a module that
   the case does not use". The reviewer held it twice: a failure at collection is not a failure in
   the breaker's case, and Done when asks for one for criterion 4's reason
   (`model/landing/green_proof.py` tells a missing support from the behavior). Goes to
   `stages/plan.md`, step 5.
5. **Can the equal-word sweep finish a withdrawal after one Inbox send fails?** The sweep closes
   the question in the record; the withdrawal fails in the sweep and in the live session; the
   Inbox look runs due effects only with no live session (`addons/inbox/asks.py`, `one`). Design
   choice. The defender refuted it first; on its hold, repaired it (`98f839000`): the same-word
   sweep also runs a task's effects still due. The reviewer held it again, at the cause: a page
   stop has no key (`model/asks/owed.py`, `stop_of`), so the sweep and the session can stop one
   page twice (`app/asks/due.py`, `run`). Goes to `stages/plan.md`, step 5.
6. **How does the equal-word path meet the no-write bound?** `busied` writes marks in
   `busy_repos.reached` before any sweep. Settled: repaired (`397907288`), the same word runs the
   sweep only, never the marks; the reviewer: closed, at the cause. Settled by the two, not
   checked by the review.
7. **How does the owner run criterion 1, step 6 as written?** The command it names has no
   `--file`, which `cli/criteria/approve.py`, `wrong`, refuses. Settled: refuted first (the
   criterion is his approved text), then repaired (`410786538`): the case takes the command's own
   words with the file, through `wrong` and `run`; the reviewer: closed. Settled by the two, not
   checked by the review.

The mechanisms the repairs added:

- The skip of a newer "with me" on the locked write (question 2): a layer over the merge-mark pass
  of Task 2, which rests on criterion 4 (the reviewer's word).
- The read of `busy.json` in the sweep's write (question 1): a layer over the same-word sweep,
  which rests on the ask's fix 2 and criterion 2 (the reviewer's word); a design choice.
- The run of due effects in the same-word sweep (question 5): a change of the decision on fix 2
  (Decisions, third bullet); the reviewer's issue with it makes it a design choice.

The design choices, after the talk, by `stages/plan.md`, step 5 (the decisions log of the task):

- Question 1, decision 4, by the gate (cheap): the plan as it stands, the read of `busy.json` in
  the sweep's make, with the gap of the record lock's wait accepted. Reversing it later is one
  small change (the read inside the locked change of `store/tasks.py`, `update`), and its bad
  outcome is a logged pick he can overturn.
- Question 5, decision 3, by the gate (checkable): the plan as it stands, open questions and every
  due effect, page stops too. A second stop of one page changes nothing: `adapters/plannotator_stop.py`,
  `stop`, returns on `ProcessLookupError` when the page's group is gone, and
  `adapters/plannotator_ends.py`, `stop`, returns before any signal for a page of an earlier
  command that holds its decision.
- Question 4, decision 5, by the personas (developer and teammate, two of two, one family): the
  plan as it stands, with the two facts of its brief check now in task 3.

The decision on fix 2's same-word sweep was named by questions 1, 5 and 6. No question was raised
after the list, and no addition was refused as unpriced.

What changed in the plan: task 1 changes two stage lines (question 3) and takes the command's own
words in the case of criterion 1, step 6 (question 7); task 2 reads the newer "with me" on the
locked write (question 2), runs the sweep alone with no marks on the same word (question 6), runs
the effects still due (question 5), and reads the machine's word at the sweep's write (question
1); task 3 drops the try at a base failure in the breaker's rule and says where the case fails on
the base (question 4).

## Decisions

- Fix 1 reads the night's own word by its moment against the task's open, the review's cheap fix,
  not a new key of the record: no record form changes, so no second release is needed.
- His "go alone" on a night's task with no "with me" before it counts as his word too (criterion 1,
  second sentence): one rule, "his newest word on the task wins", and a "go alone" he typed means
  that its questions take their options, which the night's path does not do.
- Fix 2 sweeps again only a task whose asks still owe him something, a question of his open or an
  effect due (question 5 of the plan talk), since a sweep of every task every 5 seconds on both
  machines would read the Inbox for nothing; and it runs the sweep alone,
  not `busied` with its marks, since the ask says "run the sweep again on the same word" and a mark
  waits for the task's first act alone (question 6 of the plan talk).
- Should 5 of that review (`app/asks/put.py`, the rule read before the locked write) stays out:
  the ask names four fixes.

## What it will not verify

- Two real machines: the join is played with the fakes of `tests/unit/addons/outside/`, as pull
  request 216 did.
