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
2. A Codex thread that Lem cannot verify takes the shape to a session of its own, with one line of why: thread `019b2c4e` with no rollout file of its own gets "the task opens in a session of its own" and the reason, and `export-notes` opens with `--why new`.
3. Only the owner's own words in the shape's own thread prove his word for that task: an agent's words, or his reply in another task's thread, approve no criteria.
   1. The criteria of `export-notes` wait in thread `019b2c4e`.
   2. A subagent of that thread writes "Yes": Lem refuses it as his yes.
   3. His "Yes" in the Inbox thread of `gift-note` is refused for `export-notes`.
   4. His "Yes" typed in thread `019b2c4e` approves them.
4. After a here shape ends, the owner's own session holds the task no more, in Claude Code and in Codex: in the session where he shaped `export-notes`, after its build opened elsewhere, he types `/lem new gift-note` and answers `here`, and Lem records that answer for `gift-note` (today it refuses `owner-word-other-task`).
5. `brainstorm = "codex/gpt-6.3-astra:high"` under `[seats]` is a setting Lem reads, as the same line under `planner` is: `lem seat show export-notes brainstorm` prints `codex/gpt-6.3-astra:high`, where today Lem refuses it with "it must be claude".
6. On a Codex brainstorm seat, the owner's "Brainstorm first" opens a companion that runs Codex on that seat's model and effort; his pick there is recorded, the companion closes, and the interview takes the pick as a direction and does not ask what it answers.
   1. The seat is `codex/gpt-6.3-astra:high`; he picks "Brainstorm first".
   2. The companion runs `codex` with the model `gpt-6.3-astra` and the effort `high`.
   3. He picks "a column after the notes" there.
   4. The companion closes; `directions.md` holds his pick.
   5. The interview asks nothing on where the note goes.
7. A brainstorm seat whose agent cannot start takes the fallback the settings name, of either family; with no fallback the task blocks with the line of why, as today: a Codex seat with no Codex login opens the companion on `claude/opus:high`, and with fallback off it blocks.
   ```mermaid
   flowchart TD
     A["The owner picks Brainstorm first"] --> B{"The seat's agent starts?"}
     B -->|"yes"| C["The companion runs on the seat"]
     B -->|"no"| D{"A fallback is set?"}
     D -->|"yes"| E["The companion runs on the fallback"]
     D -->|"no"| F["The task blocks, with the line of why"]
   ```
8. After the owner's yes in his own Codex thread, the build opens in a session of its own with the brainstorm's pick in its directions, and his thread stays open under its own name: thread `019b2c4e` keeps its name, and the lead of `export-notes` reads "a column after the notes" in `directions.md`.
9. Claude Code with the default seats keeps today's paths: `here` in a Claude Code session, the brainstorm on `claude/fable:high`, and on his "Interview" no companion opens.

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
  D -->|"yes: the criteria, a talk answer, an interview decision"| E["Refused: only the task's session proves it"]
  B -->|"another task"| F["Refused: another task"]
  B -->|"no task"| G{"Does the act need the task's own session?"}
  G -->|"yes"| E
  G -->|"no"| H["As today: the moment, or his standing word for a merge"]
```

## Rules and their places

- **A session holds a task, for the proof of the owner's typed word, by `LEM_TASK`, by Lem's launch
  line or start mark in its transcript, or by a here line of `sessions.jsonl` while the task's
  carrier open names that line's agterm session; a brainstorm's companion holds the task of its
  brief only for the acts that do not need the task's own session.** The search: `held`, `holds`
  and `recorded` in `src/lem/app/owner/`; `LAUNCH`, `launched` and `holder` in `src/lem/adapters/`;
  one layer up, `word_typed.standing_word` and its one caller, `word_typed.proofs`; one layer down,
  `placed.held` in `src/lem/model/owner/placed.py`. Its places, all task 1:
  - `src/lem/app/owner/word_typed.py`: `standing_word`, `recorded`, `names`, `elsewhere`;
  - `src/lem/model/owner/placed.py`: `held`, and the kind of each name (a launch or mark, or a
    brief);
  - `src/lem/adapters/claude_placed.py` and `src/lem/adapters/codex_talk.py`: `launched`;
  - `src/lem/adapters/claude_transcript.py`: `BRAINSTORM` and `holder`.
- **The brainstorm's seat, and the fallback that stands in for it, may name Claude Code or Codex;
  Lem's default stays `claude/fable:high`, with the fallback `claude/opus:high`.** The search, as
  the brainstorm branch's plan ran it (`BRAINSTORM_WHY`, `CLAUDE`, `seats.brainstorm`), and once
  more on the merge. Its places: `src/lem/settings/seats.py`, `src/lem/app/sessions/seats.py`,
  `src/lem/settings/shared.py`, `src/lem/app/init/template.py`, `src/lem/cli/seat/show.py`,
  `src/lem/cli/doctor/seat_needs.py` (task 1); `skills/lem/stages/brainstorm.md`,
  `skills/lem/harness/claude-code/brainstorm.md`, `skills/lem/harness/codex.md` (task 1, and task 3
  for step 3 of the stage); `docs/codex.md`, `docs/install.md`, `docs/settings.md` (task 5).

## Tasks

1. **The two branches, merged and joined.** Serves criteria 1 to 6, 8 and 9. Tests first, for the
   join only: the branches bring their own tests, and one red test (below) tells the builder what
   the join must make.
   - Merge `fix/codex-here-interview` (`c19d5394c`) and `fix/codex-brainstorm-seat`
     (`a04a48bc0`) into `fix/codex-shapes-here-and-brainstorms`, with merge commits (the owner's
     direction "Merge both branches"). `git merge-tree` gives one conflict, in
     `tests/unit/owner/test_owner_word.py`; `src/lem/app/owner/word_typed.py` merges with no
     conflict, and the join below is its change by hand.
   - The join: both branches together let a sentence typed in a brainstorm's companion prove the
     owner's yes to the criteria, since the companion now holds the task of its brief and
     `Act.held` asks only that the session hold the act's task (the grilling, `grilling/2.md`,
     `word_typed.py:113-121`). A name that a brainstorm's brief gives (`claude_transcript.BRAINSTORM`)
     holds its task for an act that is not `held` only: the brainstorm's pick and the ways he
     refused prove, as the brainstorm branch made them; his yes or No to the criteria, his answer
     to a talk question and a decision logged with `--task-session` are refused there, with
     `owner-word-no-task`'s fix (the task's session, `--reply ID`, `--source page`). The name
     keeps its kind from the adapter to `placed.held`; no record keeps it.
   - The two plan files the branches bring, `docs/plans/2026-12-17-codex-here-interview.md` and
     `docs/plans/2026-12-17-codex-brainstorm-seat.md`, each get a status line under the title:
     their tasks were dropped, and this plan built their code (task 3 of the first, its live check,
     goes to task 4 here).
   - Red first: a Codex companion and a Claude Code one, each whose first prompt names
     `brainstorm-brief.md` of task T: a "Yes" typed there after the criteria's ask is refused for
     the criteria of T; his typed pick still proves "the brainstorm's pick" of T.
   - Then the merged branches' tests, in the files each branch changed, and the gates; a test
     that went red in the merge is repaired by its rule, never by a weaker assertion.
   - Files: the files of both branches' diffs; `src/lem/app/owner/word_typed.py`,
     `src/lem/model/owner/placed.py`, `src/lem/adapters/claude_placed.py`,
     `src/lem/adapters/codex_talk.py`; `tests/unit/owner/test_owner_word.py`.
2. **`lem session list` names the agent and its own id.** Serves criterion 1, step 3. Tests first:
   the two keys and their values can be named before the code.
   - `src/lem/app/sessions/listing.py`, `Listed`: two new keys beside the old ones, `harness`
     (`claude` or `codex`: the `agent` of the newest `sessions.jsonl` line of the carrier's
     agterm session, by `log.same`) and `agent_session` (that line's `claude`, the Claude Code
     session id or the Codex thread id); both null when the task has no such line. The key
     `agent` stays the bool it is (whether an agent runs in the pane), since the board and the
     session's own check read it.
   - A test: a here open from a Codex thread lists `harness: codex` and the thread's id; a session
     that Lem launched on Claude Code lists `harness: claude`.
   - Files: `src/lem/app/sessions/listing.py`, a test of `tests/unit/sessions/`.
3. **A brainstorm that no seat can start stops the task for the owner's word.** Serves criterion 7.
   No test: a stage text (`AGENTS.md`, "Checks").
   - `skills/lem/stages/brainstorm.md`, step 3, "No start" (`null` fallback, or the fallback failed
     too): close what is left of the companion, log `lem decisions log SLUG --by lem --what "the
     brainstorm's seat" --chose "no brainstorm ran" --why "WHY"`, as today; then, in place of "The
     interview goes on here", mark this session as waiting (`mark-waiting`) and ask one line
     through `ask-owner`: "No brainstorm can run for SLUG: WHY. Brainstorm again, or the
     interview? (brainstorm / interview)". The task waits for his answer, the last text of the
     turn. His "brainstorm" goes to step 2 (he fixed the login, or set a fallback); his
     "interview" is the decision of step 4.3's "interview", with his words; then step 6. Step 1's
     list: "the brainstorm's seat" with "no brainstorm ran" and no answer of his after it asks
     that line again.
   - The same step: "a Claude seat may stand in" becomes "a seat of either agent", as task 1's
     seat rule makes it (if the brainstorm branch did not write it already).
4. **A live check of both paths, in a throwaway repository.** Serves criteria 1, 2, 3, 4, 6, 7, 8
   and 9. No tests: it runs the real programs once and writes what it saw into `live-check.md` in
   the task directory. A builder, after tasks 1 to 3, with the worktree's app (`.venv/bin` first
   on the `PATH`), in a throwaway repository under the system's temporary folder, set up with
   `lem init`, whose own `.lem/settings.local.toml` names `session = "codex/gpt-6.3-astra:high"`
   (a Mac with no Claude Code needs it, `docs/codex.md`, "How each job runs") and
   `brainstorm = "codex/gpt-6.3-astra:high"`. It writes no file of this repository's settings and
   none of the owner's.
   - Codex thread A (`codex --no-daemon`) in a scratch agterm session it starts, with a `PATH`
     that holds no `claude`: `lem task open`, `lem session open --why here` from A; `lem session
     list` names A's thread and `codex` (criterion 1).
   - A thread of the shared daemon (`codex` with no `--no-daemon`) is refused with its line, and
     `lem session open SLUG --why new` opens the task's own session (criterion 2).
   - A question put with `lem ask put`, and the reply that `lem ask show` lists for A (criterion
     1, step 4), as far as the Inbox runs on this Mac; a "Yes" typed in a second Codex thread B,
     and in a subagent of A, does not approve the criteria, and the one typed in A does (criterion
     3).
   - `lem seat show SLUG brainstorm` prints the Codex line; a companion opened on it runs
     `gpt-6.3-astra` at `high` (criterion 6, step 2: its pane's status line); with the seat on an
     unknown model, the start read finds the error and the fallback `claude/opus:high` stands in
     where Claude Code runs; with `fallback = false`, the stage's line of task 3 is what the
     session would say (criterion 7).
   - `lem task move SLUG building`, then `lem session next` from A: the build's session opens, A
     keeps its name in `agtermctl tree --json` and stays open; from A, a `new` answer for a second
     task logs `--by owner --typed` with no `owner-word-other-task` (criteria 4 and 8).
   - The same here open, approval and hand-over in a Claude Code session with the default seats,
     and "Interview" opens no companion (criterion 9).
   - Then it drops each throwaway task, closes each session it started, and removes the
     repository, so that nothing it made stays. When agterm, Codex, the Inbox or a login refuses
     a step, `live-check.md` names the step and its words, and the lead logs that the step was not
     verified live.
5. **The guides say how a here shape and a Codex brainstorm run.** The documentation task, the
   writer's. After the merge, read each of these against the code and correct what is false:
   `docs/codex.md` (line 10, "Only the optional brainstorm needs Claude Code"; the table's row for
   the brainstorm; the step `codex --no-daemon` for a here shape, and what the developer sees
   when the open refuses), `docs/install.md` (its sentence on a Codex-only install),
   `docs/settings.md` (the rows of `seats.brainstorm` and of the fallback), and `docs/flow.md`,
   "The brainstorm" (what the developer sees when no seat can start: the one line and its two
   answers of task 3).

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
  with the line of why and waits for his "brainstorm" or "interview". A `blocked` hold would need a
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
