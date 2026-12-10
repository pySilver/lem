# A brainstorm before the interview

careful: yes, because it reaches four of the owner's topics: it changes two bullets of his rulings
(a brainstorm skill leaves "out of scope", and "lets brainstorm" starts it), it adds the seat
`brainstorm` to the settings, the interview's first ask puts Lem's guess on a choice that is his,
and it ships a new skill in the plugin.

## Acceptance criteria

Size: full, because it adds a skill, a seat, a question of the interview and a stage part, and changes two of the owner's rulings.

1. In a task that runs with the owner, the first questions of the interview (Lem's questions on
   the change before the acceptance criteria) add one, "Brainstorm first, or the interview?", with
   Lem's guess first and one line on what each costs: "Brainstorm first" opens one more session
   beside the task's, on the brainstorm's seat (Fable by default), for some minutes of talk before
   the questions; "Interview" asks the questions on the thing as he typed it, in the task's
   session. The guess is "Brainstorm first" when the ask names a result and no way to it, or a way
   where several are possible, and "Interview" when it names the thing to build.
   1. The owner types `/lem the export should show the gift notes`.
   2. The first ask shows the question with "Brainstorm first" as Lem's guess.
   3. The owner types `/lem add the column gift_note after notes in orders.csv` in another task.
   4. Its first ask shows the question with "Interview" as Lem's guess.
   - no test: the first ask's question and Lem's guess, which is text of a stage file and the skill; its test is a real task
2. A task that Lem gives to one builder (the fast track) and a task that runs without the owner
   get no brainstorm question and no brainstorm: `/lem the README says recieve` goes to its one
   builder as before.
   - no test: the fast track and an autonomous task skip the question, which is text of a stage file and the skill; its test is a real task
3. When the owner keeps "Brainstorm first", the task's session names the brainstorm's session in
   one line and says that the task waits for him there; a fresh agent talks with him, shows two to
   four ways from the cheapest to the largest with "as you asked", "do nothing" and at least one
   way of another kind among them, and he picks one; then the brainstorm's session ends, and the
   interview's next question waits for him in the task's session.
   1. The owner keeps "Brainstorm first" for the gift notes.
   2. The task's session says in one line that the task waits for him in the session
      `gift-notes-in-export · brainstorm`, which agterm's sidebar marks as waiting.
   3. There, an agent on the brainstorm's seat reads the export code and asks what a person does
      with the note.
   4. It shows three ways: do nothing; the note printed on the packing slip, with no change to the
      export; the note in each row of the export, as he asked.
   5. He picks the packing slip, and `brainstorm.md` in the task directory, outside the
      repository, holds the ways, his pick in his words and each way he refused with his why.
   6. The brainstorm's session ends, and the interview's next question waits in the task's
      session.
   - no test: the companion, the ways and the pick, which is text of a stage file and the skill; its test is a real task
4. After a brainstorm, the interview asks nothing that `brainstorm.md` answers, the owner's pick is
   a direction that his criteria page shows and the plan follows, and the pull request names his
   pick and each way he refused, one line each.
   1. `brainstorm.md` says his result ("the packer reads the note when he packs the order") and
      his pick ("the note on the packing slip").
   2. The interview asks no question on why the notes are needed or for whom.
   3. `directions.md` holds his pick in his words, his criteria page shows it among his
      directions, and the lead's plan follows it.
   4. The pull request says "the brainstorm's pick: the note on the packing slip", and one line
      for each way he refused, with his why.
   - no test: the interview's reading of `brainstorm.md` and the pull request's lines, which is text of a stage file and the skill; its test is a real task
5. The brainstorm seat is `claude/fable:high` unless one of Lem's settings files names another,
   and the first file that names it wins: this machine's `.lem/settings.local.toml` for the
   repository, then the repository's shared `.lem/settings.toml`, then the developer's own
   `~/.config/lem/settings.toml`. A seat with another agent than Claude is refused by each command
   that reads the file that names it, also inside a running task, with the reason that the
   brainstorm runs in Claude Code only: `seats.brainstorm = "codex/gpt-6.2-astra:high"` is
   refused, and it says that only the agent `claude` may sit there.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/test_load.py::test_a_brainstorm_seat_of_another_agent_is_refused_in_each_file` in `tests/unit/settings/test_load.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_brainstorm_seat.py::test_a_brainstorm_seat_of_codex_is_refused_inside_a_task` in `tests/unit/sessions/test_brainstorm_seat.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_brainstorm_seat.py::test_the_brainstorm_sits_on_fable_with_opus_as_its_fallback_by_default` in `tests/unit/sessions/test_brainstorm_seat.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_brainstorm_seat.py::test_the_brainstorm_takes_the_seat_and_the_fallback_the_files_name` in `tests/unit/sessions/test_brainstorm_seat.py`
6. When the brainstorm's agent gives an error as it starts, the brainstorm runs on the fallback
   seat when that is a Claude seat, and says so; with no Claude fallback, the interview goes on
   with no brainstorm; each of the two ends is a decision of Lem's, which the board's task panel
   and the pull request show.
   1. Fable answers "model not available" as the brainstorm starts.
   2. The brainstorm starts again on `claude/opus:high`, the fallback, and its first line says
      that Opus runs it in place of Fable.
   3. In a project whose fallback is `false` or a Codex seat, the task's session says in one line
      that no brainstorm can run and why, and the interview's questions on the thing start.
   4. The task's panel on the board and the pull request each show the line "the brainstorm ran
      on claude/opus:high in place of claude/fable:high", or "no brainstorm ran" with its why.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_brainstorm_seat.py::test_the_brainstorm_has_no_fallback_when_none_of_claude_can_stand_in` in `tests/unit/sessions/test_brainstorm_seat.py`
   - no test: the start on the fallback, its first line and the two decisions, which is text of a stage file and the skill; its test is a real task
7. In a session that is no task's, `/lem brainstorm the export` starts the brainstorm by hand, and
   the plain words "let's brainstorm this" start it only once `/lem` was typed in that session; it
   ends with his pick and its record shown in the conversation, written to a file only where he
   says; "interview me about the export" still starts the interview helper.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_rulings_held.py::test_the_shipped_skills_start_only_for_lem` in `tests/unit/guides/test_rulings_held.py`
   - no test: the record shown in the conversation, which is text of a stage file and the skill; its test is a real task
8. Lem's texts say that the brainstorm is Lem's own step before the interview: the owner's rulings
   do not put a brainstorm skill out of scope and say that "lets brainstorm" starts it, the
   interview helper says the brainstorm comes before it, and the docs say what the brainstorm is,
   when Lem offers it, how to skip it, what it costs in sessions, model and time, the words that
   start it, and that in a task it writes no file into the repository.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_rulings_held.py::test_opinionated_no_shipped_skill_is_out_of_scope_and_the_set_is_the_ten` in `tests/unit/guides/test_rulings_held.py`
   - no test: the other sentences of the rulings, the interview helper and the docs

## How it works

```mermaid
flowchart TD
  A["A request on the standard track, with the owner"] --> B{"First ask: brainstorm first?"}
  B -->|"Interview"| F["The questions on the thing"]
  B -->|"Brainstorm first"| C{"The brainstorm seat starts?"}
  C -->|"yes"| D["He talks with the brainstorm agent and picks a way"]
  C -->|"error, a Claude fallback"| E["The fallback runs it, and says so"]
  C -->|"error, no Claude fallback"| G["One line: no brainstorm, and why"]
  E --> D
  D --> H["brainstorm.md in the task directory"]
  H --> F
  G --> F
  F --> I["The criteria for his yes, with his pick as a direction"]
```

## The design

- **The brainstorm is a companion session of the task's session**, `SLUG · brainstorm`, opened on
  the seat `brainstorm` with a brief that loads `lem-brainstorm`, as the plan talk's pair opens on
  the planner's seat (`skills/lem/harness/claude-code/plan-talk.md`). The task stays `shaping`
  with its hold `owner: interview`: no new status, hold, phase, span name or stand-in value is
  written, so a record of this release is one that 0.4.27 reads (the two-release rule of
  `AGENTS.md`). No span is added or changed: the `interview` span, which step 1 of the interview
  opens before the first ask and which takes no field (`FORMS` in
  `src/lem/model/task/span_forms.py`), stays open across the brainstorm, so the time card counts
  the brainstorm's minutes as the interview's (question 9).
- **The brainstorm ends with one record: the decision of his pick** (questions 1 and 3). The
  brainstorm's agent writes `brainstorm.md` whole, then logs, as its last act, `lem decisions log
  SLUG --by owner --what "the brainstorm's pick" --chose "HIS PICK" --words "HIS WORDS" --why
  ...`; when he ends it early ("just build it"), the same line with `--chose "no pick: the owner
  ended the brainstorm"`. The task's session waits with `lem session wait SLUG --event decision
  --companion ID` (a `kind` of the journal, `DecisionNoted` in `src/lem/records/journal/task.py`;
  `--companion` alone is refused by `exactly_one` in `src/lem/cli/session/wait.py`, and `--until
  held` ends at once under the interview's own hold). The task's session logs the fallback's
  decision before the wait starts. A new decision need not be the pick: the owner's careful word,
  typed in another session, logs one too (`skills/lem/stages/correct.md`). So on each end of the
  wait the task's session looks for the decision "the brainstorm's pick" in `lem decisions list
  SLUG`: while there is none and the companion is there, it runs the same wait again (Lem's
  decision 13, by the gate, after the plan talk's question 1). With the pick there, it closes the
  companion (the harness part), and the interview's next
  question waits in the task's session, where he goes by his own click. A fresh task session
  (after a compaction or a dead session) tells the three cases apart from the record and the file:
  a decision "the brainstorm's pick" in `lem decisions list SLUG` means the brainstorm ended, and
  the interview goes on; none, with `brainstorm.md` in the task directory, means it stopped in the
  talk, and the session opens the companion again, whose fresh agent reads `brainstorm.md` and
  goes on; neither file nor decision means it never started, and the first ask's answer still
  holds. A wait that ends with `gone` (the companion closed with no pick) is the second case.
- **The fallback is no stand-in record.** `lem seat show SLUG brainstorm` prints the seat and its
  `fallback`: the settings' `seats.fallback` when its agent is `claude` and it is not the
  brainstorm's own seat, else null, by the rule `took_seat` in `src/lem/app/sessions/seats.py`
  keeps for the other roles (question 8). A brainstorm that its seat cannot start opens once more
  on that fallback, and the task's session logs it with `lem decisions log SLUG --by lem` ("the
  brainstorm ran on claude/opus:high in place of claude/fable:high"); a null fallback, or a
  fallback that gives an error too, is the decision "no brainstorm ran" with the seat and the
  error of each start, and the interview's questions on the thing start (criterion 6). No third
  start. `lem seat failed` and `StandIn.seat` are not changed.
- **The start is read on the companion's screen, once its first turn ended** (question 2). Claude
  Code with a model it cannot use stays open and shows the error, so a live `claude` process is no
  start. The harness part opens the companion with the brief as its first prompt, then waits for
  that turn with agterm's own bounded wait on the companion's status (`agtermctl session wait
  --until completed --until blocked --timeout 120`, a guess of 120 s, not measured), and reads
  its screen with `agtermctl session text`: an error of the kinds of `second-opinion.md`
  (`missing`, `login`, `tokens`, `usage-limit`, `model`) is a start that failed, which takes the
  fallback above; no error is a start, also when the turn still runs at the bound (a slow agent
  is no error). This sits on the decision "the brainstorm is a companion session", which rests on
  the checked pattern of the plan talk's pair and on the two-release rule; without it, a Fable
  that the account cannot use leaves the owner before an error and the interview never starts.
- **The waiting mark is set by the task's session, once, after the companion's first turn**
  (question 7). After the screen read finds a start, and only once the companion's first turn
  ended (when it still runs at the bound, one more `agtermctl session wait --target ID --until
  completed --until blocked`, with no bound, comes first; Lem's decision 16, by the gate, after
  the plan talk's question 2), the task's session runs `mark-waiting` on
  the companion's id (`--auto-reset`, so the mark holds until his visit), since the companion's
  own turn-end hooks set it active again (`skills/lem/harness/claude-code.md`, "mark-waiting").
  No turn of the companion runs before his answer, so nothing clears the mark before his click.
  The open questions after that are lines in a talk he is in, which lose their mark at the turn's
  end as every line of `ask-owner` does today; the ways page keeps it through the Stop hook
  (`restore_open` in `src/lem/hooks/stop_agterm.py`), since `lem ask page` runs in the companion
  and writes its marker under the companion's id (the ways page below).
- **The effort is `high`**: the owner waits in the companion for the first message, which the
  skill wants within a few minutes, and `high` is the effort of Lem's other Fable seat, the first
  expert of `.lem/settings.toml`. A project sets another in `seats.brainstorm`.
- **The skill is the approved draft** (`approved-lem-brainstorm-SKILL.md` in the task directory).
  It changes only where the wiring needs it, and the pull request names each change.
- **The ways page is `ask-owner` as a page, from the companion** (question 6): the skill shows
  the ways as one page in a task "where the stage that loaded you says". The brainstorm's agent
  makes the page's explainer and puts the ask (`lem ask put SLUG --file`), then runs `lem ask page
  SLUG ASK` in the companion. `bound` in `src/lem/app/asks/at_mac.py` takes `terminal.here()`, the
  session the command runs in, so the page opens over the companion, where he talks; the task's
  hold `owner: interview` makes it a talk's ask (`talk` in `src/lem/model/asks/place.py`), so it
  stays in the session and never reaches the Inbox, as the ruling on one place for a question
  says; and its answer comes back with `lem ask took`. No `show-page`. The ways, from the cheapest
  to the largest, each with its story, what it touches and whether it can be taken back, are the
  ask's own Markdown text above its question block, so they show on the page where he picks
  (`shown` in `src/lem/model/asks/page_text.py` keeps the text outside the blocks); past 300 words
  outside folds (`checked` in `src/lem/app/asks/checked.py`) each story goes into a closed
  `<details>` fold and its name and one line stay open. The block below lists the same names,
  bare, with the pick first, as `guess_first` in `src/lem/model/asks/checks.py` asks of every
  question of Lem (Lem's decision 17, by the experts, after the plan talk's question 6).
- **The first ask holds only the first questions when Lem's guess is "Brainstorm first"**
  (question 4). Step 2 of the interview puts the questions on the thing that are ready into the
  first ask; with the guess "Brainstorm first", it puts none: the first ask is the three first
  questions alone, and the questions on the thing come after his answer, at once on "Interview",
  or after the brainstorm on "Brainstorm first", with `brainstorm.md` read. With the guess
  "Interview" the first ask is as today; when he picks "Brainstorm first" against it, his answers
  of that ask stay in `interview-notes.md`, and the brainstorm's agent reads that file with the
  ask and asks nothing it answers.
- **"Do nothing" makes the interview's next question a drop** (question 5). When his pick is "do
  nothing", the interview's next question in the task's session is one line, "Drop SLUG, as your
  pick says? (y/n)": his yes is his `/lem drop SLUG` (`skills/lem/stages/correct.md`, "drop", with
  his pick as its reason), and nothing is built; his no asks, in one line, which way he wants, and
  the interview goes on with that way as his pick. No branch with no commit reaches the landing.
  His no and his way are one more decision of his, `lem decisions log SLUG --by owner --what
  "the brainstorm's pick, after his no to the drop" --chose "HIS WAY" --words "HIS WORDS"`, and
  "do nothing" is logged as a way he refused, so the pull request names the way the plan follows
  as his pick, as criterion 4 asks; the first line "the brainstorm's pick: do nothing" stays
  above it (Lem's decision 14, by the gate, after the plan talk's question 5).
- **The first ask with the guess "Interview" stays as today** (Lem's decision 15, by the gate,
  after the plan talk's question 4): when he picks "Brainstorm first" against that guess, the
  ready questions on the thing were on that page already, and his answers to them stay in
  `interview-notes.md`, which the brainstorm reads.
- **By hand, the brainstorm runs on the session's own model** (question 10). `/lem brainstorm` in
  a session of no task loads `lem-brainstorm` there (`load-skill`), as `/lem interview-me` loads
  its skill; no task means no `lem seat show SLUG`, and a companion for a session of no task is a
  new path this task does not need (criterion 7 asks the record "shown in the conversation"). The
  skill's line "Lem runs you on its `brainstorm` seat" becomes "In a task, Lem runs you on its
  `brainstorm` seat; by hand you run on the session's model, and your first line names it", a
  wiring change named in the pull request. Criterion 5 is the seat of a task's brainstorm.
- **The guess of criterion 1 is a guess**, not measured: the owner's words of 2026-12-08 give the
  rule, and he corrects it with his answer.

## Tasks

1. **The seat `brainstorm`** (tests first: the refusal of a Codex seat and the fallback's null are
   new rules that fail on the base). `[seats] brainstorm` in the settings, default
   `claude/fable:high`, agent `claude` only, written whole; `lem seat show SLUG brainstorm` with
   its `fallback`, null when it is off, not `claude`, or the brainstorm's own seat; the comment of the template of `lem init`. Serves criteria 5 and 6. Files:
   `src/lem/settings/shared.py`, `src/lem/settings/seats.py`, `src/lem/app/sessions/seating.py`,
   `src/lem/app/sessions/seats.py`, `src/lem/cli/seat/show.py`, `src/lem/app/init/template.py`,
   and the settings' docs strings.
2. **The skill `lem-brainstorm`** (tests after: the guard tests of the shipped skills list it).
   `skills/lem-brainstorm/SKILL.md` from the approved draft, with each change for the wiring named
   in the task's report (among them the line on the seat by hand, the ways page as `ask-owner`
   from the companion with the ways' stories as its text above the block (Lem's decision 17), the
   decision of his pick as its last act, and `interview-notes.md` among what it reads); `NOTICE` credits obra/superpowers; `SHIPPED` and `OUT_OF_SCOPE` of
   `tests/unit/guides/test_rulings_held.py`, and the list of texts of
   `tests/unit/criteria/test_texts.py`. Serves criteria 3 and 7.
3. **The interview's brainstorm question and the brainstorm's part of the stage** (no test of its
   own: a stage text's test is a real task). Step 2 of `skills/lem/stages/interview.md` asks the
   third question by criterion 1, only in a task that runs with the owner, with no question on the
   thing beside it when the guess is "Brainstorm first", logs his answer as his,
   and on "Brainstorm first" names `skills/lem/stages/brainstorm.md` in one line; that new file
   opens the companion, waits for its end, takes the fallback of criterion 6, and gives the
   interview `brainstorm.md`; step 2 and 3 of the interview read `brainstorm.md`, ask nothing it
   answers and write his pick into `directions.md` (after "do nothing", the one line of the drop), and log each way he refused as his decision
   (`lem decisions log SLUG --by owner`, one line each in the pull request); his pick is the
   decision the brainstorm's agent logged as its last act, and nobody logs it again; the fallback
   that ran it, or the brainstorm that did not run, is a decision `--by lem`; `skills/lem/prompts/lead.md` names
   `brainstorm.md` among the task's files it reads. The harness part,
   `skills/lem/harness/claude-code/brainstorm.md`, opens the companion on the seat, reads its
   start on its screen after the first turn, marks it waiting, and closes it, and
   `skills/lem/harness/claude-code.md` lists it. `skills/lem/SKILL.md`: the helper row takes
   `/lem brainstorm` and "let's brainstorm this"; the harness's contract
   (`skills/lem/harness/README.md`) lists the skill. Lines of `tests/unit/texts/word_limits.toml`
   for the two new texts at their counts. Serves criteria 1 to 4, 6 and 7.
4. **The rulings and the documents** (the writer, last). `docs/rulings/rulings.md`: the bullet
   "Opinionated" loses "a brainstorm skill", and "A helper starts from plain words" says that
   "lets brainstorm" starts the brainstorm, both from his words of 2026-12-08;
   `skills/lem-interview-me/SKILL.md` (lines 15 and 185, "a brainstorm ... downstream") says that
   Lem's brainstorm comes before the interview; `docs/index.md` (line 133, "Let's brainstorm this"
   starts `interview-me`), `docs/flow.md` for the step before the interview, and
   `docs/settings.md` for the seat. Serves criterion 8.

## Plan talk

Who argued the plan:

- Reviewer: Codex, `codex/gpt-6.2-sol:high` (status line: GPT 6.2 Sol, high), the seat
  `reviewer` of `.lem/settings.toml`. Another family than the defender's.
- Defender: Claude Code, Opus 5.5, high (status line).

Seven turns, ten questions in the reviewer's first list; no question raised after it, and no
addition refused. Each settled position is settled by the two, not checked by the review.

1. **What ends the task's session's wait.** Repaired at the cause (cd74c71ba): the brainstorm
   ends with the decision of his pick, logged by its agent as its last act, and the task's
   session waits with `lem session wait SLUG --event decision --companion ID`. Held twice: a
   careful word from another session logs a `DecisionNoted` too and ends the wait before a pick
   (`entry_of` in `src/lem/app/sessions/waiting.py`; `skills/lem/stages/correct.md`, "His
   careful word"). **A design choice**, decided by the gate (Lem's decision 13, checkable): on each
   end the task's session looks for the pick in `lem decisions list` and waits again while there
   is none.
2. **How a start error is seen while Claude Code stays open.** Repaired as a layer over D1, "the
   brainstorm is a companion session" (cited: the pair of `harness/claude-code/plan-talk.md`, the
   two-release rule of `AGENTS.md`): a bounded agterm wait on the companion's first turn, then a
   screen read (4cb437654). Held twice: at the bound the turn may still run, and the mark the
   task's session sets then is cleared by the turn-end hook (`mark-waiting` in
   `skills/lem/harness/claude-code.md`). **A design choice**, decided by the gate (Lem's decision
   16, checkable, on the ruling that a waiting session shows its mark): the mark is set only
   after the first turn ended.
3. **What record tells a fresh session that the brainstorm ended.** Closed, same decision as 1
   (cd74c71ba): the pick decision, `brainstorm.md`, or neither. Settled by the two, not checked by
   the review.
4. **Which questions go in the first ask before the brainstorm choice.** Repaired at the cause
   (3b5a35f2a): with the guess "Brainstorm first" the first ask holds only the three first
   questions. Held twice: with the guess "Interview" the ready questions on the thing are still on
   the first page when he picks "Brainstorm first" against it, and criterion 1 says "before the
   questions". Defender's refutation: step 2 of `skills/lem/stages/interview.md` puts ready
   questions there for the guess "Interview", and an answer he gives is his word in
   `interview-notes.md`. **A design choice**, decided by the gate (Lem's decision 15, cheap): the
   first ask with the guess "Interview" stays as today.
5. **Where the task goes after "do nothing".** Repaired at the cause (3b5a35f2a): one line, "Drop
   SLUG, as your pick says? (y/n)". Held twice: after his "no" and another way, the recorded pick
   stays "do nothing", and `line_of` in `src/lem/app/landing/pr_decisions.py` prints it in the
   pull request. The defender did not refute it. **A design choice**, decided by the gate (Lem's
   decision 14, checkable on criterion 4): his no and his way are one more decision of his.
6. **Why the ways page used `show-page`.** Repaired at the cause (3b5a35f2a): the ways page is
   `ask-owner` as a page from the companion (`bound` in `src/lem/app/asks/at_mac.py` takes
   `terminal.here()`). Held twice: `guess_first` in `src/lem/model/asks/checks.py` puts the
   recommended option first, against criterion 3's cheapest-to-largest order; the explainer that
   holds the ways in order is a link under the page's title (`shown_in` in
   `src/lem/app/asks/explained.py`), not the page where he picks. **A design choice**, decided by
   the experts (Lem's decision 17: the gate held it, the personas split 2 to 2, the dialectic
   found no break in either; Fable and Astra both picked it): the ways in order with their
   stories are the ask's own text above the block, and the block keeps the pick first.
7. **What keeps the brainstorm's waiting mark.** Closed, a layer over D1 (4cb437654): the task's
   session runs `mark-waiting` on the companion after its first turn; the ways page keeps the mark
   through `restore_open` in `src/lem/hooks/stop_agterm.py`. Settled by the two, not checked by
   the review.
8. **A fallback that is the failed seat, or fails too.** Closed at the cause (4cb437654): the
   fallback is null when it is the brainstorm's own seat, as `took_seat` rules; a second failure
   is the decision "no brainstorm ran". Settled by the two, not checked by the review.
9. **The span of the brainstorm.** Closed at the cause (cd74c71ba): no `--job`; the `interview`
   span stays open across the brainstorm (`FORMS` in `src/lem/model/task/span_forms.py`).
   Settled by the two, not checked by the review.
10. **The model of a brainstorm by hand.** Closed at the cause (3b5a35f2a): by hand it runs on
    the session's model, and its first line names it; the skill's seat line changes for it.
    Settled by the two, not checked by the review.

Mechanisms the repairs added: the bounded wait and screen read of the start (question 2) and the
task's session's waiting mark on the companion (question 7), each a layer over D1, which cites the
plan talk's pair and the two-release rule. Decisions two questions named: the end of the wait
(1 and 3) and D1 (2 and 7).

What changed, by task: task 1, the fallback's null for the brainstorm's own seat; task 2, the
skill's wiring changes (the seat by hand, the ways page, the pick decision, `interview-notes.md`);
task 3, the end by the pick decision, the start read, the mark, the first ask under the guess
"Brainstorm first", and the drop after "do nothing"; task 4, none.

## Decisions of the plan

- No interview for this task: the owner approved the form and the skill's text (Lem's decision 2).
- The companion, not a phase of the record: a phase would add a value to the phase, the hold and
  the span name, each a form 0.4.27 does not read; the companion is a pattern the harness checked
  already (the plan talk's pair).
- The fallback by a decision line, not `lem seat failed`: `StandIn.seat` is a closed set that
  0.4.27 reads.
- No brainstorm in a task without the owner: the approved skill says "Only while he is there",
  and the ruling "A task runs with him, or autonomously from its open" keeps an autonomous task
  free of questions.

## Notes for the builders and the writer

From the personas' three reads and the experts' answers (the task directory's `criteria-read.md`
and `experts/`); none changes a criterion.

- The cost line of criterion 1 shows the seat that `lem seat show SLUG brainstorm` prints when a
  project sets its own, since "Fable by default" alone does not tell that owner what runs; it
  gives the time as a guess, labeled as one, until a run measures it.
- The brainstorm writes `brainstorm.md` as it goes (the approved skill, section 5), so a failure
  after some minutes of talk loses nothing; a fresh brainstorm agent reads the file and goes on.
- His "just build it", or a pick in the first minute, ends the brainstorm at once (the approved
  skill, "When").
- A wrong `seats.brainstorm` in the shared file refuses each command that reads that file, as a
  wrong seat of any role does today; the docs say so where they name the seat.
- The criteria and the pull request name the pick in words a reader of the pull request knows
  ("the owner picked ... before the work started"); the task's name stays as the ask named it.
- The docs (task 4) say where the task directory is (`.lem/state/tasks/SLUG/`, which git
  ignores), what a project's `seats.brainstorm` does for each person of the repository, what
  happens when the account cannot use the brainstorm's model (criterion 6), and that plain words
  start a brainstorm by hand only after `/lem` in that session.

## What it will not verify

- Whether the brainstorm finds better ways than the interview alone: no task ran it yet, and its
  test is the first real task with "Brainstorm first".
- Fable's answer to an error on another machine: the fallback's case is tested with the seat
  command and the stage text, not with a real failure of Fable.
