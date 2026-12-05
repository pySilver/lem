# The instruction files get smaller

careful: yes, because the task moves four rulings to `docs/rulings/history.md` and rewrites three lines there that name a ruling's one place ("A change bends a ruling of the owner"), and it moves the text that every task's session and lead read to find a task's record and files ("A builder or a lead works outside its brief": a fact that leaves `SKILL.md` and lands nowhere a session reads is lost to every task).

Step 7 of `docs/plans/2026-12-03-lem-on-plannotator.md` (part 7, step 7, "Size"), the parts both
experts agreed on. The task's outcome, its Today and After, is in the task's `task.md`; the owner's
directions are in its `directions.md`; his answers of the interview are in its
`interview-notes.md`. This plan follows all three. No code of the app changes.

## Acceptance criteria

Size: full, because the text moves across `skills/lem/SKILL.md`, the stage files, `AGENTS.md` and both rulings files, and tests read that text.

1. Of "Where a task keeps its state", `skills/lem/SKILL.md` keeps only the status table, the hold table and the paragraph on how a session goes on after a compaction, and it has no part "The board": `grep -c '^## The board' skills/lem/SKILL.md` prints 0, and the row of the hold `blocked` is still in `SKILL.md`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/texts/test_the_shared_parts.py` in `tests/unit/texts/test_the_shared_parts.py`
2. Each other fact of the two parts is written once, in the stage, prompt or harness file that writes or reads it: the line on `scout.md` stands in `stages/interview.md`, and the board's four views (keys T, W, B and A) stand in `stages/status.md`. A fact that such a file already says is not written there again, and a fact that no file uses goes, named in the report with the code that holds it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/texts/test_the_shared_parts.py` in `tests/unit/texts/test_the_shared_parts.py`
3. Every place that pointed to a moved part names the file where the part is now, so no agent and no test looks for it in `SKILL.md`:
   1. `stages/status.md` says "Open the board first" and names the file that now holds the board.
   2. The test that reads `ticket.owed` and the test that reads the holds `owner` and `blocked` read the file where each one is now.
   3. Lines 133, 135 and 169 of `docs/rulings/history.md` name the file and the part where each rule is now, and line 133 names the hold `owner`, not the row `held` that is gone.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/texts/test_the_shared_parts.py` in `tests/unit/texts/test_the_shared_parts.py`
4. `AGENTS.md` loses each fact that the code, `ls`, a module's docstring, `tests/levels.py` or a comment of `.lem/settings.toml` already shows, and keeps each sentence that a test reads in `AGENTS.md`: a line of "Layout" that only repeats a module's docstring goes, and "`landing/`: the site's landing page, by hand" stays, because `test_agents_md_says_where_the_docs_live` reads it. The report lists each removed fact with what holds it.
   - no test: the change keeps behavior; the suite holds it (the cases that read `AGENTS.md` in `tests/unit/guides/`)
5. The four rulings he moved leave `docs/rulings/rulings.md` and become lines of `docs/rulings/history.md`, each with its days and its holder, and no other bullet changes:
   1. "The command keeps the name `lem`" names `tests/unit/sessions/test_hook_rules.py::test_another_lem_first_is_named_by_its_real_path`.
   2. "The landing page at `/` is a page of its own" names `tests/unit/guides/test_home.py::test_the_landing_page_links_each_page_of_the_docs_and_holds_no_guide_text`.
   3. "Release, last-tag and the review of another person's pull request leave the core" names `docs/backlog/add-ons-after-the-core.md`.
   4. "Lem's code has a modern style that tools hold" names the gates and `AGENTS.md`, "The app is Python 3.14 ...".
   `docs/rulings/rulings.md` is still one file.
   - no test: four bullets move between two documents; `tests/unit/guides/test_rulings.py` finds each test and path the new lines name
6. The report and the pull request give `wc -w` of `skills/lem/SKILL.md`, `AGENTS.md` and `docs/rulings/rulings.md` on the base and on the tip, and the words the stage files gained. `SKILL.md` and `AGENTS.md` have fewer words on the tip: `SKILL.md` has 8,231 words on `main` `64d4099e0`, and fewer after.
   - no test: the counts are numbers of the report and the pull request

## Where each fact goes

A fact of the two parts goes to the file that a session reads when it needs the fact. The question
for each line is "which session reads this, and which file did it read already?", never "which
stage file names the same word". The table below is the plan's reading of the code on `main`
`64d4099e0`; the builder checks each row in the code before it moves the line, and a row the code
does not bear out is a decision of the build.

| Fact of `SKILL.md` | Reader | Goes to |
| --- | --- | --- |
| the task directory, `lem task dir SLUG`, `.lem/state/tasks/SLUG/`, shared by worktrees, never committed | every task's session and its lead | `prompts/session.md`, its opening, beside `task directory:` |
| `task.json` is the one record, written only through `lem`; `lem task show` prints it | every task's session | `prompts/session.md` (it already says "The record is the truth") |
| `sessions.jsonl`, `session-acts.jsonl`, `session.md`, `talk.md`, `handoff.md` | every task's session | `prompts/session.md`; a line another file already says is not written again |
| `task.md`, `interview-notes.md`, `criteria-read.md`, `grilling/`, `directions.md`, `outside.md`, `criteria.md`, `criteria-change.md` | the shape | `stages/interview.md`, each where it is written, unless it says the fact already |
| `scout.md` | the shape, the lead | nothing is written: step 1 of `stages/interview.md` already writes the scout's report word for word into `scout.md`. The old clause "which only the criteria use" is false (`prompts/lead.md` step 1 reads `scout.md` for the plan; `stages/new.md` step 1 of "The request" reads the scout's facts against the topics), so it goes, and the report names it. Plan talk, question 3 |
| `investigation.md` | the investigation | `stages/investigate.md` |
| `ask/` | `ask-owner` | `harness/claude-code/ask-owner.md`, unless it says it already |
| `brief.md`, `talk-brief.md` | `start`, `plan` | where each is written (`stages/start.md`, `stages/plan.md`), unless said already |
| `report.md`, `reports/` | the lead | `stages/build.md`, which gives the report's form |
| `breaker-N.md` | the breaker | `stages/breaker.md` |
| what the landing keeps beside its record, `merge-review.md` | the landing | `stages/land.md` |
| `ticket.owed`, one holder of a ticket | the status, the end of a task | `stages/status.md`, beside its `ticket.owed` |
| `ticket.holder_unknown`: take no tracker step, and tell the owner to restore the files | each step that writes a ticket | the part of each tracker's skill that every write reads first: `skills/lem-linear/SKILL.md` (the paragraph "Before a write, look there", above `lem task ticket`) and `skills/lem-github/SKILL.md` ("What was done to an issue is written down") |
| a file a later step needs goes in the task directory, never in `/tmp` | every task's session and its lead, which brief the builders | `prompts/session.md`, beside the task directory |
| the plan of a standard task is a file in the settings' plans path | the lead | `stages/plan.md` (step 1 prints the path already: the line goes) |
| `lem task move` and its refusals, `--start-over` | every stage that moves a task | the one-line lead-in stays above the status table; each refusal goes where its case is met (`--start-over` in `stages/land.md`, `lem task resume` in `stages/park.md`), unless said already |
| the typed commands (`lem task read`, `span`, `planned`, `investigated`) and the spans paragraph | the stage that logs each | the stage that logs each; most stand there already (`tests/unit/texts/test_landing_texts.py` reads several) |
| "The board": its two commands (`lem board` and `lem board --task SLUG`), its server, the four views, where a row says he answers, the phone | the status | `stages/status.md`, a part "The board", with both commands as `SKILL.md` gives them. `harness/claude-code/show-page.md`, "The board", is not edited: it says how agterm shows the page that `lem board` opens, which is another fact, and it gives no command block (plan talk, question 6) |

What stays in `SKILL.md`, under the heading "Where a task keeps its state": a lead-in of one line,
the status table, the hold table and the paragraph "Nothing else keeps a task's place ...". That
paragraph names `lem task show SLUG`, `handoff.md` and the report, and says in the same sentence
that they are in the task's directory (`lem task dir SLUG`), so a session after a compaction finds
them with no other part. This keeps its words and adds the place; it is no new fact.

## Tasks

1. **The task's files leave `SKILL.md`.** In "Where a task keeps its state", keep the lead-in, the
   status table, the hold table and the paragraph on a compaction; move each other line by the
   table above, each to one file, and write nothing that the target file already says. Delete a
   line that no file uses, and name it with the code that holds it in the builder's report.
   Serves criteria 1 and 2. Files: `skills/lem/SKILL.md`, `skills/lem/prompts/session.md`,
   `skills/lem/stages/interview.md`, `skills/lem/stages/investigate.md`,
   `skills/lem/stages/build.md`, `skills/lem/stages/breaker.md`, `skills/lem/stages/land.md`,
   `skills/lem/stages/park.md`, `skills/lem/stages/start.md`, `skills/lem/stages/plan.md`,
   `skills/lem/stages/status.md`, `skills/lem/harness/claude-code/ask-owner.md`,
   `skills/lem-linear/SKILL.md`, `skills/lem-github/SKILL.md`, as each row needs.
2. **The board leaves `SKILL.md`, and every pointer follows.** "The board" becomes a part of
   `stages/status.md`, whose opening says "Open the board first" and names that part; the test
   `test_status_names_the_field_and_step_for_an_unpaid_ticket` reads `ticket.owed` in
   `stages/status.md` and no longer in `SKILL.md`; lines 133, 135 and 169 of
   `docs/rulings/history.md` name where each rule is now. The entry of lines 131 to 133 is
   rewritten whole, its bold sentence too, since that sentence names the hold `held` that is gone:
   "A decision of the plan does not hold the task: `owner` keeps what has no options, the criteria
   that wait for his yes, one more fact for an investigation and a step that is his to do", cited
   to the row `owner`. That row holds both halves: "no choice of a build waits for him" is the first
   (`tests/unit/owner/test_texts.py::test_the_holds_keep_what_has_no_options_and_a_block_leaves_no_document`
   reads it), and its list is the second. The hold `breaker` is another rule ("only the breaker
   stops"), outside this entry (plan talk, question 5). A new
   unit case, red on the base, holds criteria 1 to 3: `SKILL.md` has no `## The board`, keeps the
   rows `owner` and `blocked` and the compaction paragraph, and has no line of the task's files;
   `stages/interview.md` has the line on `scout.md`; `stages/status.md` has the four views with
   their keys; each tracker's skill has `holder_unknown`; the history entry names the hold `owner` in its
   sentence and its cite, and the word `held` nowhere. Builds on task 1. Serves criteria 1 to 3.
   Files: `skills/lem/SKILL.md`, `skills/lem/stages/status.md`, `docs/rulings/history.md`,
   `tests/unit/owner/test_texts.py`, a new `tests/unit/texts/test_the_shared_parts.py`.
3. **`AGENTS.md` loses what the code shows.** Before a cut, list every sentence of `AGENTS.md`
   that a test reads (`grep -rn AGENTS tests/`, then each case) and every part that a line of
   `docs/rulings/history.md` names as a ruling's one place ("A release", "Rules for a change
   here", "Checks" the loop, "Documentation describes the current state", "The app is Python
   3.14 ..."); none of them goes. Then cut what `ls`, a module's docstring, `tests/levels.py`
   or the `[checks]` comment of `.lem/settings.toml` holds: chiefly "Layout" (a line that repeats a
   docstring or a folder's listing) and the long paragraph of "Checks" on the levels. For each
   cut, read the holder first and check that it says the fact; a fact no holder says stays. The
   builder's report lists each removed fact with its holder. Serves criterion 4. Files:
   `AGENTS.md`.
4. **Four rulings move to the history.** Take C1 to C4 out of `docs/rulings/rulings.md` and add
   one line each to `docs/rulings/history.md`, in its form: the rule in bold, its holder, its days.
   The two with a test (C2, C4) go to "Held by a test or by the code"; the two with a place (C1,
   C3) go to "Kept in one place". Read the test each names and say in the line what it holds; when
   `tests/unit/guides/test_rulings_held.py` or another case holds another part of the same rule
   (the installed command's name, the install lines of the landing page), name it beside the one
   the criterion names. The history's opening says where the full text of a moved line is in git:
   add that the four lines of this task are in git at `64d4099e0`. No other bullet changes, and
   `tests/unit/guides/test_rulings.py` must find each named test. Builds on task 2. Serves
   criterion 5. Files:
   `docs/rulings/rulings.md`, `docs/rulings/history.md`, and `tests/unit/guides/test_rulings.py`
   only when its lists of kept or held rules name these four.

Tasks 1, 2 and 4 run one after the other: tasks 1 and 2 both edit `SKILL.md`, and tasks 2 and 4
both edit `docs/rulings/history.md`, which rule 5 of `agents/lem-builder.md` commits as a whole
path (plan talk, question 4). Task 3 touches only `AGENTS.md` and runs beside them. Criterion 6 is the lead's report and the pull request: the counts on the base
are in the criteria, and the lead counts the tip after the last task.

## Decisions

- **The facts that every task's session reads go to `prompts/session.md`.** The task directory,
  the record written only through `lem`, `session.md`, `handoff.md` and the transcripts serve
  10 to 25 stage files (the scout's grep; the grilling's obstacle 1, Fable). Every task's session
  reads `prompts/session.md` first, and the lead is that session, so one place there reaches each of
  them; one copy in each stage would break "once". Rests on `prompts/session.md`, "Read, in this
  order", and `prompts/lead.md` step 1.
- **The rule on `/tmp` goes to `prompts/session.md`, beside the task directory.** Today it reaches
  every task's session and its lead through `SKILL.md`, and they write each builder's brief; a
  builder does not read `SKILL.md`. `prompts/session.md` keeps exactly those readers, also when a
  project brings its own `.claude/agents/lem-builder.md` (`harness/claude-code.md`,
  `spawn-builder`), whose text an update of Lem does not reach. Rests on the first decision above.
  Plan talk, question 2.
- **The rule of an unknown ticket holder goes to the tracker's skill, where each ticket write is
  decided.** When `holder_unknown` names records, `owed` is empty (`src/lem/model/task/ticket_owner.py`,
  `owner`), but no tracker step reads `owed` before it writes: the drop of `stages/correct.md`, the
  landing of `stages/land.md` and the answer of `stages/investigate.md` each `load-skill` the
  tracker, whose steps write unless the step is on record (`skills/lem-linear/SKILL.md`, "drop" step
  1; `lem issue` of `skills/lem-github/SKILL.md`). The tracker's skill is the one file every such
  write passes, so the rule goes to its part that each write reads first, in both trackers. A
  project names one `tracker.kind`, so each session reads the rule once. Plan talk, question 1.
- **The finished plans and the behavior ledger keep their pointers to `SKILL.md`.** A finished plan
  is the record of its day, and `tests/ledger/check.py` checks the ledger's paths against a fixed
  commit (the grilling's obstacle, Astra).
- **The heading "Where a task keeps its state" stays** over the two tables and the compaction
  paragraph, so line 135 of the history keeps its part's name.
- **A sentence of `AGENTS.md` that a line of the history names as a ruling's one place stays**,
  as a sentence a test reads does (the grilling's obstacle 4, Fable).
- **The proof of criteria 1 to 3 is a new unit case that is red on the base**, since the hold test
  and the `ticket.owed` test pass on the base too (the grilling's obstacles, Fable and Astra).
- **Criterion 1's `grep -c` prints 0 and exits 1**: the criterion names the printed count, and no
  check of the landing runs it (Astra's obstacle on `checks_judge.py`); the unit case holds it.

## Not verified

- That a real task's session finds each moved fact where it now stands: a stage file's test is a
  real task (`AGENTS.md`, "Checks"). The next task on this Lem is that test.
- The words a session saves at its start: the plan measures `wc -w` of the files, not the tokens
  a session loads.

## Plan talk

Who argued the plan:

- the reviewer: Codex, model GPT 6.2 Sol, effort high, as its pane's status line showed them (seat
  `codex/gpt-6.2-sol:high`, from `.lem/settings.toml`). One reviewer sat; no stand-in.
- the defender: Claude Code, model Opus 5.5, effort high, as its pane's status line showed them.

Six turns: the reviewer's list, two answers of each side, and the close. Agreement carries no
authority: the review before the pull request reads each settled position as a claim.

The list, numbered as the reviewer gave it:

1. **Who reads the rule for an unknown ticket holder before a tracker write?** The plan put it only
   in `stages/status.md`, which no tracker write reads. Repaired at the cause (`54fe3f9a6`): the
   rule goes to the part of each tracker's skill that every write reads first. The reviewer held
   that the status path then loses "tell the owner to restore those files"; the defender refuted
   that the code names each unread record on every survey the status runs
   (`src/lem/store/survey.py`, `warnings`, through `task_reads.surveyed` and
   `src/lem/app/owner/listing.py`). It held a second time: **a design choice**, open. Kept: the
   rule in the tracker skills only, and the code's warning for the status, by criterion 2 and the
   direction "No fact is copied into several stages". Reversed: the status itself also tells the
   owner to restore the files, as the reviewer holds. `stages/plan.md`, step 5, took it: the gate judged it cheap, and the kept decision stands (decision 3, `--by gate`).
2. **How does the rule on files a later step needs reach a project's own builder?** Refuted first
   with the `spawn-builder` contract (`harness/README.md`); it held, since a project's builder file
   is not reached by an update while `SKILL.md` reaches the session today. Repaired at the cause
   (`4ba254c50`): the rule goes to `prompts/session.md`, the same readers as today. Settled
   (`src/lem/app/sessions/brief.py`, `FIRST`; `prompts/lead.md`), settled by the two, not checked by
   the review.
3. **Which part of the scout rule moves to the interview?** Repaired (`c13cb7c4a`): nothing is
   written, since step 1 of `stages/interview.md` already writes `scout.md`, and the false clause
   "which only the criteria use" goes. Settled (`prompts/lead.md` step 1), settled by the two, not
   checked by the review.
4. **Who owns `docs/rulings/history.md` while tasks 2 and 4 run?** Repaired (`db04e03e1`): task 4
   builds on task 2. Settled (rule 5 of `agents/lem-builder.md`), settled by the two, not checked by
   the review.
5. **How does the history entry at line 133 keep the whole rule?** Repaired (`e387768ca`): the
   entry's sentence names `owner` too. The reviewer held that "keeps what has no options" once took
   in an irreversible choice, which the breaker holds since 2026-11-20 (`826f38f17` shows the
   2026-11-16 text); the defender refuted with the test named for that phrase on the `owner` row. It
   held a second time: **a design choice**, open. Kept: the entry's historical phrase with `owner`
   in place of `held`. Reversed: the entry states the waits the row `owner` covers, with no "what
   has no options". `stages/plan.md`, step 5, took it: the gate judged it cheap, and the kept decision stands (decision 4, `--by gate`; the judge noted that "Documentation describes the current state." leans to the reversed one).
6. **Where does the status stage find the two board commands?** Repaired (`1d450737f`): both
   `lem board` and `lem board --task SLUG` move to `stages/status.md`; `show-page.md` is not edited.
   Settled ("Subcommands", the status rows), settled by the two, not checked by the review.

Mechanisms a repair added: none. The repairs of 1 and 2 changed a decision of the plan (at the
cause); no layer stayed. Raised after the first turn: none. Refused as unpriced: none.

What changed in the plan, by question and by task:

- Task 1: the rule of an unknown ticket holder goes to `skills/lem-linear/SKILL.md` and
  `skills/lem-github/SKILL.md`, not to `stages/status.md` (1); the rule on files a later step needs
  goes to `prompts/session.md`, and `agents/lem-builder.md` leaves the file list (2); `scout.md`
  gets no new line, and its false clause goes (3).
- Task 2: the board's part in `stages/status.md` takes both commands (6); the history entry of
  lines 131 to 133 is rewritten whole with the hold `owner` (5); the unit case checks the tracker
  skills and the whole entry (1, 5).
- Task 4: builds on task 2 (4).
- Decisions: the decisions on the ticket holder and on `/tmp` are rewritten (1, 2).
