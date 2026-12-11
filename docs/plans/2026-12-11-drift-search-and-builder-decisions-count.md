# The drift search of the free hour, and the retro's count of builder decisions

careful: no, because the drift search stays inside the rulings of the free hour (it searches and proposes, and makes no branch: `docs/rulings/rulings.md`, "The free hour searches and proposes, and makes no branch"), and the count adds no key to a record (the retro record's `read` and a told file's text carry it), so no topic of `flow.topics` is in reach; the told file of a retro with no proposal reaches the two-release rule, which criterion 4's test holds.

## Acceptance criteria

Size: full, because two texts of Lem change (the free hour and the retro) and the retro's message to the owner gets a line.

1. A free hour of Lem's own repository compares the reader docs (the `docs/` pages the site builds, `README.md`, `landing/`) and the skill texts (`skills/`, `agents/`) with the code, and writes each difference it finds as one proposal in the night's file of the day, with two cites and one class.
   1. Line 41 of `docs/install.md` says that `lem serve` takes the key `--port` (an example, not a fact of today).
   2. The app has no such key: a search of `src/lem/cli/` for `--port` finds nothing.
   3. The proposal cites `docs/install.md:41` and "searched `src/lem/cli/` for `--port`: no match".
   4. Its class is one of three: "not built", "changed on purpose" with its record (a commit, a ruling or a plan), or "changed with no record". Here it is "changed with no record".
   - no test: a text for agents (`docs/free-hour.md`, which the maintaining session reads at the start of a free hour); it reaches the topic "A change bends a ruling of the owner" only through the free hour's rules, whose cited words `tests/unit/guides/test_rulings.py` holds already, and its test is a real free hour, as AGENTS.md, "Checks", says
2. A drift proposal goes the way of every other proposal of the night: the reviewer of the proposals reads it, and the free hour changes no tracked file, makes no branch and proposes no change to a choice of the maintaining session, a model of an agent or a template default. In the example of criterion 1, the free hour leaves `docs/install.md` as it is, and the proposal is the only trace.
   - no test: a text for agents (`docs/free-hour.md`); it reaches "A change bends a ruling of the owner", whose words on the page ("make no branch and no worktree" and the cites of the rulings) `tests/unit/guides/test_rulings.py` holds already, and its test is a real free hour, as AGENTS.md, "Checks", says
3. The retro counts, for each task of the standard track it reads, the decisions that the agents of the build took and the plan did not, from their reports, whatever heading a report puts them under.
   1. Task `gift-note-in-export` has the reports `reports/01-export.md` with 2 decisions, `reports/02-docs.md` (the writer's) with 0, and `reports/tests-after.md` (the tester's) with 1.
   2. The retro counts 3 for `gift-note-in-export`.
   3. A task whose reports are gone (pruned after `state.keep_days`) shows "reports gone", never 0.
   - no test: a text for agents (step 2 and step 4 of the retro in `skills/lem/stages/learn.md`); the count reads reports and writes text, so it reaches no topic and no compatibility rule, and its test is a real retro, as AGENTS.md, "Checks", says
4. The retro writes the numbers into its read beside its other counts, and one line of them reaches the owner in the retro's Inbox message, also from a retro that holds no proposal: "builder decisions the plan did not take: 23 in 9 tasks (gift-note-in-export 3, ...)".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/flow/test_told_line.py` in `tests/unit/addons/flow/test_told_line.py`
5. Neither part adds a key to a record, a command, a skill, a step of a task or a touch of the owner's: the class and the two cites stand in the proposal's text, and the numbers in the read's text and the message. A retro record written after this change reads in the release before it.
   - no test: the form of the retro record (`DayRecord` and `Run` of `src/lem/addons/proposals/record.py`) does not change, and the numbers stand in the free text of `read`, so a test of it could not fail on the base (rule 5 of "The rules of a test"); the one new file the change writes, a told file of a retro with no proposal, is read by the readers of the release before in criterion 4's test

## How it works

The retro's line goes to the owner by the told files of `lem proposals tell`, which today send nothing for a retro with no proposal.

```mermaid
flowchart TD
  A["The retro adds its run, its read ending with the line of builder decisions"] --> B["The reviewer gives each proposal its verdict"]
  B --> C{"Does the newest retro of the day hold a proposal not told yet?"}
  C -->|"yes"| D["One told file with those proposals, the line at its head"]
  C -->|"no"| E{"Is the line of its newest run told yet?"}
  E -->|"no"| F["One told file with the line only"]
  E -->|"yes"| G["Nothing goes"]
  D --> H["One message in the owner's Inbox, the line in its text"]
  F --> H
```

## How it holds the load

The drift search reads one part of the documents in each free hour, chosen by the night's date, so no record keeps a turn and no hour reads all of them: the five parts are about 28,000 words (the `docs/` pages, `README.md` and `landing/`), 78,000 (`skills/lem/SKILL.md` and the stage files, which the free hour reads in two halves by file name), 50,000 (the prompts, the harness files and the templates) and 25,000 (the other skills and `agents/`) (`wc -w` in this worktree, 2026-12-11). In a skill text it checks only a sentence that names a command, a key, a file or a setting, by a search for that name, so it greps more than it reads. It does not wait for the free hour's full run of the checks. The retro reads the `reports/` folder of each task it already reads, one to about ten files each (477 numbered reports on record, the scout's count of 2026-12-11); it counts list items under a heading, which a read of the heading lines and their lists gives.

## Tasks

1. **The drift search in the free hour's rules** (criteria 1, 2). One bullet of "The rules of the hour" in `docs/free-hour.md`, and the line of "What waits" if the drift proposal needs one, with: the documents and the five parts by the night's date (day of the month modulo 5, the plan's guess); what a difference is (a sentence that names a command, a key, a file, a setting or a behavior of the app, against the code; a stage text is where an agent's rule is built, so a rule with no code is no "not built"); the two cites (the document's `PATH:LINE`, and the code's `PATH:LINE` or each search that found nothing, with its folder and its words) in the proposal's `source`; the class in its `body`, one of "not built", "changed on purpose" with its record or "changed with no record"; before "changed with no record", a search for a record in `docs/plans/`, `docs/rulings/` and `git log -S`; a finished plan of `docs/plans/` is history and no document to compare; it does not wait for the full run. Keep the words that `tests/unit/guides/test_rulings.py` reads on the page. `skills/lem/stages/night.md` needs no change: its "A night that proposes" does the search the project's `AGENTS.md` names, which sends the session to this page. Files: `docs/free-hour.md`. No test: a text for agents.
2. **The count, from the builders' reports to the owner's Inbox** (criteria 3, 4, 5). Tests first: criterion 4's test can be written before the code (`telling.told` of a retro with no proposal, and the one value its message must carry), and a red test tells the builder what to make.
   - The retro's text, `skills/lem/stages/learn.md`: step 2 reads each `reports/*.md` of each task of the standard track it reads (the builders', the writer's and the tester's) and counts the items under any heading that names decisions the plan or the brief did not take, a combined heading too; the count is the agents' own word and a floor, since a report written over loses its first items; a task whose journal holds lem prune's `summary` entry shows "reports gone", and a task with no `reports/` and no such entry shows "no build"; the fast track counts nothing. Step 4: the read ends with the line in its fixed form, `builder decisions the plan did not take: N in M tasks (SLUG N, ...)`. Step 7: a retro whose newest run carries the line sends it, also with no proposal. Cut as many words of `learn.md` as the change adds, so that it stays at 3425 words or under (`wc -w`; its line in `tests/unit/texts/word_limits.toml` is 3387 and does not go up).
   - The send, `src/lem/addons/proposals/told_plan.py`, `told_text.py` and `told_message.py`: the line is the text of the newest run's `read` from the fixed words `builder decisions the plan did not take:` to the end of its line, one constant in the code. A told file of a retro carries the line at its head with the time of its run, so a run's line is told once. When the newest retro record has no proposal left to tell and its newest run's line is not told yet, a told file with the line only goes, in place of the held "it holds no proposal"; a run with no such line (one written before this change) is held as today. The message's text carries the line, read from the told file alone, so a send again is the same message under the same key. A night's told file has no line. Check that the owner's notes on a told file with no proposal (`told_files.proposal_at`, the notes modules) give no proposal and refuse nothing, and that the board reads such a file. Files: `skills/lem/stages/learn.md`, `src/lem/addons/proposals/told_plan.py`, `told_text.py`, `told_message.py`, their docstrings.
   - The tests the tester writes: criterion 4, one unit case in `tests/unit/addons/flow/` (beside `told.py`), which tells a retro of a day with no proposal and a run whose read ends with the line, and checks that one message went with the line in its text, and that the told file it wrote gives no proposal to `told_files.numbers_in` and `told_sends.told_numbers`, the readers of the release before (unchanged since `v0.4.29`).
3. **The documents** (the writer). `docs/night.md`, "The retro": the retro counts the decisions that the agents of the build took and the plan did not, from their reports, and its message to the Inbox carries that line, also a retro with no proposal, and the paragraph "Then the retro sends one message ... whose proposals all have a verdict" says so. `docs/when-lem-needs-you.md`, the bullet "The proposals": the same. `docs/phone.md`, "Three messages ask you nothing": check that it stays true. ASD-STE100, and each changed page looked at on the built site at 375, 390 and 430 wide, a tablet's width and a desktop's. The drift search is Lem's own and no user's, so no page of the site names it.

## Decisions of the plan

- The drift proposal's class and two cites go in `body` and `source`, and the numbers in `read`: `Proposal` and `Run` refuse an unknown key (`forbid_unknown_fields`), and a new key would take two releases (criterion 5).
- The line reaches the Inbox by the send's own read of the newest retro run's `read` (Lem's read O4a, kept by the owner's Approve), not by the retro's session writing the message: one path for one message.
- Each retro sends its line, also with no proposal and as the second retro of a day (O1a, O3a): one more message for a retro that today sends none.
- The count is the reports' own word and a floor (O5a, O6a); "no build" and "reports gone" are two states (O7a).
- A record before "changed with no record" (O8a), and a skill text checked against the app only where it names a command, a key, a file or a setting (O9a).
- "The proposal is the only trace" of criterion 2 reads as "no tracked file changes: the proposal, and the night's report of it" (O10a): the night's own report also names each proposal (`skills/lem/stages/night.md`).
- The full run's lock wait of the free hour stays out of this task (O11a), in `outside.md`.
- The five parts by the day of the month modulo 5: a guess that keeps each hour under about 40,000 words read, with no record of a turn.
- Three tasks: the count's text and its send are one outcome (the retro counts, and the owner sees the line), so one builder makes both.

## What it will not verify

- That a real free hour finds a drift and that a real retro counts right: the texts are tested by real runs, as AGENTS.md, "Checks", says. The next scheduled night and retro after a release are that test.
- The Inbox's look of a message with no proposal: the test uses the fake Inbox of `tests/fakes/plannotator.py`.
