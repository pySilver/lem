# One contract: a task runs with the owner, or autonomous from its start

careful: yes, because it reaches five topics of `flow.topics`: a decision that is the owner's taken
without him (Lem's picks for him go, and the autonomous path comes), a task's record lost or wrong
(records of 0.4.26 hold `mode "alone"`, `ApprovedBy "alone"` and `went_alone`), the landing letting
through a change a person should merge (an autonomous task's merge stays his), Lem reading a
project's settings wrong (`[ask]` and `[auto_pick]` go from the code but must still load), and a
change that bends a ruling (it replaces six bullets of `docs/rulings/rulings.md`, from his words).

Part 1 of `.claude/reviews/2026-12-07/plan-one-contract.md`, which the owner approved on 2026-12-07
about 14:25 CET; the inventory of what goes is `.claude/reviews/2026-12-07/contract-inventory.md`
(main at 62120d6f5). His words: "the contract should stay the same - we always conduct some
minimal required interactions. The `night` run is exceptional as there is nobody to answer.
Eventually we can have a task mode that works for `night` runs and any run we specifically want to
run autonomously from the start. Not "in the middle of execution" not at any point." "for night
task we expect user to do a PR review manually. We can mark those PR somehow".

## Acceptance criteria

Size: full, because it removes five words of the owner with their commands, their Inbox handling and Lem's picks (about 3,965 lines by the inventory), adds a key at the open, and changes the pull request's text and the rulings.

1. Only the exact key `--auto` on `/lem new` opens an autonomous task, and a task opened from other words, such as "go alone on this", runs with the owner and says so when it opens.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_auto_open.py` in `tests/unit/task/test_auto_open.py`
2. An autonomous task asks the owner nothing until its pull request, because Lem makes each choice from the project's own settings and notes; it stops and waits for him only when a safety check stops the work or the computer cannot go on (for example, a tool is missing).
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_auto_open.py` in `tests/unit/task/test_auto_open.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_autonomous_asks.py` in `tests/unit/owner/test_autonomous_asks.py`
   - test: `.venv/bin/python -I -B tests --level unit 'tests/unit/task/test_fact_question.py::test_a_task_the_key_or_the_night_opened_holds_nothing_for_the_fact[night]'` in `tests/unit/task/test_fact_question.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_hold_place.py` in `tests/unit/owner/test_hold_place.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_autonomous_queue.py::test_its_start_names_the_sessions_decision_and_no_word_of_the_owners tests/unit/task/test_autonomous_queue.py::test_the_board_gives_an_autonomous_task_its_turn_when_the_task_before_it_drops` in `tests/unit/task/test_autonomous_queue.py`
3. The pull request of a task that ran without the owner from its start, autonomous or a night's, explains itself where he sees it.
   1. The task `export-notes-in-order` opened with `--auto` reaches its pull request.
   2. The pull request carries the GitHub label `autonomous`.
   3. Its body opens with the line "Autonomous: it ran without the owner from its start; the merge is the owner's."
   - test: `.venv/bin/python -I -B tests --level unit 'tests/unit/landing/test_autonomous_pull.py::test_a_task_without_the_owner_from_its_start_gets_the_label_and_the_first_line[legacy-night]'` in `tests/unit/landing/test_autonomous_pull.py`
4. No agent merges an autonomous task: its pull request says that the owner reviews it before the merge, the merge agent's review goes to the owner and the board shows the merge as his, and Lem refuses the merge agent's merge of it.
   - test: `.venv/bin/python -I -B tests --level unit 'tests/unit/landing/test_autonomous_pull.py::test_the_merge_agent_may_not_merge_a_task_without_the_owner_mark_or_not[legacy-night]'` in `tests/unit/landing/test_autonomous_pull.py`
5. No word moves a task away from the owner or back once it runs.
   1. The task `export-notes-in-order` runs with the owner and waits on its interview.
   2. He types "go alone" in its session, from habit.
   3. The task stays with him and the question still waits; the session answers that a task is autonomous only from its open, with `/lem new WORDS --auto`.
   4. `lem task alone`, `lem task with-me`, `lem owner busy` and `lem owner back` are no commands any more, and "go alone", "with me", "busy" or "back" replied in a task's Inbox thread is an answer like any other text.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/cli/test_tree.py` in `tests/unit/cli/test_tree.py`, `tests/unit/cli/tree.json`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_old_words.py` in `tests/unit/owner/test_old_words.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_texts.py` in `tests/unit/owner/test_texts.py`
6. A task that began on Lem 0.4.26 goes on after the update: one the owner sent alone goes on autonomous with his merge, one he took back goes on with him, and an old "busy" state changes nothing.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_alone_rule.py::test_a_task_that_ran_only_under_busy_of_lem_0_4_26_goes_on_with_him_and_his_merge` in `tests/unit/owner/test_alone_rule.py`, `tests/unit/owner/alone_world.py`, `tests/unit/asks/world.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_criteria_note.py::test_a_task_that_went_alone_on_0_4_26_with_his_note_open_asks_nothing_and_takes_no_pick` in `tests/unit/owner/test_criteria_note.py`, `tests/unit/owner/alone_world.py`, `tests/unit/asks/world.py`
7. A settings file that still holds `[ask]` or `[auto_pick]` loads with no error and Lem does not change it, and `lem doctor` names each such table and its file, as a note and not a failure, as one that has no effect now and that the owner can remove.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/test_parked_tables.py` in `tests/unit/settings/test_parked_tables.py`
8. The rulings list states that a task runs with the owner or runs autonomously from its open: it replaces the bullets about 'go alone', 'with me', 'busy', 'back' and the pick Lem made for him when his answer waited too long, lets the line of an autonomous task come before green or not green in its pull request, and changes no other bullet, each with the date of the owner's ruling.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_texts.py` in `tests/unit/owner/test_texts.py`

## How it works

A task's way is chosen once, at its open.

```mermaid
flowchart TD
  A["The owner opens a task"] --> B{"Does the open carry the exact key --auto, or is it a night?"}
  B -->|"no"| C["It runs with him: the interview, his yes to the criteria, his merge when the merge agent calls him"]
  B -->|"yes"| D["It runs without him: the personas and the ladder decide, nothing asks him"]
  C --> E["A later word such as go alone changes nothing"]
  D --> F["The pull request carries the label autonomous and its first line says the merge is his"]
  F --> G["The merge agent writes its review and calls him; no agent merges it"]
```

## Tasks

Each task leaves the unit level of the files it touches and of their direct callers green, and
keeps the two-release rule of `AGENTS.md`: every Literal value and every member of a tagged union
that a record or a journal of Lem 0.4.26 may hold stays in its type (`Task.mode "alone"`,
`ApprovedBy "alone"`, `OwnerWait "plan"`, and each journal entry or decision kind that a removed
word wrote), and every struct field that 0.4.26 reads stays in its struct in this release, read
by no new code and written back with the value it holds (`Question.went_alone`, `Task.heard`,
`Task.plan_only_word`, and each other field the inventory lists): a field taken out would drop a
value 0.4.26 wrote at the next write, and 0.4.26 would then read its default (question 5 of the
plan talk). Each such kept value carries a comment that release 0.4.29 or later may drop it. A
test reads a record of the 0.4.26 form with each kept value set, writes it through the new code,
and finds each old key with its value in what it wrote.

1. **The key at the open and the one rule.** `lem task open SLUG --ask WORDS --auto` opens a
   task on the autonomous path: its record says `autonomous: true`, a new key of `Task` (false by
   default), and beside it `mode "alone"` with `mode_since` at its open, so that 0.4.26 reads the
   task as one that went alone. A night's open writes the same. The key is written at the open
   only, and nothing changes it: a part copies it from its feature (`model/task/part_record.py:part_task`)
   and a breaker's successor keeps it (`model/task/resumes.py:breaker_task`, a `replace` of the old
   task).
   The rule becomes two facts, in `model/owner/way.py` (the module limit of wemake keeps them out of `model/owner/alone.py`, which reads them; decision 25). `autonomous(task)`: the task runs
   without him now: `autonomous or mode == "alone"`, with no release field. In this code only the
   two opens write `mode "alone"`, with `autonomous` true beside it, so `mode "alone"` with
   `autonomous` false comes only from a going alone of 0.4.26: its own record, a night's of
   0.4.26, or a part or a breaker's successor that copied the mode from one. `from_start(task)`: it ran without him from
   its open, when `autonomous` is true, or when it is a night's task of 0.4.26 whose word is still
   the night's (`nights_word`); a task of 0.4.26 that went alone in its middle runs without him
   and did not from its start (question 4 of the plan talk); a part made after the update from
   such a feature gets the old line with its feature's moment (decision 23, the gate). `night_path` and every caller of the
   rule read `autonomous(task)`; `lem task show` and `lem task list` give `autonomous` (true or
   false) in place of `alone`, `alone_by` and `criteria_his`, and keep `night`. The way a task runs
   is read from its record, never from the flag of a call (question 12 of the plan talk): a
   retry of `lem task open` with the same slug and words whose way (autonomous for `--auto` or
   `--night`, as `app/tasks/opening.py:fresh` makes it) differs from the record's `autonomous` is
   refused (decision 22, the gate, question 12 of the plan talk), so a night's identical retry passes (`app/tasks/open_again.py:again`: the way is chosen once, at the open;
   the fix names `/lem drop SLUG` and a new open with the key), and the first lines of a task
   (`app/sessions/first_line.py:line_of`, `model/task/first_steps.py`) say from the stored record
   that it runs without him to a pull request whose merge is his, or, with him, the interview and
   his yes as now. A new open with `--auto` or `--night` refuses `--plan-only`
   (decision "`--plan-only` is refused on an autonomous open"). Serves criteria 1, 2, 4 and 6.
   Files: `src/lem/cli/task/open.py`, `src/lem/app/tasks/opening.py`, `src/lem/app/tasks/open.py`,
   `src/lem/records/task.py`, `src/lem/model/task/part_record.py`, `src/lem/model/task/resumes.py`,
   `src/lem/app/tasks/open_again.py`, `src/lem/app/sessions/first_line.py`, `src/lem/model/task/first_steps.py`,
   `src/lem/model/owner/alone.py`, `src/lem/app/tasks/alone_read.py`, `src/lem/app/tasks/listing.py`,
   the callers of `alone.alone` and `alone.night_path` (`git grep -n "alone\.\(alone\|night_path\|takes_options\)" src`),
   `tests/unit/cli/tree.json`, and tests under `tests/unit/task/` and `tests/unit/owner/`.
2. **The mark on the pull request.** The forge port's `open_pull` and `update_pull` take labels;
   the gh adapter passes `--label autonomous` on create and `--add-label` on edit, after `gh label
   create autonomous --force` with the label's color and description, which makes the label or
   updates the one that is there and reads no list (question 8 of the plan talk). The pull request
   as the forge reports it carries its labels: `labels` joins the gh fields
   (`adapters/forge_gh_shell.py:FIELDS`), `ports/forge_facts.py:Pull` and
   `model/landing/world.py:PullSeen` (a default of `()`), and `app/landing/propose_push.py:pulled`
   adopts a found pull request with no edit only when its title, its body and, for a task on the
   autonomous path, the label `autonomous` are all as the proposal wants them; a request whose
   label the owner removed gets the edit with `--add-label` (question 7 of the plan talk). `lem land propose`
   writes the owner's merge mark (`model/task/merge_mark.marked`, why `autonomous`) for each task
   whose `autonomous(task)` is true and that has no mark, in its first record write (the push's,
   `app/landing/propose_push.py:recorded`), before the proposal's text and who merges are made
   from the record (`model/landing/propose.py:153`):
   a task the key opened, a night's task, new or of 0.4.26, whose open wrote no mark, and a task
   of 0.4.26 that went alone and has its mark already (question 1 of the plan talk). The mark
   is what the board, the pull request's head and the merge notes read as his merge. And
   `model/landing/merge.py:authority` refuses the merger's merge of a task whose `autonomous(task)`
   is true, mark or not, beside its reason for the mark (`REVIEWS`): a night task of 0.4.26 already
   proposed at the update, whose criteria the owner then approves by his own word, has no mark until
   its next proposal (decision 20, the gate, question 1 of the plan talk). It gives the label to a
   task on the autonomous path, a night's too, and the head of its text
   (`src/lem/app/landing/pr_head.py`) opens with the line "Autonomous: it ran without the owner
   from its start; the merge is the owner's.", with green or not green directly below it, for a
   task whose `from_start` (task 1) is true. The line "It ran without the owner from ..." stays
   only for a task that runs without him and whose `from_start` is false, a task of 0.4.26 that
   went alone in its middle (its moments in `model/task/went_alone.py`); no date is compared. Serves criteria 3 and 4. Files:
   `src/lem/ports/forge.py`, `src/lem/ports/forge_facts.py`, `src/lem/model/landing/world.py`,
   `src/lem/adapters/forge_gh_shell.py`, `src/lem/adapters/forge_gh_pulls.py`, the forge fake under
   `tests/fakes/`, `src/lem/app/landing/pr_head.py`, the propose step that calls `open_pull`
   and its push's record write (`src/lem/app/landing/propose_push.py`),
   `src/lem/model/task/merge_mark.py`, `src/lem/model/task/went_alone.py`, and tests under `tests/unit/landing/`
   and `tests/contract/`.
3. **"busy" and "back" go, and the two parked settings tables do nothing.** The noun `owner`
   (`src/lem/cli/owner/`), the busy modules of `src/lem/app/owner/`, `app/tasks/alone_due.py`,
   `model/owner/owed.py`, `addons/inbox/busy_retry.py` and its call in `addons/inbox/schedule.py`,
   the route `/api/busy` (`addons/peers/busy_route.py`, `busy_take.py`, `busy_word.py` and their
   rows in `registry.py` and `routes.py`: a 0.4.26 board reads a 404 as no word, by the docstring
   of `busy_word.py`), `store/busy.py`, and the board's busy notice and its CSS go; a `busy.json`
   in Lem's folder is left and read by nothing. `[ask]` and `[auto_pick]` keep their classes in
   the settings so that a file that holds them loads, each read by nothing, with a comment that
   0.4.29 may drop it; `lem doctor` names each such table present in a file, with the file, as
   one that does nothing now and can be removed (`cli/doctor/old_settings.py` names `auto_pick.on
   = true` only today); the note says that no other setting takes its place. Inventory items 2 and
   3 list every file, reader and test. Serves criteria
   5, 6 and 7.
4. **The words "go alone" and "with me" go, with their Inbox handling and their wakes.** `lem task
   alone`, `lem task with-me`, `app/tasks/alone.py`, `alone_parts.py`, `alone_acts.py`,
   `alone_one.py`, `alone_reach.py`, `alone_unanswered.py`, `alone_wake.py`, `alone_way.py`,
   `model/task/alone_word.py`, `model/owner/words.py`, `app/owner/heard*.py`, `addons/inbox/words*.py`,
   the parts of `app/asks/inbox_words.py` that take one of the five words (its thread finder,
   `ids_of` and `threads_of`, stays: `app/asks/inbox_thread.py:read`, the path of every `lem ask
   took --inbox`, reads it; decision 19, the gate, question 6 of the plan talk), `app/sessions/owner_wake.py` and `board/duties/missed.py` go, with
   their rows in `lem ask show` and `lem ask took` (`words`), their tests and their fixtures. A
   reply of his in the Inbox whose text is one of the five words is a reply like any other, but
   for a reply that 0.4.26 took as his word: the reply search (`app/asks/replies.py:answering`,
   `of_thread`, through `app/asks/inbox_heard.py:answering`) skips a reply whose id is in
   `Task.heard`, in place of today's test of its text, so that a "busy" 0.4.26 took never comes
   back as a note on an ask that still waits; `Task.heard` stays for this release (question 5),
   and 0.4.29 may drop both (question 9 of the plan talk).
   Inventory item 1 lists every file, reader and test. Serves criteria 5 and 6.
5. **Lem's picks for him go, and the approval without him takes one rule for each way to run
   without him.** `model/asks/alone_picks.py`, `alone_put.py`, `guesses.py`, `app/asks/put_alone.py`,
   `put_taken.py`, `model/criteria/alone_decision.py`, `alone.takes_options` and every branch that
   reads it (`model/asks/place.py`, `placed.py`, `place_kept.py`, `page_cause.py`, `held.py`,
   `change_ask.py`, `change_follow.py`, `model/criteria/approve.py`, `approvers.py`, `skip.py`,
   `model/owner/turns.py`, `app/asks/put.py` and the files inventory item 1 lists under "Also read
   by") go. The approval without him keeps today's two rules, each for the tasks it serves now
   (questions 2 and 6 of the plan talk):
   - a night's task keeps `approvers.by_night` as it is, its fast track's `--small` too: the night
     is out of this change;
   - a task the key opened, and a task of 0.4.26 that went alone by his word, take the rule of
     `model/criteria/alone_approval.py`, which stays without its "busy" branch (`criteria_his`):
     the personas read the criteria on either track and never skip, `--small` is refused
     (`in_his_name`), and `--alone` approves only the criteria the newest read of the personas read
     (`unread`). So `/lem new Change the button text to Save --auto` takes the fast track, the
     personas read its one criterion, and `--alone` approves it;
   - every `--alone` approval keeps `app/criteria/approve_alone.py` and
     `model/asks/criteria_asks.py:approved_alone`, which withdraw a criteria's ask that still waits
     in the same write, so that a task of 0.4.26 that went alone with his note on the criteria
     open builds with no question left in his Inbox; the interview's "Without him", step 1 (his
     note goes into the criteria first), stays for such a task.
   `lem criteria approve --alone` is refused for a task that runs with him; `lem ask put` in an
   autonomous task sends nothing, as on a night. Serves criteria 2 and 6.
6. **The texts for agents and the rulings.** `skills/lem/SKILL.md`, the stage files, the prompts,
   `harness/README.md` and `harness/claude-code/*.md` name no "go alone", "go alone, plan only",
   "with me", "busy" or "back" and no `lem task alone`, `with-me`, `lem owner`; `stages/correct.md`
   loses its sections "go-alone, with-me" and "busy, back"; the interview's "Without him" and every
   branch that reads `alone` read `autonomous`; `stages/new.md` ("Open the task") passes
   `--auto` to `lem task open` only when the last word of his line, after `/lem new` and the ask,
   is the bare key `--auto`, outside backticks and quotes; it removes that one word from the ask's
   words and nothing else. The key anywhere else in the line, as in ``/lem new Document the
   `--auto` option in the export guide``, is a word of the ask, and the task runs with him; a line
   whose last word is the key and that the session cannot read as an ask and the key is a task with
   him too, the safe way (question 11 of the plan talk); the line it says when the task opens is
   the first line the app prints from the record (task 1); `SKILL.md` says once that a task is
   autonomous only from its open and that no later word changes it; `stages/night.md` names no
   "with me". In a task that runs without him, a night's too, the order of the ask asks nothing
   and holds nothing (`stages/new.md`, "One question when the read is not clear"): when more than
   one open task fits his words, the read queues it after each of them (`--after` once for each),
   and when none fits, the read takes no order; either way the session logs what it took with `lem
   decisions log SLUG --by lem` and his words. `--order` with no `--after`, which puts the hold
   `owner: order`, is for a task that runs with him only (question 3 of the plan talk; decision
   24 kept it, unsettled: no level of the ladder settled it, so the pull request is not green for
   it). `tests/unit/texts/word_limits.toml` and the texts' total stay within their limits.
   `docs/rulings/rulings.md`: the bullets of lines 18-20 and 21-24 lose their "busy" parts, 128-131
   loses "but his go alone lets the changed criteria go without it", 202-203 becomes "An autonomous
   task is never merged by an agent: he reviews its pull request", 223-228 becomes the one
   contract from his words (with him, or autonomous from its open by the exact key; no word in the
   middle; a night is autonomous), 229-231 goes with its tables, and 254-259 loses "Only his go
   alone moves a task away from him", and 117-118 ("the pull request says green or not green
   first") adds "after the line that says a task ran without him from its start", each with his
   day 2026-12-07. The bullets of lines 104-107 ("a task that goes alone get the read") and 236-238
   ("also in a task he sent alone") name the old words too, so they say "an autonomous task" in their
   place; every other bullet stays as it is (the experts' note on criterion 8). Serves criteria 5 and 8.
7. **The documentation.** The pages of `docs/` describe the one contract: `docs/when-lem-needs-you.md`
   (its section "When you go away" becomes the autonomous open, and lines 18, 45, 56-59, 81, 223,
   228 and 299-300 of the inventory), `docs/phone.md`, `docs/night.md` (the pull request's label and
   first line), `docs/index.md`, `docs/two-computers.md` and `docs/settings.md` (`busy.json`, `[ask]`,
   `[auto_pick]`); the backlog items that inventory items 1 and 2 name, which the change answers or
   makes moot, are removed with `git rm`. The page that says what an autonomous task does names the
   safety check of criterion 2 as the circuit breaker, in words a newcomer reads (the experts' note on
   criterion 2). `.venv/bin/zensical build --clean` builds the docs, and
   each changed page is under its word aim. Serves no criterion: the change makes these documents
   false.

## Plan talk

Who argued the plan:

- the reviewer: Codex, `gpt-6.2-sol` at `high` (its pane's status line), the seat
  `codex/gpt-6.2-sol:high` of `.lem/settings.toml`; one reviewer sat, with no stand-in. Another
  family than the defender's.
- the defender: Claude Code, Opus 5.5 at `high` (its pane's status line).

Six turns: the reviewer's list of 12 questions, the defender's 12 repairs, the reviewer's answers,
the defender's one more answer on each question that held, the reviewer's last answers, and the
close. No question was raised after the list, and no addition was refused.

The list, numbered as the reviewer gave it:

1. **A night task of 0.4.26 with no merge mark.** Repaired (61bee3d18): `lem land propose` writes
   the owner's merge mark for every task that runs without him, in place of the open with the key
   (Task 2, decision "`lem land propose` writes the owner's merge mark"). It held: a night task of
   0.4.26 already proposed at the update, whose criteria the owner approves by his own word, goes to
   the merge agent's merge with no new proposal (`model/landing/phases.py:opened`). The defender's
   refutation (no night task record on this Mac, this repository's night opens no task, the path is
   0.4.26's own) held too: criterion 4 reaches another installation. **A design choice**: the mark
   at the proposal, as repaired, against a merge rule that reads the autonomous fact itself
   (`model/landing/merge.py:authority`). Decision 20, the gate (checkable, by the ruling "A task he
   sent alone is never merged by an agent" and criterion 4): both, the mark at the proposal and
   `merge.authority` reading `autonomous(task)` itself; Task 2 and the decision say so.
2. **The approval of a task the key opened.** Repaired (9601b6c36): a night keeps `by_night`; a task
   the key opened, and one of 0.4.26 that went alone by his word, take `alone_approval.py` without
   `criteria_his` (the personas' read on either track, `--small` refused, `unread`). Settled, at the
   cause (`model/criteria/alone_approval.py:in_his_name,unread`), settled by the two, not checked by
   the review.
3. **The order of an ask in a task that runs without him.** Repaired (0381f8607): more than one
   fitting task queues it after each; none fitting takes no order, logged. It held: an order whose
   name fits no task stays unresolved, and ruling "A task order in his words stays" (rulings line
   94) keeps it; the defender's refutation (criterion 2 is newer and lets an autonomous task wait
   only for a safety check or a machine fault) held too. **A design choice**: no order with the log,
   as repaired, against a hold for him (`owner: order`) on a name that fits no task. Decision 24,
   unsettled: the gate held it; the personas split (C, a question at the open, 3; D, the line near
   the top of the pull request, 1); the dialectic confirmed two breaks of C; the experts split
   (Fable E, Astra none); the kept decision stands, and the pull request is not green for it.
4. **Which fact says that a task ran without him from its start.** Repaired (dfd406191): the new
   key `Task.autonomous`, written at the open; `autonomous(task)` and `from_start(task)` in
   `model/owner/alone.py`. It held: a part made after the update from a feature of 0.4.26 that went
   alone copies `autonomous` false; the defender's refutation (the check is `autonomous or mode ==
   "alone"`, with no release field, since nothing else writes that mode) closed that part, and the
   reviewer held on the line: such a part gets the old line "It ran without the owner from ..." with
   its feature's moment, which comes before the part opened (`part_record.py:part_task` copies
   `mode_since`; `went_alone.py:moments`). **A design choice**: the old line with the feature's
   moment, as repaired, against a `from_start` true or a moment no earlier than the part's open
   for such a part. Decision 23, the gate (cheap: one sentence of the pull request's head, which
   no task record of this repository reaches today): the kept old line.
5. **A removed field drops a value 0.4.26 wrote.** Repaired (cab5c1837): every field 0.4.26 reads
   stays and is written back with its value; the test writes an old record through the new code and
   finds each old key with its value. Settled, at the cause (`AGENTS.md`, the two-release rule;
   `records/asks.py:Question`, `model/asks/page_cause.py:cause_of`), settled by the two, not checked
   by the review.
6. **His note on the criteria in a task of 0.4.26 that went alone.** Repaired (9601b6c36):
   `approve_alone.py` and `criteria_asks.approved_alone` stay, and the interview's "Without him",
   step 1, stays for such a task. It held: Task 4 deletes `app/asks/inbox_words.py`, whose
   `threads_of` `app/asks/inbox_thread.py:read` (line 94) calls for every `lem ask took --inbox`;
   the defender had no refutation. **A design choice**: Task 4 as written against Task 4 keeping
   the task's thread finder (`inbox_words.ids_of`, `threads_of`) for the kept reply path. Decision
   19, the gate (checkable, `app/asks/inbox_thread.py:94`): Task 4 keeps the thread finder.
7. **An adopted pull request without the label.** Repaired (69fd1fdd4): the pull request carries its
   labels (`FIELDS`, `Pull`, `PullSeen`), and `propose_push.pulled` edits one without the label.
   Settled, a layer over Task 2's label requirement, which criterion 3 holds
   (`app/landing/propose_push.py:pulled`, `app/landing/pull_identity.py:seen`), settled by the two,
   not checked by the review.
8. **How the label is made.** Repaired (c9112e3d5): `gh label create autonomous --force` before each
   create or edit that gives it, with no list read. It held: `--force` resets the color and
   description of a label `autonomous` the owner made himself, and no ruling lets Lem do that; the
   defender had no refutation. **A design choice**: `--force`, as repaired, against a read of that
   one label by name before its create. Decision 21, the gate (cheap: one `gh` call and its test,
   and this repository has no such label): the kept `--force`.
9. **An old "busy" reply in the reply search.** Repaired (78506ce66): the reply search skips a reply
   whose id is in `Task.heard`. It held for the wake path (`woken.fresh`, `old_listed.replies_to`);
   the defender's refutation closed it: `replies.owners_after` filters through the same
   `inbox_heard.answering` (`app/asks/replies.py:105`). Settled, a layer over Task 4's rule that the
   five words are replies like any other, which criterion 5 holds, settled by the two, not checked
   by the review.
10. **`--auto` with `--plan-only`.** Repaired (8e80db2c4): the open refuses the two together.
    Settled, at the cause (criterion 2; `model/task/plan_read.py:waiting`), settled by the two, not
    checked by the review.
11. **A literal mention of the key.** Repaired (0d028fc46): the key counts only as the bare last
    word of his line, outside backticks and quotes. Settled (criterion 1; `stages/new.md`, "Open the
    task"), settled by the two, not checked by the review.
12. **A retry with another way.** Repaired (939f3fc11): the way is read from the record; a retry of
    `lem task open` whose `--auto` differs from the record's `autonomous` is refused, and the first
    lines come from the record. It held: a night's retry passes `--night` and no `--auto`, against a
    record with `autonomous` true; the defender's refutation (the call's way is `--auto` or
    `--night`, as `opening.py:fresh` makes it) held too, since Task 1 names the literal flag. **A
    design choice**: the compare of the flag `--auto`, as written, against the compare of the
    call's way (`--auto` or `--night`). Decision 22, the gate (checkable, `app/tasks/open_again.py`
   and `stages/night.md`, step 3): the call's way; Task 1 says so.

The mechanisms the repairs added:

- the merge mark written by the proposal (question 1), over the decision "`lem land propose`
  writes the owner's merge mark", which rests on criterion 4 and `merge_mark.marked`: a changed
  decision, open as a design choice;
- the key `Task.autonomous` (question 4), over the decision that names it, which rests on criteria
  3 and 6: a changed decision, open as a design choice;
- the labels of a pull request and the edit of an adopted one (question 7): a layer over Task 2's
  label requirement, which criterion 3 holds;
- the heard test in the reply search (question 9): a layer over Task 4's rule, which criterion 5
  holds;
- the refusal of a retry with another way (question 12): a layer over the decision that the way is
  chosen at the open, which criteria 1 and 5 hold, open as a design choice;
- the refusal of `--auto` with `--plan-only` (question 10): a changed decision, at the cause.

What changed in the plan, by task: the preamble of Tasks (question 5); Task 1 (questions 4, 10
and 12); Task 2 (questions 1, 4, 7 and 8); Task 4 (question 9); Task 5 (questions 2 and 6); Task 6
(questions 3, 11 and 12); the decisions of the plan (questions 1, 4, 8 and 10).

Agreement carries no authority: the review before the pull request reads each settled position as a
claim, not a fact.

## Decisions of the plan

- **The autonomous path is the new key `Task.autonomous`, written at the open, with `mode
  "alone"` beside it.** The key says that the task ran without him from its open, which `mode`
  cannot say: a task of 0.4.26 that went alone in its middle has `mode "alone"` too, and a part or
  a breaker's successor carries a `mode_since` from the task before it (question 4 of the plan
  talk). `mode "alone"` stays beside the key, so that 0.4.26 reads a task the key opened as one
  that went alone by his word, and a record of 0.4.26 with `mode "alone"` still runs without him
  here. Rests on criteria 3 and 6, `model/owner/way.py`, `app/tasks/opening.py:fresh`,
  `model/task/part_record.py:part_task` and `model/task/resumes.py:breaker_task`.
- **The pull request's line says "the owner", not "you".** `AGENTS.md`: every string the app writes
  for a person says "the owner". The approved plan's line, "Autonomous: it ran without you from its
  start; the merge is yours", keeps its meaning.
- **A night's pull request gets the label and the line too.** His words "for night task we expect
  user to do a PR review manually. We can mark those PR somehow" asked the mark for the night first.
- **Lem makes the label `autonomous` on the repository with `gh label create autonomous --force`
  before each create or edit that gives it**, in the step `lem land propose`, which his approval
  of the settings covers (`SKILL.md`, "The pull request is no step to ask about"); `gh pr create
  --label` fails on a label the repository does not have. `--force` updates a label that is there
  in place of a failure (`gh label create --help`, read 2026-12-07), so no read of `gh label
  list`, whose default limit is 30 labels, decides whether it is missing, and two tasks that
  propose at once both pass (question 8 of the plan talk; the two at once are not run). It sets the
  label's color and description again each time, so a color the owner chose for it goes back to
  Lem's.
- **`lem land propose` writes the owner's merge mark for every task that runs without him**, so
  that the merge agent's merge refuses it by the rule that refuses one he said he reviews
  (`model/landing/merge.py:99`), and `merge.authority` also refuses it by
  `autonomous(task)` itself, mark or not (decision 20). The open does not write it: a night's open of
  0.4.26 wrote none, and when the owner later approves such a task's criteria, the reason
  "approved alone" goes and nothing else keeps the merge his (question 1 of the plan talk). The
  proposal is the one write that comes before every merge, and `marked` writes nothing over a
  mark that is there. Rests on criterion 4 and `model/task/merge_mark.py:marked`.
- **An old word gets no text and no code.** Ruling "No word of a Lem before is kept" (lines 51-53):
  the session reads "go alone" as words of the talk, and `SKILL.md` says that a task is autonomous
  only from its open, which is what the session answers him (criterion 5).
- **The autonomous line comes above green or not green.** He approved Part 1 with "the first line
  of its body" on 2026-12-07, after the ruling "the pull request says green or not green first"
  (2026-11-16, rulings lines 117-118); task 6 changes that bullet's words by his newer word.
- **The label keeps the name `autonomous` while the key is `--auto`.** His word "too much typing"
  was about the key he types; the label is what a reader of the pull request sees.
- **`/api/busy` goes with no stand-in**: a 0.4.26 board reads a 404 as no word
  (`addons/peers/busy_word.py`).
- **`--plan-only` is refused on an autonomous open**, by `lem task open` with `--auto` or
  `--night`. A stop for his read of the plan is a wait for him, and criterion 2 lets an
  autonomous task wait for him only for a safety check or a fault of the machine (question 10 of
  the plan talk). A task of 0.4.26 that went alone with "go alone, plan only" keeps its stop at the
  plan: criterion 6 lets it go on as it began.

## What this plan does not verify

- A label made on a real GitHub repository by `gh label create`: the tests run against the forge
  fake and a fake `gh`; the first autonomous task's pull request is its first real run.
- A session's answer to "go alone" typed from habit (criterion 5, step 3): a session's words are a
  model's, and no test holds them; the text of `SKILL.md` is what the review reads.
