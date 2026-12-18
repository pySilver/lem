# A developer in Codex shapes a task in his own thread, and can brainstorm on a Codex seat

careful: yes. The owner called the task careful (2026-12-17T22:40:41Z), and the plan reaches three
of his topics: "A decision that is the owner's is taken without him" (task 1 changes which
session's typed words prove his yes to the criteria), "A task's record is lost or wrong" (task 1
writes the session line and the open act of a Codex thread) and "Lem reads a project's settings
wrong" (task 1 lets the brainstorm's seat and its fallback name Codex).

## Acceptance criteria

Size: full, because two paths of the shape change, the here open and the brainstorm's seat, and the proof of the owner's word sits between them.

1. In Codex, the owner's `here` runs the shape in the thread he typed `/lem new` in, also with no Claude Code on the Mac: the task's record names that thread and the agent `codex`, and his Inbox reply to the task's questions comes back into that thread.
   1. Codex thread `019b2c4e` runs `/lem new export-notes`; `claude` is not on the `PATH`.
   2. He answers `here`.
   3. `lem session list export-notes` names thread `019b2c4e`, agent `codex`, phase `shape`.
   4. He answers the interview's page in his Inbox; the reply comes into thread `019b2c4e`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_here_open.py tests/unit/sessions/test_here_shape.py` in `tests/unit/sessions/test_here_open.py` `tests/unit/sessions/test_here_shape.py`
2. A Codex thread that Lem cannot verify takes the shape to a session of its own, with one line of why: thread `019b2c4e` with no rollout file of its own gets "the task opens in a session of its own" and the reason, and `export-notes` opens with `--why new`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_here_open.py` in `tests/unit/sessions/test_here_open.py`
3. Only the owner's own words in the shape's own thread prove his word for that task: an agent's words, or his reply in another task's thread, approve no criteria.
   1. The criteria of `export-notes` wait in thread `019b2c4e`.
   2. A subagent of that thread writes "Yes": Lem refuses it as his yes.
   3. His "Yes" in the Inbox thread of `gift-note` is refused for `export-notes`.
   4. His "Yes" typed in thread `019b2c4e` approves them.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_owner_word.py` in `tests/unit/owner/test_owner_word.py`
4. After a here shape ends, the owner's own session holds the task no more, in Claude Code and in Codex: in the session where he shaped `export-notes`, after its build opened elsewhere, he types `/lem new gift-note` and answers `here`, and Lem records that answer for `gift-note` (today it refuses `owner-word-other-task`).
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_owner_word.py` in `tests/unit/owner/test_owner_word.py`
5. `brainstorm = "codex/gpt-6.3-astra:high"` under `[seats]` is a setting Lem reads, as the same line under `planner` is: `lem seat show export-notes brainstorm` prints `codex/gpt-6.3-astra:high`, where today Lem refuses it with "it must be claude".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/test_load.py` in `tests/unit/settings/test_load.py`
6. On a Codex brainstorm seat, the owner's "Brainstorm first" opens a companion that runs Codex on that seat's model and effort; his pick there is recorded, the companion closes, and the interview takes the pick as a direction and does not ask what it answers.
   1. The seat is `codex/gpt-6.3-astra:high`; he picks "Brainstorm first".
   2. The companion runs `codex` with the model `gpt-6.3-astra` and the effort `high`.
   3. He picks "a column after the notes" there.
   4. The companion closes; `directions.md` holds his pick.
   5. The interview asks nothing on where the note goes.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_codex_lead.py tests/unit/owner/test_owner_word.py` in `tests/unit/sessions/test_codex_lead.py` `tests/unit/owner/test_owner_word.py`
7. A brainstorm seat whose agent cannot start takes the fallback the settings name, of either family; with no fallback the task blocks with the line of why, as today: a Codex seat with no Codex login opens the companion on `claude/opus:high`, and with fallback off it blocks.
   ```mermaid
   flowchart TD
     A["The owner picks Brainstorm first"] --> B{"The seat's agent starts?"}
     B -->|"yes"| C["The companion runs on the seat"]
     B -->|"no"| D{"A fallback is set?"}
     D -->|"yes"| E["The companion runs on the fallback"]
     D -->|"no"| F["The task blocks, with the line of why"]
   ```
   - no test: a stage text, `skills/lem/stages/brainstorm.md` step 3, which `AGENTS.md` gives a real task to test; the fallback of either family is the seat rule that criterion 5's test reads
8. After the owner's yes in his own Codex thread, the build opens in a session of its own with the brainstorm's pick in its directions, and his thread stays open under its own name: thread `019b2c4e` keeps its name, and the lead of `export-notes` reads "a column after the notes" in `directions.md`.
   - no test: the hand-over and the lead's read of `directions.md` are steps of the stage texts (`prompts/session.md`, "A change of phase"; `stages/brainstorm.md`, step 5), which `AGENTS.md` gives a real task to test; that his thread holds the task no more is criterion 4's test
9. Claude Code with the default seats keeps today's paths: `here` in a Claude Code session, the brainstorm on `claude/fable:high`, and on his "Interview" no companion opens.
   - no test: the change keeps behavior; the suite holds it

## The story

Today:

1. In Codex thread `019b2c4e`, with no Claude Code on the Mac, the owner types `/lem new export-notes`.
2. He answers `here`.
3. `lem session open export-notes --why here` reads only `CLAUDE_CODE_SESSION_ID`, refuses with
   `no-claude-session`, and the shape opens in a new session.
4. With `brainstorm = "codex/gpt-6.3-astra:high"` in `[seats]`, every `lem` command refuses the
   settings: "it must be claude".

After:

1. The same thread, the same `here`.
2. The open reads `CODEX_THREAD_ID`, finds the thread's one root CLI rollout, and writes a line of
   `sessions.jsonl` with `agent: codex` and the here open act of this agterm pane.
   `lem session list export-notes` names the thread and the agent.
3. He picks "Brainstorm first". A companion opens Codex with the line `lem seat show export-notes
   brainstorm` prints: `codex --no-daemon --model gpt-6.3-astra -c model_reasoning_effort=high`.
4. He picks a way there, as a sentence typed in the companion. The companion closes. His pick is a
   line of `directions.md`.
5. He types "Yes" to the criteria in `019b2c4e`. The build opens in a session of its own; his
   thread keeps its name, and holds `export-notes` no more.

The one failure: a thread that Lem cannot verify (a child thread, a thread of Codex's shared
daemon, a thread with no rollout of its own) gets one line of why at step 2, and the task opens in
a session of its own with `--why new`.

## How it works

Which session's typed words prove his word for a task, after the change:

```mermaid
flowchart TD
  A["A command proves the owner's word with --typed"] --> B{"What does this session hold?"}
  B -->|"the task, by its launch line, its mark, LEM_TASK, or a here line its open still carries"| C["His sentence after Lem's ask proves it"]
  B -->|"the task, by a brainstorm brief only"| D{"Does the act need the task's own session?"}
  D -->|"no: the brainstorm's pick, a way he refused"| C
  D -->|"an answer to an ask"| S{"Did this session send the ask?"}
  S -->|"yes: its own ways page"| C
  S -->|"no: a question the task's session put"| E
  D -->|"yes: the criteria, an interview decision"| E["Refused: only the task's session proves it"]
  B -->|"another task"| F["Refused: another task"]
  B -->|"no task"| G{"Does the act need the task's own session?"}
  G -->|"yes"| E
  G -->|"no"| H["As today: the moment, or his standing word for a merge"]
```

## Rules and their places

- **A session holds a task, for the proof of the owner's typed word, by `LEM_TASK`, by Lem's launch
  line or start mark in its transcript, or by a line of `sessions.jsonl` while the task's carrier
  open names that line's agterm session and the line is not older than that open; a brainstorm's
  companion holds the task of its brief for the brainstorm's pick, the ways he refused and an
  answer to an ask that the companion itself sent, and for no other act.** The search: `held`, `holds`
  and `recorded` in `src/lem/app/owner/`; `LAUNCH`, `launched` and `holder` in `src/lem/adapters/`;
  one layer up, `word_typed.standing_word`, its caller `word_typed.searched` and the callers of
  that, `typed_word` and `src/lem/cli/criteria/change.py`; one layer down, `placed.held` in
  `src/lem/model/owner/placed.py`. A here line holds its task only when its moment is not before
  the carrier open's, the rule by which the Inbox's `addons/inbox/live.py:session_of` picks the
  line a reply reaches (question 2 of the plan talk). In a session that holds the task by a
  brainstorm's brief only, an answer to a question of an ask proves only when the ask's receipt
  names this session as its sender, and the criteria's act and a decision marked
  `--task-session` are refused (question 3, the personas' pick). Its places, all task 1:
  - `src/lem/app/owner/word_typed.py`: `standing_word`, `recorded`, `names`, `elsewhere`;
  - `src/lem/app/owner/word.py` (`Act`, `held`), `src/lem/app/owner/asked.py` (`criteria`,
    `question`), `src/lem/cli/decisions/log.py` (`logged_of`), `src/lem/model/decisions/log.py`
    (`Logged`) and `src/lem/app/decisions/owner_word.py` (`act_of`): the acts that need the
    task's own session, as the here branch marks them;
  - `src/lem/model/owner/placed.py`: `held`, and the kind of each name (a launch or mark, or a
    brief);
  - `src/lem/adapters/claude_placed.py` and `src/lem/adapters/codex_talk.py`: `launched`;
  - `src/lem/adapters/claude_transcript.py`: `BRAINSTORM` and `holder`;
  - `src/lem/model/asks/kept.py` (`sent_by`) and `src/lem/records/asks.py` (`Sender`), read only:
    the sender of an ask, which the companion's answer is checked against;
  - `skills/lem/SKILL.md`, "His word carries its proof": a sentence that a brainstorm's companion
    proves the pick and its ways' answers, never the criteria.
- **A here shape's session is one agent's session in one agterm pane: the here open names it, and
  the hooks, the proof, the Inbox and `lem session list` find the same one.** The search:
  `carrier`, `session_of`, `framed`, `Pane`, `talk_of` in `src/lem/`. Its places: `src/lem/app/
  sessions/opening_here.py` (`talk_of`, `unshared`, `put_on_record`),
  `src/lem/adapters/codex_start.py` (`nearest_codex`, `subcommand`), `src/lem/hooks/here.py`
  (`Pane.holds`), `src/lem/hooks/session.py` (`framed`), `src/lem/app/sessions/log.py`
  (`carrier`, `same`) (task 1, as the here branch made them); a new function of
  `src/lem/app/sessions/` that picks the line a reply reaches, `src/lem/addons/inbox/live.py`
  (`session_of`, which calls it) and `src/lem/app/sessions/listing.py` (`entry`, `Listed`)
  (task 2).
- **The brainstorm's seat, and the fallback that stands in for it, may name Claude Code or Codex;
  Lem's default stays `claude/fable:high`, with the fallback `claude/opus:high`.** The search, as
  the brainstorm branch's plan ran it (`BRAINSTORM_WHY`, `CLAUDE`, `seats.brainstorm`), and once
  more on the merge. Its places: `src/lem/settings/seats.py`, `src/lem/app/sessions/seats.py`,
  `src/lem/app/sessions/seating.py` (`seat_of`, `parsed`), `src/lem/adapters/codex_launch.py`
  (`line`, `words`), `src/lem/settings/shared.py`, `src/lem/app/init/template.py`,
  `src/lem/cli/seat/show.py`, `src/lem/cli/doctor/seat_needs.py` (`needs_of`: a Codex fallback of
  a counted brainstorm needs Codex's command rule as a Codex brainstorm seat does, question 12),
  `src/lem/cli/doctor/active.py` (`codex_parts`) (task 1); `skills/lem/stages/brainstorm.md`,
  `skills/lem/harness/claude-code/brainstorm.md`, `skills/lem/harness/codex.md` (task 1, and task 3
  for steps 1 and 3 of the stage); `skills/lem/stages/interview.md`, step 2 (read by task 3: it
  sends "Brainstorm first" to the stage and changes no word); `docs/codex.md`, `docs/install.md`,
  `docs/settings.md` (its row of `seats.brainstorm` and its row "No brainstorm"), `docs/flow.md`
  ("The brainstorm": the no-start line, and that his pick on the ways page also needs one typed
  sentence in the companion) (task 5).
- **A brainstorm that no seat can start stops for the owner's word: the line of why and two
  answers, each a decision of the record.** The search: `no brainstorm ran`, `No start`, `No
  brainstorm` in `skills/` and `docs/`. Its places: `skills/lem/stages/brainstorm.md`, steps 1
  and 3, and the row `blocked` of `skills/lem/SKILL.md` (task 3); `docs/settings.md` and `docs/flow.md` (task 5).

## Tasks

1. **The two branches, merged and joined.** Serves criteria 1 to 6, 8 and 9. Tests first, for the
   join only: the branches bring their own tests, and one red test (below) tells the builder what
   the join must make.
   - **The merges are the lead's, before the tester's run 1** (the owner's direction "Merge both
     branches", which names the lead; a builder never merges, rule 5 of `agents/lem-builder.md`).
     The lead merges `fix/codex-here-interview` (`c19d5394c`), then `fix/codex-brainstorm-seat`
     (`a04a48bc0`), into `fix/codex-shapes-here-and-brainstorms`, with merge commits. `git
     merge-tree` gives one conflict, the import block at the top of
     `tests/unit/owner/test_owner_word.py`: the here branch adds `act_of as decision_act` and
     `asked as asks`, the brainstorm branch adds `ANY_TIME`, from the same module. The lead keeps
     the three imports, as one `from lem.app.decisions.owner_word import ANY_TIME, act_of as
     decision_act` line and the `asks` line, and changes nothing else. `src/lem/app/owner/
     word_typed.py` merges with no conflict. The lead then runs the unit level of
     `tests/unit/owner/` and `tests/unit/sessions/` on the merged commit and writes the result in
     `report.md`. So the tester's run 1 and every builder start on the merged code, and the red
     test below fails on it.
   - The join: both branches together let a sentence typed in a brainstorm's companion prove the
     owner's yes to the criteria, since the companion now holds the task of its brief and
     `Act.held` asks only that the session hold the act's task (the grilling, `grilling/2.md`,
     `word_typed.py:113-121`). A name that a brainstorm's brief gives (`claude_transcript.BRAINSTORM`)
     holds its task for three acts only: the brainstorm's pick and the ways he refused, as the
     brainstorm branch made them, and his answer to a question of an ask that this same session
     sent, which `asked.question` marks `held`. The ask's receipt names the session that put it
     (`records/asks.py:Sender`, written by `lem ask put` from `identity.current`), and
     `model/asks/kept.py:sent_by` compares it with the session that runs the command: the companion
     takes his typed pick on its own ways page with `lem ask took SLUG --typed ... --question
     ASK/N` (`harness/codex.md`, "run-in-background"; `claude-code/ask-owner.md`, "His answer"),
     which closes the page, then logs the pick. An answer to a question the task's session put
     (the interview's), his yes or No to the criteria (the act of `asked.criteria`, and of `lem
     criteria approve` and `lem criteria change`) and a decision logged with `--task-session` are
     refused there, with `owner-word-no-task`'s fix (the task's session, `--reply ID`, `--source
     page`). This is the personas' pick on question 3 of the plan talk (four of four votes): a
     companion the owner resumes after it closed answers no question of the interview. The name keeps its kind from the adapter to
     `placed.held`; no record keeps it.
   - **A here line holds its task only from the carrier open's moment** (plan talk, question 2).
     `word_typed.names` counts a line of `sessions.jsonl` with the session's id and the carrier's
     agterm session only when the line's `at` is not before the carrier open's `at`. The here open
     writes its line and its act at one moment (`opening_here.put_on_record`), and a hook's line
     of a later start in that pane comes after it, so the shape's own thread keeps the task. A
     thread A whose open stopped between its line and its act, before a thread B in the same agterm
     session opened the task, holds nothing: its line is older than B's open. The Inbox picks the
     thread a reply reaches by the same moment (`addons/inbox/live.py:session_of`, `line.at >=
     since`), so the proof and the Inbox agree on which thread is the shape's.
   - `lem doctor`: when the brainstorm counts (`seat_needs.counts`) and `seats.fallback` names
     Codex, Codex's command rule is a need, as for a Codex brainstorm seat: a Codex companion that
     stands in runs `lem decisions log` and `lem ask took` as the seat's own does (plan talk,
     question 12). The failure it prevents: with the Claude seat failed and no rule, the Codex
     companion's `lem` calls wait for an approval or are refused, and his pick is never logged.
   - The two plan files the branches bring, `docs/plans/2026-12-17-codex-here-interview.md` and
     `docs/plans/2026-12-17-codex-brainstorm-seat.md`, each get a status line under the title:
     their tasks were dropped, and this plan built their code (task 3 of the first, its live check,
     goes to task 4 here).
   - Red first: a Codex companion and a Claude Code one, each whose first prompt names
     `brainstorm-brief.md` of task T: a "Yes" typed there after the criteria's ask is refused for
     the criteria of T; his typed pick still proves "the brainstorm's pick" of T, and his answer
     to the ways page's question, which the companion sent, taken with `lem ask took --typed`; his
     words typed there after a question of the interview, which T's own session sent, are refused
     as the answer to that question. And the reviewer's input of
     question 2: thread A's line and no act, then thread B's here open in the same agterm session;
     a "Yes" typed in A after the criteria's ask is refused, and the one typed in B approves.
   - Then the merged branches' tests, in the files each branch changed, and the gates; a test
     that went red in the merge is repaired by its rule, never by a weaker assertion.
   - Files: the files of both branches' diffs; `src/lem/app/owner/word_typed.py`,
     `src/lem/model/owner/placed.py`, `src/lem/adapters/claude_placed.py`,
     `src/lem/adapters/codex_talk.py`; `tests/unit/owner/test_owner_word.py`.
2. **`lem session list` names the agent and its own id.** Serves criterion 1, step 3. Tests first:
   the two keys and their values can be named before the code.
   - `src/lem/app/sessions/listing.py`, `Listed`: two new keys beside the old ones, `harness`
     (`claude` or `codex`) and `agent_session` (the Claude Code session id or the Codex thread
     id), from the line that the Inbox's reply reaches: the newest line of the task's
     `sessions.jsonl` that is no `fork`, whose `at` is not before the carrier open's and whose
     `task` is the task's; both null when the task has no such line. So the list names the thread
     his Inbox reply goes to, also after a fork (plan talk, question 11). That rule is one
     function in `src/lem/app/sessions/` (beside `log.carrier`), which returns the line;
     `addons/inbox/live.py:session_of` calls it in place of its inline selector and keeps its own
     checks (a live, answered session) and its `identity.named` string, and `listing.py` calls it.
     No second copy of the rule: `app` may not import `addons` (`pyproject.toml`,
     import-linter's layers), so the rule moves down, and `live.py` changes (the gate's pick on
     question 11). The key
     `agent` stays the bool it is (whether an agent runs in the pane), since the board and the
     session's own check read it.
   - A test: a here open from a Codex thread lists `harness: codex` and the thread's id; a session
     that Lem launched on Claude Code lists `harness: claude`; a newer `fork` line of the same pane
     leaves the list on the thread the Inbox's reply reaches.
   - Files: `src/lem/app/sessions/listing.py`, the new function's module in
     `src/lem/app/sessions/`, `src/lem/addons/inbox/live.py`, a test of `tests/unit/sessions/`
     (and the Inbox's own test of `session_of`, which must stay green with no change of its
     assertions).
3. **A brainstorm that no seat can start stops the task for the owner's word.** Serves criterion 7.
   No test: a stage text (`AGENTS.md`, "Checks").
   - `skills/lem/stages/brainstorm.md`, step 3, "No start" (`null` fallback, or the fallback failed
     too): close what is left of the companion, log `lem decisions log SLUG --by lem --what "the
     brainstorm's seat" --chose "no brainstorm ran" --why "WHY"`, as today; then, in place of "The
     interview goes on here", ask one question through `ask-owner`, a choice of two options in
     one `:::question` block: "No brainstorm can run for SLUG: WHY. Brainstorm again, or the
     interview with no brainstorm?", with the options `brainstorm again` and `continue the
     interview without a brainstorm` (the plain words that all four voters of question 4 asked
     for, in place of a label that names a seat). A choice is a page (`model/asks/kind.py:kind_of`), which in a talk goes to the
     task's thread in his Inbox at once and shows over this session (`model/asks/place.py`), so
     `ask-owner` marks the session as waiting. The two labels are the decisions' own `--chose`
     words, so that his pick of an option on that page proves the decision with `--reply ID`
     (`SKILL.md`, "His word carries its proof": with `--reply`, a decision's `--chose` is the
     option he picked, as its label says; `word_reply.choice`; the gate's pick on question 10, its
     words corrected by the brief check of question 4's panel: a choice is a page, not a line that
     moves). The task waits for his answer, the last text of the turn. Each answer is a decision of the record, so that a session after a
     compaction reads where it stands from `lem decisions list SLUG` alone (plan talk, question
     10), proved by `--typed "SENTENCE"` for his words typed here or `--reply ID` for his Inbox
     reply:
     - "brainstorm again": `lem decisions log SLUG --by owner --what "the brainstorm's seat"
       --chose "brainstorm again" --words "HIS WORDS" --why "his answer to the line that no
       brainstorm can run"` with its proof, then step 2 (he fixed the login, or set a fallback);
     - "continue the interview without a brainstorm": `lem decisions log SLUG --by owner --what
       "the brainstorm's pick" --chose "continue the interview without a brainstorm" --words "HIS
       WORDS" --why "no seat could start: WHY"` with its proof, then step 6. Step 5 reads
       `brainstorm.md` only when it is there, and takes this pick as it takes "no pick": no line of
       `directions.md`; step 6 goes on at the interview's questions.
   - `skills/lem/SKILL.md`, the row `blocked` of the holds: "a seat that failed with no fallback"
     names its one case left out, a task that waits for the owner already, whose hold stays, as
     `app/sessions/seats.py:with_failure` keeps it; a brainstorm that no seat can start is that
     case, and its stop is the question above (the gate's note on question 4, the personas' pick
     A).
   - Step 1's list, read in this order after the decisions on "the brainstorm's pick": the newest
     decision whose `what` is "the brainstorm's seat" decides. "no brainstorm ran": ask the line
     again. "brainstorm again": step 2, where a companion that still runs is taken as it is (the
     paragraph under step 1), so no second line or companion interrupts one that runs. The line
     "no brainstorm ran" goes no more to step 6.
   - The same step: "a Claude seat may stand in" becomes "a seat of either agent", as task 1's
     seat rule makes it (if the brainstorm branch did not write it already).
4. **A live check of both paths, in a throwaway repository.** Serves criteria 1, 2, 3, 4, 6, 7, 8
   and 9. No tests: it runs the real programs once and writes what it saw into `live-check.md` in
   the task directory. A builder, after tasks 1 to 3, in a throwaway repository under the system's
   temporary folder, set up with `lem init`, whose own `.lem/settings.local.toml` names `session =
   "codex/gpt-6.3-astra:high"` (a Mac with no Claude Code needs it, `docs/codex.md`, "How each job
   runs") and `brainstorm = "codex/gpt-6.3-astra:high"`. It writes no file of this repository's
   settings and none of the owner's.
   - **Which Lem and which agent ran** (plan talk, question 9, and the gate's pick on it). The
     worktree's app is first on the `PATH` of each session and companion the check starts, and
     `claude` is on none of them, by the means `AGENTS.md` gives for a clone: `.venv/bin` first
     for its own shell, and for Codex the throwaway repository's own `.codex/config.toml` with
     `shell_environment_policy.set` naming that `PATH` and a `ZDOTDIR` whose `.zprofile` puts the
     worktree's `.venv/bin` first and leaves out the folder that holds `claude`, since a login
     shell and Codex's `zsh -lc` put `/opt/homebrew/bin` first again. Codex reads that file only in
     a folder the owner trusts: that trust is his step, and a step that needs it while he did not
     give it is "not verified live". In each session and companion, the first commands it runs are
     `lem version` and `command -v claude`; `live-check.md` keeps the `root` and `commit` of the
     first and the empty result of the second (criterion 1, step 1). A step whose Lem is not the
     worktree's, or that finds `claude`, is "not verified live". `agtermctl tree --json` shows each
     pane's `foreground` beside it.
   - **The Codex path, as one task, through the stage's own steps** (plan talk, questions 6 and
     7). In Codex thread A (`codex --no-daemon`) in a scratch agterm session it starts, the builder
     types the owner's lines with `agtermctl session type`: `/lem new export-notes`, then `here`.
     `lem session list export-notes` names A's thread and `codex` (criterion 1). Then "Brainstorm
     first": the companion's pane status line shows `gpt-6.3-astra` and `high`; the builder types
     a pick in the companion; `lem decisions list` holds "the brainstorm's pick", the ways page's
     question is answered, the companion is gone from the tree, `directions.md` holds the line
     "The brainstorm's pick: ...", and the next interview question A puts names no choice the pick
     answered (criterion 6). The gate's pick on question 7 sets the form of the next three checks
     from the code:
     - an interview question of A that is in the Inbox (a page of the interview, which goes to the
       task's thread): the builder answers it there, and `live-check.md` keeps the line the
       Inbox's mail put into A's pane (`agtermctl session text`), not only `lem ask show`
       (criterion 1, step 4);
     - then the criteria's ask in A. While it waits, each refusal is read from its refusal's
       `code` and `why`, never from an argument error: the approval in the form
       `src/lem/cli/criteria/approve.py` takes (`--file` of the criteria, or `--question` with the
       ask's key, with `--typed "Yes."`), run in a second Codex thread B after the "Yes" typed
       there, is refused as another session's word; so is the same command from a subagent of A;
       and the same approval with `--reply ID` of the owner's reply in the Inbox thread of a
       second task, `gift-note`, after `gift-note`'s question reached the Inbox, is refused as
       another task's reply. Then the "Yes" typed in A, with the same command in A, approves
       (criterion 3);
   - **A thread Lem cannot verify, through the stage** (question 7): two threads, each through
     `skills/lem/stages/new.md` step 4 (`lem session talk` first, then the open): a thread with no
     root rollout of its own (a child thread, or a thread of `codex exec`, which
     `codex_talk.own_transcript` refuses), whose refusal is criterion 2's missing rollout; and a
     thread of the shared daemon (`codex` with no `--no-daemon`), which `opening_here.unshared`
     refuses with `codex-daemon`. Each gives the line of why and the open `--why new`, and
     `live-check.md` keeps which command refused and its `code` (criterion 2).
   - **The seat that fails**: with the seat on an unknown model, the start read finds the error and
     the fallback `claude/opus:high` stands in where Claude Code runs; with `fallback = false`, the
     session in A shows the page of task 3 and waits, and the builder's answer "continue the interview without a brainstorm" logs the
     decision and the interview goes on (criterion 7).
   - **The hand-over** (question 8): after the approval, the session in A writes its
     `handoff.md` and runs `lem session next export-notes`, as `prompts/session.md`, "A change of
     phase", says; the builder never moves the status or writes the hand-over itself. The build's
     session opens, its lead reads the pick in `directions.md`, A keeps its name in `agtermctl tree
     --json` and stays open, and `here/A_SESSION` is gone from Lem's home. From A, `/lem new
     gift-note` with `new` logs `--by owner --typed` with no `owner-word-other-task` (criteria 4
     and 8).
   - **The Claude Code path** (question 6): a here shape in a Claude Code session with the default
     seats, once with "Brainstorm first", whose companion shows `fable` and `high` and closes
     after a pick, and once with "Interview", which opens no companion; the same approval and
     hand-over (criterion 9).
   - Then it drops each throwaway task through `lem`, closes each session it started, checks that
     no file of `here/` in Lem's home names a session it started, and removes the repository, so
     that nothing it made stays. When agterm, Codex, the Inbox or a login refuses a step,
     `live-check.md` names the step and its words, and the lead logs that the step was not verified
     live.
5. **The guides say how a here shape and a Codex brainstorm run.** The documentation task, the
   writer's. After the merge, read each of these against the code and correct what is false:
   `docs/codex.md` (line 10, "Only the optional brainstorm needs Claude Code"; the table's row for
   the brainstorm; the step `codex --no-daemon` for a here shape, and what the developer sees
   when the open refuses), `docs/install.md` (its sentence on a Codex-only install),
   `docs/settings.md` (the rows of `seats.brainstorm` and of the fallback, and its row "No
   brainstorm", which says today that the interview continues), and `docs/flow.md`, "The
   brainstorm" (what the developer sees when no seat can start: the one page and its two options
   of task 3; and that a pick on the ways page in the Inbox also needs one sentence typed in the
   companion, as `skills/lem-brainstorm/SKILL.md`, "Lem's calls", says) (plan talk, question 12).

## Decisions of the plan

- **The build starts from the two branches, merged with their history.** The owner's direction
  ("Merge both branches"). Their plans were talked through and their code reviewed by their own
  builders; this plan takes their decisions as they stand, and the talk reads them as claims.
- **The criterion 4 example passes on the base for a `here` answer.** On the base, a second
  `here` writes its line before the `--typed` log, so the old thread holds `gift-note` too and the
  log proves (`grilling/2.md`, `skills/lem/stages/new.md:160-169`). The criterion's rule still
  fails on the base for his `new` answer for `gift-note` from that thread, which the here branch's
  test holds (`owner-word-other-task` before, a proof after). The tester proves criterion 4 with
  that case; the criterion's words stay.
- **His words typed during a here shape take no rule of their own after it.** Once the shape lets
  his session go, it holds no task, and a merge there takes his standing word from any sentence he
  typed in it before, as in any session of his that holds no task (the owner's rule, `SKILL.md`,
  "His word carries its proof"). The four: the failure is a merge of another task proved by a
  sentence he typed about the shaped task; the input is a merge sentence typed during a shape;
  it is not realistic, since a shape asks no merge; left out, nothing breaks that today's rule
  does not already allow (`grilling/2.md`, `word_typed.py:68-77`). Unpriced, so not built.
- **"The task blocks with the line of why" is a stop for his word, not a `blocked` hold.** The
  brainstorm runs only with him at the Mac, during the interview's own hold; task 3 stops the task
  with the line of why and waits for his "brainstorm again" or "continue the interview without a brainstorm". A `blocked` hold would need a
  seat failure for the role `brainstorm`, which the record's `StandIn.seat` does not take and the
  release before refuses (`src/lem/records/work.py:89-112`), and `lem seat again` reads only
  stand-ins (`seats_again.waiting_seats`). The stop gives him the same: the why, and the way on.
  Today's step goes on to the interview with one line (`brainstorm.md:62-67`); the change reaches
  Claude Code too, which criterion 7 asks ("with fallback off it blocks", any agent).
- **Criterion 9 keeps today's paths but criterion 4's rule.** Criterion 4 names Claude Code, and the
  owner's answer "Only during the shape" named both agents; criterion 9's paths (the here open,
  the brainstorm on `claude/fable:high`, no companion on "Interview") do not change.
- **A Mac with no Claude Code names a Codex `session` seat.** The build's session opens on
  `seats.session`, Claude Code by default (`opening.launch_line`); `docs/codex.md` already says
  to set each job to Codex. Lem picks no agent by itself ("No silent default"), and the live
  check sets the seat.
- **A thread of Codex's shared daemon takes no here shape.** Its commands carry the agterm ids of
  the pane that started the daemon, and the mailbox recipe refuses it, so his Inbox reply would
  never reach it (`src/lem/adapters/codex_launch.py:5-8`). The here branch refuses it with
  `codex-daemon` and the fix `--why new`: criterion 2's failure.
- **His pick on the ways page alone still needs a sentence typed in the companion**, on both
  agents, as `skills/lem-brainstorm/SKILL.md` says today; no criterion asks for an Inbox-only pick.

## What it will not verify

- The live check types the owner's words itself, in sessions it started: it shows the path, not a
  person at the keyboard.
- A Codex login that fails: the live check makes the start fail with an unknown model, a `model`
  error, and reads the same start read.
- The board's signs of work for a second task shaped in the same thread: the harness's map gives a
  transcript to the first task whose line names it (`harness_codex.by_task`), so the second shape
  shows no turns on the board. Out of the criteria.

## Plan talk

Who argued the plan:

- The reviewer: Codex, `gpt-6.3-astra` at `high` (its pane's status line: "GPT 6.3 Astra high"), the
  seat `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml`. It sat alone; no stand-in.
- The defender: Claude Code, Opus 5.5 at `high` (its pane's status line). Two families.

The reviewer's say-back agreed with the criteria and with the code of the base, so there is no
question 1. Six turns; the list closed with eleven questions.

The list, as the reviewer gave it:

2. **An old thread proves the criteria of a shape another thread carries** (task 1,
   `word_typed.names`). Repaired (`2204dbc7c`): a line holds from the carrier open's moment only.
   The reviewer held it twice: (a) A's line and B's open can carry the same second
   (`kernel/clock.py:now` drops fractions; `cli/session/open.py:taken_here` reads the clock before
   the lock); (b) a fresh chat B in A's pane after A ended leaves both A and B able to prove, while
   `addons/inbox/live.py:session_of` picks B alone. The defender: (a) needs a crash between two
   writes and a second agent start inside one second; (b) both threads carry the same open, as the
   here branch made it on purpose (`hooks/here.py` docstring). **Design choice**, open, to
   `stages/plan.md` step 5.
3. **The join refuses the ways page's answer in the companion** (task 1, the join). Repaired
   (`2204dbc7c`): in a companion that holds the task by its brief only, the criteria and a
   `--task-session` decision are refused, an ask's answer proves. The reviewer held it twice: a
   companion the owner resumes after it closed can answer an ordinary interview question, and the
   brief shows neither which question he answered nor that the companion asked it
   (`asked.question`, `took_typed.took`, `answering.answered_one`). The defender: criterion 3
   refuses the criteria only, which stay refused. **Design choice**, open, to step 5. The diagram
   of "How it works" follows its pick.
4. **No `blocked` hold when no brainstorm seat can start** (task 3). Refuted twice by the
   defender: no writer of a `blocked` hold takes the brainstorm (`cli/seat/failed.py`, `Role`;
   `records/work.py:StandIn.seat`, which the release before refuses for "brainstorm"), and
   `app/sessions/seats.py:with_failure` keeps an existing owner hold, the interview's. The
   reviewer: `with_failure` still notes `hold="blocked"` in the journal and keeps the failed seat,
   which `lem seat again` reads; task 3's decision leaves `lem seat again` with `no-seat-block`
   (`docs/rulings/history.md:139`). **Design choice**, open, to step 5; what the owner sees is
   the personas'.
5. **Who merges, and when the tester sees the merged code** (task 1). Repaired (`2204dbc7c`): the
   lead merges both branches before the tester's run 1, the one conflict an import union; the join
   is a builder's. Closed, at the cause. Settled by the two, not checked by the review.
6. **The live check does not follow the pick through the stage** (task 4). Repaired
   (`2204dbc7c`). Closed, at the cause. Settled by the two, not checked by the review.
7. **The live check's approval and Inbox steps** (task 4). Repaired (`2204dbc7c`); held: the
   command `lem criteria approve export-notes --typed "Yes."` fails `cli/criteria/approve.py:wrong`;
   the criteria's ask has no Inbox receipt until a move (`model/asks/placed.py:criteria_kept`), so a
   reply is refused before its thread is read; a daemon thread with a readable rollout fails
   `unshared`, not the missing-rollout refusal of criterion 2. The defender has no refutation.
   **Design choice**, open, to step 5.
8. **The hand-over and the here file in the live check** (task 4). Repaired (`2204dbc7c`). Closed,
   at the cause. Settled by the two, not checked by the review.
9. **Which Lem and which agent ran in the live check** (task 4). Repaired (`2204dbc7c`); held:
   foregrounds do not show `claude` absent from the `PATH` (criterion 1, step 1), and `AGENTS.md`
   also names the `ZDOTDIR` `.zprofile` and the folder's trust. No refutation. **Design choice**,
   open, to step 5.
10. **What a compaction reads after the no-start line** (task 3). Repaired (`2204dbc7c`): both
    answers are decisions. Held: after a move to the Inbox, his "interview" pick has no typed
    sentence, and `word_reply.choice` refuses "no pick: no seat could start" for that label. The
    defender: the stage runs with him at the Mac, and today's step 4.3 is `--typed` only; the
    reviewer: "with him" is the task's mode (`model/asks/place.py:talk_on`), and a move takes the
    line (`model/asks/moved.py:of_asks`). **Design choice**, open, to step 5.
11. **Places the rules missed; which thread the list names** (rules, task 2). Repaired
    (`2204dbc7c`); held: import-linter keeps `app` from importing `addons`, and the plan marks
    `addons/inbox/live.py` read only, so task 2 cannot share its selector. No refutation. **Design
    choice**, open, to step 5.
12. **Seat places, the doctor's need for a Codex fallback, the docs rows** (rules, tasks 1, 3, 5).
    Repaired (`2204dbc7c`). Closed, at the cause. Settled by the two, not checked by the review.

Mechanisms a repair added, each at the cause by the reviewer's word: the moment rule of
`word_typed.names` (question 2), on the here branch's decision that a line holds while the carrier
open names its agterm session; the narrower join (question 3), on the join, the planner's choice;
the doctor's need for Codex's command rule with a Codex fallback (question 12), on the brainstorm
branch's ladder pick on its question 6.

Raised, not argued: task 4 gives a builder a throwaway repository outside the task's worktree,
against rule 1 of `agents/lem-builder.md` (work only in the worktree the brief names).

No addition was refused as unpriced.

What changed in the plan, by task (`2204dbc7c`): the rules and their places (two new rules, the
places of questions 11 and 12); task 1 (the lead's merges before the tester, the narrower join, the
moment rule, the doctor's fallback need, the red cases of questions 2 and 3); task 2 (the line the
Inbox picks, the fork case); task 3 (both answers are decisions, step 1 reads them); task 4 (rewritten:
the stage's own steps, the Inbox mail in A's pane, the refusals against one waiting ask, the
hand-over, both Claude paths, which Lem ran); task 5 (the "No brainstorm" row and the typed
sentence beside the Inbox pick).

The ladder after the talk (`stages/plan.md`, step 5), each pick taken at once and written above:

- Question 2: the gate, `cheap`: kept (decision 14).
- Question 3: the gate held it; the personas, four of four votes in two families, picked C, an
  answer only to an ask the companion sent itself (decision 15; commit `e8bf19958`).
- Question 4: the gate held it; the personas, four of four votes, picked A, the kept stop, with the
  second option relabeled "continue the interview without a brainstorm" and `SKILL.md`'s
  `blocked` row named in task 3 (decision 16; commit `e8bf19958`).
- Question 7: the gate, `checkable`: task 4 corrected from the code (decision 12; `a7bebb43d`).
- Question 9: the gate, `checkable`: task 4 corrected from criterion 1 and `AGENTS.md` (decision
  13; `a7bebb43d`).
- Question 10: the gate, `checkable`: the no-start question's labels are the decisions' `--chose`
  words, provable by `--typed` or `--reply` (decision 11; `a7bebb43d`), and the question is a page
  of two options, not a line (`909963cdd`, from a brief check of the panel).
- Question 11: the gate, `checkable`: the reply's line selector moves into `app/sessions/`, and
  `addons/inbox/live.py` and `listing.py` call it (decision 10; `a7bebb43d`).

No pick changed the rule of an approved criterion; no breaker.
