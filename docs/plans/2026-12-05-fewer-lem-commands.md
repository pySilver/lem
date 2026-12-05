# Fewer commands for the owner: plain words in place of six rows

careful: yes, because it replaces rulings of the owner's (`/lem read KEY` shows a ticket, `/lem build` takes a plan file) and adds his ruling of 2026-12-05, which the topic "A change bends a ruling of the owner" reaches.

## Acceptance criteria

Size: full, because it changes the skill's table, its stage and tracker texts, four pages of the docs and the rulings.

1. The owner's table of `/lem` commands has no row for `plan`, `build`, `read`, `set global`,
   `set local`, `serve peers` or `serve stop`: a developer who reads the "Subcommands" table of
   the skill finds `new`, `land` and `status`, and none of those seven words as a row of its own.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_owner_commands.py` in `tests/unit/guides/test_owner_commands.py`
2. A request that asks for its plan only stops after the plan: "/lem the export keeps the notes in
   their order, plan only" opens a task on the standard track whose lead commits its plan and waits
   for the owner's read.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_texts.py` in `tests/unit/task/test_texts.py`
3. In the session of a task whose plan he read, his "build it" starts the build, with no task
   named.
   1. Task export-notes-in-order waits at its plan for his read.
   2. In its session he types "yes, build it".
   3. The task moves to building, and its lead starts the first builder.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_plans.py` in `tests/unit/task/test_plans.py`
   - no test: the session's reading of "build it" is a rule of the skill's text, which no test runs; a real task shows it
4. His plain words reach what the four other rows did, and the app keeps its commands: "show me
   MBZ-12" shows that ticket and opens no task; "use codex/gpt-6.2-sol:high as the reviewer here"
   writes that seat for this repository on this machine and says the seat and its file; "which
   computers are joined" lists them and whether each answers; "stop the board's server" stops it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_texts.py` in `tests/unit/owner/test_texts.py`
   - no test: the seat, the joined computers and the stop from his words are rules of the skill's text, which no test runs; a real task shows them
5. Words that fit a command and name no task, or fit two rows, get one question in one line, with
   Lem's guess first: outside a task's session, "/lem stop" gets "Stop the board's server? (y/n)",
   and nothing runs before his answer.
   - no test: the one question is a rule of the skill's text, which no test runs; a real task shows it
6. Inside a task's session, an order of his that names no task means that task, with no question:
   in the session of gift-note-in-export, "drop it" drops gift-note-in-export.
   - no test: the task implied is a rule of the skill's text, which no test runs; a real task shows it
7. No page of the docs, no line of the landing page and no line of the README tells the owner to
   type one of the removed rows: the page on tickets says to ask Lem to show a ticket, and the
   table "What you type" has no `/lem plan` row.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_removed_rows.py` in `tests/unit/guides/test_removed_rows.py`

## Tasks

1. **The skill text.** Criteria 1 to 6. `skills/lem/SKILL.md`: the frontmatter's list of
   subcommands loses `plan`, `build` and `set`; the table loses the rows `plan`, `build`, `serve
   peers` (the row keeps `serve join` and `serve leave`), `serve stop`, `read` and `set`; one short
   part after the table says what his plain words reach in place of each (a plan only, his "build",
   a ticket's read, a seat, the joined computers, the server's stop), with the seat's details the
   `set` row held (the seat's names and form, `--local` for this repository on this machine and
   `--home` for every repository on it, what `default` and `false` do); the paragraph of the
   helpers becomes the one rule of criteria 5 and 6, and the sentence before the table that lists
   the commands with no task named becomes "every order with no task named". The rule takes his
   words in this order, in any session: (a) words that name their target (a task by its name, the
   board's server, a ticket, a seat, the joined computers) settle which thing they act on, with no
   question about it, so "stop the board's server" in a task's session stops the server; (b) in a
   task's session, words that fit one row of a task's own (build, drop, park, be-careful,
   standard-track, i-review, land, status) or one of his words on a task ("go alone", "go alone,
   plan only", "with me", `stages/correct.md`) and name no task mean that session's task, with no
   question; (c) words whose action fits two rows get the one question in one line, guess first,
   also when they name their target ("stop gift-note-in-export" fits `drop` and `park`), and so
   does every other fit to a command that names no target; nothing runs before his answer (the
   gate's pick on question 1, by criteria 5 and 6). Outside a task's session, "build it" with one plan that waits gets "Build
   export-notes-in-order? (y/n)": `stages/start.md`'s "One such task needs no question" becomes
   that question, and two or more plans stay its fixed choice. `stages/new.md`: the
   open takes `--plan-only` when his words ask for the plan only, and "The request" step 1 and
   step 6 say "a plan only" in place of `/lem plan`. "Open the task" step 1 reads a ticket also
   when his words are one ticket's id or URL and words that ask for its plan only ("MBZ-12, plan
   only"): the ask is the ticket's text as step 1 gives it, with `--ticket` and `--plan-only`, and
   step 3's whole line as he typed it holds only for an ask that is no ticket (question 4 of the
   talk). "The request" step 1 reads `plan_only` in `lem task show SLUG` beside the ask's words:
   when it is true, the task takes the standard track and its lead stops after the plan by that
   record, whatever the ask's text says (the gate's pick on question 4, by criterion 2). Words that ask to see a ticket ("show me MBZ-12") never reach "Open the task": the part
   after the table in `SKILL.md` sends them to the tracker's "read", which opens no task.
   `stages/investigate.md`, step 4, *small*: a
   task whose record says `plan_only` takes `full` in place of a `small` call, logged and said in
   one line as the step already says for a call other than the report's, since he asked for a plan
   to read (question 2 of the talk). `stages/start.md`: the part "`/lem build`"
   becomes "His word to build", with its rules kept; each reference to it in `stages/plan.md`,
   `stages/feature.md`, `stages/new.md` and `prompts/session.md` follows. `stages/status.md`, "The
   board's server": the joined computers and the stop from his words, each with what to say from
   its JSON: for `lem serve peers`, each computer by its `name` with whether it answers
   (`reachable`) and its `said` when it does not; for `lem serve stop`, whether it stopped
   (`stopped`), and its `said` when it did not (no server, or another install's on the port)
   (question 5 of the talk). `harness/claude-code/
   second-opinion.md`: the owner sets the seat in his words. `skills/lem-linear/SKILL.md` and
   `skills/lem-github/SKILL.md`: the description and the read part say "when the owner asks to see
   one ticket". `src/lem/app/tasks/building.py`, `started`: his build sets `plan_only` to false
   in the same write that moves the task to `building`, so that a lead which takes
   `stages/plan.md` step 3 again after a new session does not stop at the plan a second time; the
   journal keeps his wish and his build ("the owner's build of the plan"), and the record's form
   does not change. A case in `tests/unit/task/test_plans.py` holds it, from a planned task opened
   with `plan_only` (question 3 of the talk). The stop after the plan lives in that one place
   (the gate's pick on question 3, by the rule "Correct by construction where possible"): the
   lead's brief has no `stop after the plan` line any more (`stages/new.md` step 6 and its
   template, `prompts/lead.md`'s "whether you stop after the plan"), `stages/plan.md` step 3 reads
   `plan_only` alone, and "His word to build" in `stages/start.md` changes no brief. A brief of an
   older open that still says `yes` stops nothing: that open also wrote `plan_only`. `tests/unit/task/test_texts.py` holds the new form of the open; a new
   `tests/unit/guides/test_owner_commands.py` holds criterion 1 against the table.
2. **The docs and the rulings** (the documentation task). Criterion 7. `docs/index.md` ("What you
   type": the `/lem plan` row becomes `` `/lem <request>, plan only` `` with "a standard-track task
   that stops after its plan. "build it" in its session builds it", so that the row still starts
   with `` `/lem `` as `test_the_readme_tells_the_commands_he_types_and_no_job_that_runs_by_itself`
   in `tests/unit/guides/test_rulings_held.py` requires (question 7 of the talk)), `docs/board.md` (the server's stop), `docs/tickets.md` (two lines of `/lem read`),
   `docs/when-lem-needs-you.md` (the plan of `/lem plan`); `landing/` and `README.md` are checked,
   and changed only where one names a removed row. `docs/rulings/rulings.md`: his ruling of
   2026-12-05 as one bullet under "A request: its type, its track and its commands".
   `docs/rulings/history.md`: the line "`/lem read KEY` shows a ticket" leaves, since his new
   bullet replaces it; the line "`/lem build` takes a plan file too" says his word "build" in
   place of the command. The docstrings of `src/lem/app/tasks/building.py` and
   `src/lem/cli/task/build.py` quote that line, and follow it. A guides test holds criterion 7: no
   page of `docs/` (but `docs/plans/` and `docs/rulings/`), no file of `landing/` and no line of
   `README.md` names `/lem plan`, `/lem build`, `/lem read`, `/lem set`, `/lem serve peers` or
   `/lem serve stop`.

## Plan talk

Who argued the plan: the reviewer, Codex, GPT 6.2 Sol at high (its pane's status line; the seat
`codex/gpt-6.2-sol:high` from `.lem/settings.toml`), the one reviewer that sat; the defender,
Claude Code, Opus 5.5 at high (its pane's status line). Seven turns, within the bound of 30.

The reviewer's list, numbered as it came, and how each ended:

1. **Which rule wins: a named target, the task implied, or the one question?** Repaired in
   30a8bece1 (the rule takes his words in the order (a) a named target, (b) a task's own row in its
   session, (c) the one question). Held twice: rule (a) says "with no question", so "stop
   gift-note-in-export" skips the question that "stop" (it fits `drop` and `park`) gets under (c),
   and (b)'s list leaves out "go alone" and "with me", which `stages/correct.md` ("Which task",
   "go-alone, with-me") already gives the session's task. A design choice: the repaired order
   against the order with (c)'s two-row question before (a)'s "no question" and with (b) naming
   "go alone" and "with me". `stages/plan.md`, step 5: the gate settled it as checkable by
   criteria 5 ("or fit two rows") and 6, and Task 1 takes the reviewer's order.
2. **A plan-only bug whose investigation finds a one-rule fix takes the fast track.** Repaired in
   54ea0e947: `stages/investigate.md`, step 4, *small*, takes `full` for a task whose record says
   `plan_only`, through the step's own sentence for a call other than the report's. Closed, at the
   cause. Settled by the two, not checked by the review.
3. **A lead that restarts after his "build it" stops at the plan again.** Repaired in a873cd6ef:
   `lem task build` (`src/lem/app/tasks/building.py`, `started`) sets `plan_only` to false, with a
   unit case. Held, at the cause: a stop after `lem task build` and before the brief's edit
   (`stages/start.md`, "`/lem build`": the move first, then `stop after the plan: no`) leaves the
   brief's "yes", and the board's "Open the session" (`src/lem/board/acts/going.py`, `fresh`) opens
   a fresh session that reads it and stops at `planned` again. The defender refuted the input as
   two adjacent acts of one turn, with one more word of his as the cost; the reviewer held a second
   time, since the owner may have left after his first yes. A design choice: the repair as it
   stands against a build that leaves no stop behind in either place. `stages/plan.md`, step 5:
   the gate settled it as checkable by the rule "Correct by construction where possible", and
   Task 1 keeps the stop in the record's `plan_only` alone.
4. **A plan-only ticket loses its ticket, or its wish.** Repaired in f18cfdcf3: "Open the task"
   step 1 reads a ticket with "plan only" beside it, its text as the ask, with `--ticket` and
   `--plan-only`; "show me MBZ-12" goes to the tracker's "read". Held twice: "The request" step 1
   reads the track "from the ask's words alone" (`stages/new.md`, "The request", step 1) and never
   the record's `plan_only`, so a plain ticket's text can take the fast track though he asked for
   its plan. A design choice: the repair as it stands against "The request" reading the wish from
   the record. `stages/plan.md`, step 5: the gate settled it as checkable by criterion 2, and
   Task 1 has "The request" read `plan_only`.
5. **The server's stage says no result of peers or of the stop.** Repaired in e24a7561e: what to
   say from `reachable`, `stopped` and `said`. Closed. Settled by the two, not checked by the review.
6. **A seat with no place goes to `--local` with no question.** Repaired in e0615841f, the first
   decision changed: a place his words name is written; no place gets criterion 5's question with
   this repository on this machine as the guess. Closed. Settled by the two, not checked by the
   review.
7. **The new row of "What you type" fails the guide test.** Repaired in 83153a69c: the row is
   `` `/lem <request>, plan only` ``. Closed. Settled by the two, not checked by the review.

Mechanisms the repairs added: question 2's rule sits on the open's `--plan-only` (existing code,
`Task.plan_only`, and criterion 2), at the cause; question 3's clear of `plan_only` sits on the
flag's life on the record (existing code, `holds.moved`), at the cause, and held. No layer stayed.
No question was raised after the first turn, and no addition was refused as unpriced.

What changed in the plan, by question and by task: Task 1 took questions 1 to 6 (the rule's order,
`stages/investigate.md`, `building.py` with its unit case, the ticket in "Open the task", the
server's results, the seat's question); Task 2 took question 7 (the row of "What you type"); the
decisions took questions 4 (the ask of a ticket) and 6 (the seat).

## Decisions

- **A seat whose place his words name is written there with no question; words with no place get
  criterion 5's one question, with this repository on this machine as the guess.** "here" or
  "this repository" is `--local`, "every repository" or "this machine" is `--home`; "use
  codex/gpt-6.2-sol:high as the reviewer" fits both of the old rows, so it gets "Set the reviewer
  to codex/gpt-6.2-sol:high for this repository on this machine? (y/n)", since the two places act
  differently when the repository's own file names a reviewer (`docs/settings.md`, "Which file
  wins"). Lem says the seat and the file it wrote. It rests on criterion 5 and on the `set` row's
  two places (question 6 of the talk).
- **`/lem plan WORDS` typed from habit reads as plain words that ask for a plan only**, so it still
  stops after the plan; the ask keeps his words as he typed them, but for a ticket, whose ask is
  its text (`stages/new.md`, "Open the task" step 1). It rests on his rule that each
  removed row still works from his words.
- **A ticket's id alone (`/lem MBZ-12`) stays a new task from that ticket**, as the `new` row says;
  words that ask to see it ("show me MBZ-12", "read MBZ-12") read it and open no task.
- **`serve join` and `serve leave` stay rows**: his page picked `serve peers` and `serve stop`, and
  his ruling of 2026-12-05 keeps joined machines (decision 1 of the task's log).
- **The app's commands do not change**: `lem task open --plan-only`, `lem task build`, `lem settings
  set`, `lem serve peers` and `lem serve stop` keep their names and their `--help`.

## What it will not verify

Criteria 2 to 6 are rules a session follows from the skill's text: no test runs a session, so a
real task shows them (the project's rule for a stage file). The tests hold the table (criterion 1),
the open's form (criterion 2, by its text) and the docs (criterion 7).
