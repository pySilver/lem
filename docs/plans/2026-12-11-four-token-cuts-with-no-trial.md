# Four token cuts with no trial

careful: no, because no task changes what makes a pull request green, what a review calls a must-fix, what merges or what Lem writes: the session check prints less of the same list, two skill texts move into files of their own word for word, and the review's backlog lists move to a file beside its brief that the reviewer reads for each defect outside the change (`prompts/review.md` uses them only for the `open` of a should or of such a defect, never for a must-fix).

## Acceptance criteria

Size: full, because four changes touch a command of the app, three skill texts, the review's brief and the guard tests that read those texts.

1. `lem session list TASK-NAME` shows only the newest session of that task, with its session id and its name, and `lem session list` with no name still shows one row for each task.
   - no test: the command prints less of the same record and writes nothing; it reaches no topic and no record that an older release reads (AGENTS.md, "Checks")
2. When no session exists for the task name I give, `lem session list` stops with exit 1, names that task in its reason, and tells me the command that opens the task's session.
   - no test: a refusal of a read-only command; it reaches no topic (AGENTS.md, "Checks")
3. A task's session uses the short call to find its own newest session, at its start and after each wake-up, and it finds the same session as before.
   - no test: a change to a stage file (`prompts/session.md`) has no test; its test is a real task, the next task's first minute (AGENTS.md, "Checks")
4. The list of `/lem` commands and the rules for the owner's words move unchanged from `SKILL.md` to one new file, which a session reads only when the owner types a command or asks for a task, and every link to them points to the new file.
   - no test: a text moved word for word; the guard tests that read the table (`tests/unit/owner/test_texts.py`, `tests/unit/owner/test_fewer_commands_texts.py`) and the places of `docs/rulings/history.md` follow it to its new file and still pass
5. Each landing job gets every rule it gets today, the common rules and its own, and no rule of the other jobs.
   - no test: a text moved word for word; a change to a stage file has no test, its test is a real task, the next landing with a builder (AGENTS.md, "Checks")
6. The review's brief no longer holds the backlog lists, and a reviewer reads them from a separate, untracked file before it reports a defect outside the change or a "should", so that it files no second item for a defect that is already filed.
   - no test: the brief is the output of one command that the reviewer of the same release reads, and no record keeps it (`src/lem/app/landing/review_brief.py`, docstring); the review's record does not change, so it reaches neither a topic nor the two-release rule

## Tasks

1. **The session check prints one row** (criteria 1, 2, 3). `lem session list [SLUG]`: with a slug, one task's newest session, as the same row the whole list gives today, computed for that task alone; a refusal for a slug with no session. `prompts/session.md` (the start's check and the wake-up's check) and the place in `skills/lem/harness/claude-code/task-session.md` that describes the command name the call with the slug. Files: `src/lem/cli/session/list.py`, `src/lem/app/sessions/listing.py`, `skills/lem/prompts/session.md`, `skills/lem/harness/claude-code/task-session.md`. Tests after: no criterion takes a test, and the builder runs the tests of the files it changes and their callers.
2. **Two skill texts read only the part a job needs** (criteria 4, 5). Move "Subcommands", "What his plain words reach" and "When his words could mean two things" of `skills/lem/SKILL.md` into a file of their own in `skills/lem/` (the builder names it), with one line left in `SKILL.md`; point `stages/correct.md`, `stages/park.md`, the table row "anything else" and the places of `docs/rulings/history.md` to it; update the guard tests that read those rows (`tests/unit/owner/test_texts.py`, `tests/unit/owner/test_fewer_commands_texts.py`, `tests/unit/texts/test_scan_texts.py`, whose part ends at "## Subcommands") and add the new file to `tests/unit/texts/word_limits.toml` with its words taken from `SKILL.md`'s line. Split `skills/lem/prompts/landing.md` into its common part and one file for each of its seven jobs; the brief of `stages/land.md` names the job's file; the `JOB` texts of `src/lem/app/landing/gap.py` and `explainer_said.py`, `agents/lem-builder.md` (the landing's job) and `stages/polish.md` follow. Tests after: no criterion takes a test; the guard tests follow the moved text.
3. **The review's backlog lists move beside its brief** (criterion 6). `src/lem/app/landing/review_brief.py` publishes `backlog` and `elsewhere` in a file of their own beside `reviews/read-N-DIGEST.json` and names its path in the brief's `inputs`; `skills/lem/prompts/review.md` (its opening list of inputs and step 6, the defects outside the change and the shoulds) says when to read it. Files: `src/lem/app/landing/review_brief.py`, `skills/lem/prompts/review.md`, and whatever reads `Inputs.backlog` or `Inputs.elsewhere` (the builder checks with a search). Tests after: no criterion takes a test.

4. **The places of the rulings' history follow the moved table** (the documentation task, the writer's). `docs/rulings/history.md`: the line "`/lem drop [task]` stays a command of a task." (about line 117) and the line "What waits for the owner is one list, with a decision for each item." (about lines 164-165) name `skills/lem/SKILL.md` ("Subcommands", ...); the rows are in `skills/lem/commands.md` now (task 2's report). No page of `docs/`, `README.md` or `landing/` names the moved parts (task 2's search).

## Decisions of the plan

- **The review's lists go into a file beside the brief, not into the same JSON.** The ask says the reviewer reads them "from the same brief"; a JSON file is read whole by the reviewer's tools, so the only way to leave them out of the first read is a file of their own that the brief names. The information is the same and the reviewer reads it at the step that needs it. It rests on `prompts/review.md` steps 6 to 8, which use `backlog` and `elsewhere` only for an `open`.
- **`lem session list SLUG` prints the same row as the whole list, not a smaller object.** The `name` and the `session` are what the check needs, and one form for both calls keeps one reader for both (Astra's condition in `token-report/astra-review.md`: "the row with identity and name").
- **A slug with no session is a refusal** (criterion 2): a quiet empty answer would let a session take itself for the newest one.
- **Tasks 5 and 6 of the ask are one plan task**, since both are skill texts that move word for word and their guard tests are read the same way; three tasks keep the plan under the size that needs a plan talk, which would cost more tokens than this task saves (`token-report/report.md`, "One talk is 0.26M LU").

## What this plan does not verify

- The savings: each share in `token-report/report.md` is an estimate on third-party weights; this task measures no token.
- That an agent reads the new files at the right moment: the next real tasks show it, as AGENTS.md says for a stage file.
