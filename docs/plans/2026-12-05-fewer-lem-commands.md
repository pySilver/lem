# Fewer commands for the owner: plain words in place of six rows

careful: yes, because it replaces rulings of the owner's (`/lem read KEY` shows a ticket, `/lem build` takes a plan file) and adds his ruling of 2026-12-05, which the topic "A change bends a ruling of the owner" reaches.

## Acceptance criteria

Size: full, because it changes the skill's table, its stage and tracker texts, four pages of the docs and the rulings.

1. The owner's table of `/lem` commands has no row for `plan`, `build`, `read`, `set global`,
   `set local`, `serve peers` or `serve stop`: a developer who reads the "Subcommands" table of
   the skill finds `new`, `land` and `status`, and none of those seven words as a row of its own.
2. A request that asks for its plan only stops after the plan: "/lem the export keeps the notes in
   their order, plan only" opens a task on the standard track whose lead commits its plan and waits
   for the owner's read.
3. In the session of a task whose plan he read, his "build it" starts the build, with no task
   named.
   1. Task export-notes-in-order waits at its plan for his read.
   2. In its session he types "yes, build it".
   3. The task moves to building, and its lead starts the first builder.
4. His plain words reach what the four other rows did, and the app keeps its commands: "show me
   MBZ-12" shows that ticket and opens no task; "use codex/gpt-6.2-sol:high as the reviewer here"
   writes that seat for this repository on this machine and says the seat and its file; "which
   computers are joined" lists them and whether each answers; "stop the board's server" stops it.
5. Words that fit a command and name no task, or fit two rows, get one question in one line, with
   Lem's guess first: outside a task's session, "/lem stop" gets "Stop the board's server? (y/n)",
   and nothing runs before his answer.
6. Inside a task's session, an order of his that names no task means that task, with no question:
   in the session of gift-note-in-export, "drop it" drops gift-note-in-export.
7. No page of the docs, no line of the landing page and no line of the README tells the owner to
   type one of the removed rows: the page on tickets says to ask Lem to show a ticket, and the
   table "What you type" has no `/lem plan` row.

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
   board's server, a ticket, a seat, the joined computers) go to it with no question, so "stop the
   board's server" in a task's session stops the server; (b) in a task's session, words that fit
   one row of a task's own (build, drop, park, be-careful, standard-track, i-review, land, status)
   and name no task mean that session's task, with no question; (c) every other fit to a command
   that names no target, and every fit to two rows (in a task's session too: "stop" fits `drop`
   and `park`), gets the one question in one line, guess first, and nothing runs before his
   answer. Outside a task's session, "build it" with one plan that waits gets "Build
   export-notes-in-order? (y/n)": `stages/start.md`'s "One such task needs no question" becomes
   that question, and two or more plans stay its fixed choice. `stages/new.md`: the
   open takes `--plan-only` when his words ask for the plan only, and "The request" step 1 and
   step 6 say "a plan only" in place of `/lem plan`. "Open the task" step 1 reads a ticket also
   when his words are one ticket's id or URL and words that ask for its plan only ("MBZ-12, plan
   only"): the ask is the ticket's text as step 1 gives it, with `--ticket` and `--plan-only`, and
   step 3's whole line as he typed it holds only for an ask that is no ticket (question 4 of the
   talk). Words that ask to see a ticket ("show me MBZ-12") never reach "Open the task": the part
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
   as it moves the task to `building`, so that a lead which takes `stages/plan.md` step 3 again
   after a new session does not stop at the plan a second time; the journal keeps his wish and
   his build ("the owner's build of the plan"), and the record's form does not change. A case in
   `tests/unit/task/test_plans.py` holds it, from a planned task opened with `plan_only`
   (question 3 of the talk). `tests/unit/task/test_texts.py` holds the new form of the open; a new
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
