# Codex in the brainstorm's seat

Status: dropped as a task of its own. Tasks 1 to 4 were built on `fix/codex-brainstorm-seat` (up
to `a04a48bc0`), which `docs/plans/2026-12-17-codex-shapes-here-and-brainstorms.md` merged and
joined (task 1 there): there the companion proves only the brainstorm's pick, the ways he refused
and its own asks, and task 4 there runs the Codex companion live.

careful: yes, because the owner called the task careful before its plan, and the change reaches
two of his topics: a settings value (the brainstorm's seat and its fallback now take a second
agent) and an owner's decision without proof (his pick in a Codex companion is proved from the
Codex thread).

A part of `feature/codex-shape-and-brainstorm`. The other part, `codex-here-interview`, lets the
owner run the shape in his own Codex thread; this part lets the optional brainstorm of the
interview run on Codex, in any task session, Claude Code's or Codex's.

## Acceptance criteria

Size: full, because the task must use the correct thread for your answers and the correct agent for the brainstorm.

1. With the brainstorm seat set to `codex/gpt-6.3-astra:high`, the interview offers that seat and uses it when you choose the brainstorm.
   1. Choose “Brainstorm first” in the interview.
   2. A separate Codex session runs GPT-6.3 Astra at high effort.
   3. Confirm your choice in that session. The interview resumes with your choice as a direction and skips questions you already answered.
   4. If you choose “Interview” instead, the interview continues immediately without a brainstorm session.
   ```mermaid
   flowchart TD
     A{"Your choice"} -->|"Brainstorm first"| B["Compare options with Astra High"]
     B --> C["Confirm your choice"]
     C --> D["Continue the interview"]
     A -->|"Interview"| D
   ```
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/test_load.py::test_each_seat_from_each_of_the_four_places tests/unit/sessions/test_codex_lead.py::test_a_brainstorm_seat_or_fallback_on_codex_gets_lems_codex_line_with_its_brief tests/unit/settings/doctor/test_codex_seats.py::test_a_brainstorm_a_settings_file_names_on_codex_needs_the_rule_that_lets_codex_run_lem tests/unit/owner/test_owner_word.py::test_a_brainstorms_companion_proves_his_typed_pick_for_its_own_task_only` in `tests/unit/settings/test_load.py` `tests/unit/sessions/test_codex_lead.py` `tests/unit/settings/doctor/test_codex_seats.py` `tests/unit/owner/test_owner_word.py`
2. Claude Code still runs the optional brainstorm with the existing defaults.
   1. Leave the seat settings at their defaults.
   2. The interview offers `claude/fable:high`. The default fallback stays `claude/opus:high`.
   3. Choose the brainstorm and confirm an option. The interview continues with that choice.
   - test: `.venv/bin/python -I -B tests --level unit "tests/unit/owner/test_owner_word.py::test_a_brainstorms_companion_proves_his_typed_pick_for_its_own_task_only[claude]"` in `tests/unit/owner/test_owner_word.py`
## How it works

Today, a line `brainstorm = "codex/gpt-6.3-astra:high"` makes every `lem` command of the
repository refuse its settings: the seat's rule (`src/lem/settings/seats.py`, `RULES`) takes
`claude` only. After the change:

1. The settings read the line; `lem seat show SLUG brainstorm` prints the seat, its `fallback`,
   and `command`: Lem's one interactive Codex line, `codex --no-daemon --model gpt-6.3-astra -c
   model_reasoning_effort=high "Read TASK_DIR/brainstorm-brief.md and follow it."`
   (`codex_launch.line`, the function that gives the Codex lead's and the Codex defender's line).
2. The task's session opens the companion `SLUG · brainstorm` with that line, reads its start,
   marks it waiting, and waits for the decision "the brainstorm's pick", as it does for Claude
   Code today.
3. In the companion, the agent follows `lem-brainstorm`: the ways page goes to the task's Inbox
   thread, and the owner types his pick there. `lem decisions log --by owner --typed` reads his
   sentence from the Codex thread's rollout (`app/owner/word_typed.py`, `codex_talk.own_turns`),
   as it does for a Codex lead.
4. A seat that fails to start opens the fallback, now of either agent, with its own line
   (`fallback_command` on Codex, null on Claude Code).

```mermaid
flowchart TD
  A["The owner picks Brainstorm first"] --> B{"Agent of the brainstorm seat"}
  B -->|"claude"| C["Companion runs claude with the seat's model and effort"]
  B -->|"codex"| D["Companion runs the Codex line of lem seat show"]
  C --> E{"Start read: an error?"}
  D --> E
  E -->|"no"| F["The owner talks and types his pick in the companion"]
  E -->|"yes, a fallback stands"| G["Companion opens again on the fallback, either agent"]
  E -->|"yes, no fallback"| H["No brainstorm, the interview goes on"]
  G --> J{"Start read of the fallback: an error?"}
  J -->|"no"| F
  J -->|"yes"| H
  F --> I["The interview takes his pick as a direction"]
```

## Rules and their places

- **The brainstorm's seat, and the fallback that stands in for it, may name Claude Code or Codex,
  and Lem's default stays `claude/fable:high` with the fallback `claude/opus:high`.** The search:
  three spellings, `brainstorm` within a line of `claude` or `Claude Code`, the names
  `BRAINSTORM_WHY` and `CLAUDE`, and the role `"brainstorm"` or `seats.brainstorm`, in `src/`,
  `skills/`, `agents/`, `hooks/` and the pages of `docs/`; one layer down, the readers of the
  seat's rule (`seating.parsed`, `seats.standing_in`, and `seat_needs.stands_in`, which calls it).
  Its places:
  - `src/lem/settings/seats.py`, `RULES`, `BRAINSTORM_WHY`, `CLAUDE` and the module docstring:
    task 1;
  - `src/lem/app/sessions/seats.py`, `brainstorm_seat`, `standing_in` and the module docstring;
    `src/lem/app/sessions/seating.py`; `src/lem/cli/seat/show.py`: task 1;
  - `src/lem/settings/shared.py`, the description of `brainstorm`; `src/lem/app/init/template.py`,
    the `[seats]` comments: task 1;
  - `src/lem/cli/doctor/seat_needs.py`, `needs_of`, and `src/lem/cli/doctor/active.py`,
    `codex_parts` and `claude_parts`, as their rows read it: task 1;
  - `skills/lem/stages/brainstorm.md`, steps 2 and 3; `skills/lem/harness/claude-code/brainstorm.md`,
    steps 2 to 4; `skills/lem/harness/codex.md`, "open-task-session": task 3;
  - `docs/codex.md:10` and its table; `docs/install.md:45`; `docs/settings.md:100` and `:216`:
    task 4.
- **A brainstorm's companion holds the task its brief names, for the proof of the owner's typed
  word, and for nothing else.** The search: three spellings, `LAUNCH`, `launched` and
  `brainstorm-brief`, in `src/`; one layer up, `placed.held` and `word_typed.standing_word`, which
  read the names; one layer across, the other readers of `LAUNCH`
  (`claude_transcript.task_named`, `codex_messages.task_named` and their callers), which stay as
  they are. Its places:
  - `src/lem/adapters/claude_placed.py`, `launched`; `src/lem/adapters/codex_talk.py`,
    `launched`; the new pattern in `src/lem/adapters/claude_transcript.py`: task 2.

## Tasks

1. **The brainstorm's seat takes Codex, and `lem seat show` gives its line.** Criteria 1 and 2.
   Tests first: the tests can say the settings line that must read and the line that must print
   before any code, and a red test tells the builder what to make.
   - `src/lem/settings/seats.py`: the brainstorm's `Rule` takes `BOTH`; `BRAINSTORM_WHY` and its
     sentence in the module docstring go (the rule's `why` names the agents the harness starts a
     brainstorm with, as the other seats' do). `CLAUDE` goes when nothing else reads it.
   - `src/lem/app/sessions/seats.py`, `brainstorm_seat`: the result gains `command` (the Codex
     line for the seat, null when its agent is `claude`) and `fallback_command` (the same for the
     fallback's seat, null when the fallback is null or `claude`), both from `codex_launch.line`
     with the task's `brainstorm-brief.md`, as `pair_seat.planner_seat` builds the planner's.
     Keep the existing keys `seat`, `agent`, `model`, `effort`, `source` and `fallback` as they
     are: the stage and the harness read them.
   - `standing_in` stays as it is: it already takes the agents from the seat's rule, so a Codex
     fallback may stand in for a Claude brainstorm and a Claude fallback for a Codex one.
   - The texts that say "Claude only": the description of `brainstorm` in
     `src/lem/settings/shared.py`, the `[seats]` comments of `src/lem/app/init/template.py` for
     the brainstorm and for the fallback, the docstrings of `src/lem/app/sessions/seats.py`,
     `src/lem/app/sessions/seating.py` and `src/lem/cli/seat/show.py`.
   - `src/lem/cli/doctor/seat_needs.py` (the ladder's pick on the talk's question 6, decision 2):
     the brainstorm counts by where its seat comes from. At Lem's default it adds no required row,
     as today, so a Mac with only Codex and the default brainstorm needs no Claude Code for it
     (`active.claude_parts`, `stages/init.md` step 1). When a file of the settings names its seat,
     its agent gets the rows its job needs: on Codex the command rule, since its agent runs `lem
     ask page` and `lem decisions log` (`skills/lem-brainstorm/SKILL.md`, sections 4 and 5), and
     the plugin or mail rows its companion uses, which the builder reads in
     `skills/lem/harness/codex.md` and `claude-code/ask-owner.md` (`IN_A_PANE` when it needs Lem's
     plugin or hooks, `GETS_MAIL` when the reply to its ways page reaches it as pane mail). The
     builder writes in its report which rows it gave, each with the line it read. Its tests: the
     case of `tests/unit/settings/doctor/test_codex_seats.py` with every seat on Codex and the
     brainstorm at its default still has no Claude Code row; a brainstorm named
     `codex/gpt-6.3-astra:high` by a settings file gives the command rule row.
   - The tests the tester writes: a settings file with `brainstorm = "codex/gpt-6.3-astra:high"`
     reads (refused today); `lem seat show SLUG brainstorm` on that seat prints the Codex line
     with the model, the effort and the brief; a Codex fallback beside a Claude seat prints its
     `fallback_command`. Criterion 2's defaults are held by
     `tests/unit/settings/test_load.py::test_with_no_file_every_value_is_lems_default` on the base
     (the tester checks it with a break first, rule 2 of `agents/lem-tester.md`).
   - Files: `src/lem/settings/seats.py`, `src/lem/settings/shared.py`,
     `src/lem/app/sessions/seats.py`, `src/lem/app/sessions/seating.py`,
     `src/lem/cli/seat/show.py`, `src/lem/app/init/template.py`,
     `src/lem/cli/doctor/seat_needs.py`, the tests of
     `tests/unit/settings/` and `tests/unit/sessions/` that read these.

2. **A brainstorm's companion proves the owner's typed word for its own task only.** Criteria 1
   and 2, step 3 (his confirmation in that session), on both agents; the ladder's pick on the
   talk's question 3 (decision 4). Tests first: a red test says which act must be refused before
   any code.
   - `src/lem/adapters/claude_placed.py`, `launched`, and `src/lem/adapters/codex_talk.py`,
     `launched`: a thread whose first prompt is `Read …/.lem/state/tasks/SLUG/brainstorm-brief.md
     and follow it.` (the line of `skills/lem/harness/claude-code/brainstorm.md`, step 2) names
     the task SLUG, as Lem's launch line of `session.md` does. Then `model/owner/placed.py`,
     `held`, gives the companion that task, and `app/owner/word_typed.py`, `standing_word`,
     refuses an act of another task (`other_task`), as it already does for a task's own session.
   - The pattern is a second one, read by these two functions only. `claude_transcript.LAUNCH`
     stays as it is: its other readers, `claude_transcript.task_named` (called from
     `claude_said.py`, `claude_task_map.py` and `addons/scan/transcripts.py`) and
     `codex_messages.task_named` (called from `harness_codex.py`), would take the companion's
     transcript for the task's own session. The companion's line gets no `LEM_TASK`:
     `hooks/start_mark.py` would mark it as the task's own session.
   - His sentence stays found: the brainstorm's pick is a question's act with `since=ANY_TIME`
     (`app/decisions/owner_word.py`, `act_of`), so a companion that holds its task drops none of
     his typed turns (`word_typed.searched`).
   - The tests, for each agent, beside
     `tests/unit/owner/test_owner_word.py::test_criterion_4_the_launch_line_of_a_deleted_task_holds_that_task`:
     a companion whose first prompt names the `brainstorm-brief.md` of task T proves his typed
     sentence for a pick on T and is refused with `owner-word-other-task` for a pick on another
     open task; `claude_transcript.task_named` and `codex_messages.task_named` still name no task
     for that first prompt.
   - Files: `src/lem/adapters/claude_placed.py`, `src/lem/adapters/codex_talk.py`, the new
     pattern beside `LAUNCH` in `src/lem/adapters/claude_transcript.py`, the tests of
     `tests/unit/owner/`.

3. **The stage and the harness open a Codex companion, and both lines are run once in agterm.**
   Criteria 1 and 2. Tests after: a stage file has no test; this task's check is the probe below.
   - `skills/lem/stages/brainstorm.md`, steps 2 and 3: the fallback is "a seat that may open the
     brainstorm", of either agent, null when `seats.fallback` is off or is the brainstorm's own
     seat; the line of a null fallback says "no seat may stand in for it".
   - `skills/lem/harness/claude-code/brainstorm.md`, step 2: when the seat's `agent` is `codex`,
     the inner command is the `command` that `lem seat show SLUG brainstorm` prints, with each `"`
     written `\"`, and no `--plugin-dir` (Codex loads its installed plugin), as
     `plan-talk.md`, step 1, says for a Codex defender; on the fallback, its `fallback_command`
     when the fallback's agent is `codex`. Step 3: the start read looks for the error words of
     either agent (`second-opinion.md`); "a live `claude` is no start" becomes "a live agent".
     Step 4: a Codex companion runs no Stop hook of Lem's (`harness/codex.md`, "mark-waiting"),
     so its mark may go back to active while a page waits; say so, as the Codex harness says it.
   - `skills/lem/harness/codex.md`, "open-task-session": the brainstorm's companion line names
     the Codex line of `lem seat show SLUG brainstorm` in place of "its seat is Claude Code's
     only".
   - `skills/lem-brainstorm/SKILL.md`: read it for any step a Codex agent cannot take. Its `ask-owner`
     already points to the harness file of the agent; its `--typed` proof is read from the
     Codex thread. Change only a sentence that is false on Codex, and section 4's form of the
     ways page, which is false on both agents: it puts each way's story above the question block
     and bare names in it, and `lem ask page` refuses that form before it sends
     (`app/asks/put.py`, `put`, through `model/asks/checks.py`, `form_faults`: a line of context
     after the question, a numbered story of two steps or more, each option a `- [ ]` choice with
     `pro: ...` and `cost: ...` on its own line, and a `Why:` line). The section asks for the form
     the check holds, with the closed `<details>` folds of the stories kept where the check
     allows them. Criterion 1, step 3, and criterion 2, step 3, pass through that page.
   - The probe (the owner's direction "Check both paths end to end"): in agterm, with this task's
     worktree app (`.venv/bin/lem`). The probe writes no file of this repository's settings and
     none of the owner's: every `lem` command reads the settings of the main checkout, also from
     the worktree (`store/places.py`, `checkout_of`), and that checkout's `.lem/settings.local.toml`
     is the owner's own file, which other tasks read while the probe runs. So the seat is read in
     a throwaway repository under the system's temporary folder: a new git repository with Lem
     set up (`lem init`), one probe task (`lem task open`), and its own `.lem/settings.local.toml`
     with `brainstorm = "codex/gpt-6.3-astra:high"`; `lem --repo THROWAWAY seat show PROBE
     brainstorm` gives the seat and its `command`. Open a companion with that line exactly as the
     harness part now says, with `--cwd` the main checkout of this repository, a folder both
     agents already trust (a new folder stops each agent at its trust question, which is the
     owner's to answer), and a probe brief in the throwaway repository that asks the agent to
     answer one word and stop. Run its steps 3, 4 and 5 (the start read, the wait for the first
     turn, the waiting mark, the close). Then the same with the throwaway's settings file
     removed, on the default `claude/fable:high`. Write what each step printed into
     `probe-brainstorm.md` in the task directory, and remove the throwaway repository and every
     session the probe opened.
   - Files: `skills/lem/stages/brainstorm.md`, `skills/lem/harness/claude-code/brainstorm.md`,
     `skills/lem/harness/codex.md`, `skills/lem-brainstorm/SKILL.md`.

4. **The documentation says the brainstorm runs on Claude Code or Codex.** The writer.
   - `docs/codex.md:10`: "Only the optional brainstorm needs Claude Code" is false; with this
     change no job needs Claude Code. The table "Job on Codex" gets a row for the brainstorm with
     the parts task 1 gave it in `seat_needs.py` when a settings file names its seat on Codex, so
     that the page and `lem doctor` agree.
   - `docs/install.md:45`: the same sentence for a Codex-only install.
   - `docs/settings.md:100`: the row of `seats.brainstorm` says "claude" or "codex", default
     `claude/fable:high`; `docs/settings.md:216`: the fallback of a brainstorm may be of either
     agent.
   - `docs/flow.md`, `docs/index.md`, `docs/pull-request.md`: each sentence on the brainstorm that
     names Claude Code as its only agent.

## Decisions

- **A fallback of either agent may stand in for the brainstorm**, as for every other seat. It
  rests on the owner's ruling "Each seat of a task can run on its own agent and model"
  (`docs/rulings/rulings.md`, 2026-12-10) and on `standing_in`, which takes the agents from the
  seat's rule. The scout's question 2 asked it; the answer keeps one rule for every seat.
- **His pick still needs a sentence he typed in the companion.** Criterion 1, step 3: "Confirm
  your choice in that session". `lem-brainstorm` holds it, and the Codex reader of his typed
  words (`codex_talk.own_turns`) reads the sentences he typed in the companion's own thread, as
  `claude_typed.own_turns` reads them in a Claude Code companion. An Inbox pick alone stays no
  proof (the scout's question 3).
- **The companion proves his typed word for its own task only** (decision 4, the ladder's pick on
  the talk's question 3, settled by the dialectic). Before this change the companion held no
  task on either agent: its line sets no `LEM_TASK` (`skills/lem/harness/claude-code/brainstorm.md`,
  step 2), and Lem's launch pattern that names a task matches `session.md` only
  (`claude_transcript.LAUNCH`, read by `claude_placed.launched` and `codex_talk.launched` alike),
  so his sentence proved an act of whichever task the agent named; the reviewer reproduced a pick
  that landed on another open task. Both personas wanted the check now, since such a pick would
  sit in a green pull request as his decision; no criterion, direction or ruling stands against
  it. Task 2 makes it. The proof by his Inbox reply checks the task already
  (`app/owner/asked_reply.py`).
- **The app gives the Codex line, not the harness text.** One function gives every interactive
  Codex line (`codex_launch`), so the brainstorm's line starts `--no-daemon` like the others.
- **The interview needs no change.** Its brainstorm question names the `seat` that `lem seat show
  SLUG brainstorm` prints (`skills/lem/stages/interview.md`, the brainstorm question), so it
  offers `codex/gpt-6.3-astra:high` once the settings read it.
- **The direction "Use Astra High and the codex-only profile for this work" reaches the seats as
  the settings name them, the review routes as usual, and the report says where it did not
  reach** (decision 3, the ladder's pick on the talk's question 4, settled by the dialectic). The
  owner did not type that line: the agent that opened the task wrote it from his talk in the
  Codex thread 01a275c4, where on 2026-12-16 he wrote that Claude Code was not available to him
  and "use astra 6.3 on high effort everywhere", a workaround, and on 2026-12-17 "I agree, fix
  it" to the brainstorm's repair. The main checkout's `.lem/settings.local.toml` went back to
  `claude/opus:high` for every worker seat and the fallback at 2026-12-17T21:24:16Z (its
  modification time), 26 seconds before the criteria's approval; the reviewer's seat stayed
  `codex/gpt-6.3-astra:high`. The lead writes no file of the settings, and the owner sets a seat
  in his own words (`harness/claude-code/second-opinion.md`), so each worker starts on the seat
  `lem seat show` prints, Opus at high as the ruling "Every builder runs on the model and effort
  of its seat" says. The review agent routes the review as it does for every careful change
  (the ruling "The review is routed by an agent that knows what each profile is for";
  `prompts/review.md`, step 3), today `comprehensive`, whose adversarial reviewer sits on
  `codex/gpt-6.3-astra:high`. The lead's report and the pull request name the direction, each job
  that held it (the talk's reviewer, the review's Codex reviewer) and each that did not, with the
  file's time.
- **No record changes form.** `lem seat show`'s output gains two keys; no record, event or state
  of a task is written in a new form.

## What it will not verify

- A whole brainstorm on Codex with the owner's typed pick: it needs the owner at the companion.
  The probe checks the launch, the start read, the mark and the close on both agents; the proof
  of his typed sentence in a Codex thread is the reader the Codex lead already uses.
- The scout's question 1 (a Codex thread Lem cannot verify for a here shape): that is the other
  part, `codex-here-interview`.

## Plan talk

Who argued the plan:

- the reviewer: Codex, GPT 6.3 Astra, effort high, as its pane's status line showed them; the
  seat `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml`. Another family than the
  defender's.
- the defender: Claude Code, Opus 5.5, effort high, as its pane's status line showed them.

The say-back agreed with the approved criteria and the code: no question 1.

The list, as the reviewer gave it:

2. **The probe's settings file.** The probe set the brainstorm seat in a local settings file of
   the main checkout, the owner's own `.lem/settings.local.toml` (`store/places.py`,
   `checkout_of`), and removed it after. Settled: the probe reads the seat in a throwaway
   repository and opens the companion in the main checkout (3021c7712); then a refutation of
   its hold (`lem init` gives `--base` as its own fix; `board/duties/runner.py`, `dropped`, takes
   the gone folder off the board). Settled by the two, not checked by the review.
3. **What ties the companion's decision to its task.** The companion's line sets no `LEM_TASK`
   and Lem's launch pattern names a task for `session.md` only, so the owner's typed sentence in
   the companion proves an act of whichever task its agent names (`word_typed.standing_word`,
   `decisions/owner_word.py`, `act_of`). The decision now says so (3021c7712). A design choice:
   - the plan's position: keep the tie as it is on both agents, the brief's slug, as the
     default Claude seat has it today (`adapters/claude_placed.py`, `launched`); the proof reads
     only the companion's own thread (`codex_talk.own_transcript`, `belongs`), and the approved
     criteria ask no new tie;
   - the reviewer's position: the proof must match the companion's task; replayed, a pick logged
     with another open task's slug lands on that task (`app/decisions/log.py`, `taking`;
     `model/decisions/book.py`, `listed`), which reaches the topic of an incorrect task record.
   It went to `stages/plan.md`, step 5: the gate held it, both personas wanted B against the
   kept decision, and the dialectic found no break in B, so task 2 makes the check (decision 4).
4. **The owner's direction "Use Astra High and the codex-only profile for this work".** No part
   of the plan carried it. A decision now says where it reaches the seats (3021c7712). A design
   choice:
   - the plan's position: each worker starts on the seat the settings name (`claude/opus:high`
     since 2026-12-17T21:24:16Z), the lead writes no settings file, the review of a careful
     change runs the full set, and the report names each seat the direction did not reach;
   - the reviewer's position: the file's time does not withdraw a direction, and a departure
     from one is a decision in doubt (`stages/ladder.md`); `codex-only.md` and `comprehensive.md`
     hold the same four lens groups, and `lem land round` takes a profile per call, so the
     review can run `codex-only` and keep the full set.
   It went to `stages/plan.md`, step 5: the gate held it, the personas split, and the dialectic
   found no break in the kept decision, which stands with its record corrected: the owner did not
   type the line, and the settings went back to Claude Opus after it (decision 3).
5. **The ways page of `lem-brainstorm`.** Section 4's form fails `model/asks/checks.py`,
   `form_faults`, which `app/asks/put.py`, `put`, runs before the send, on both agents. Settled:
   task 3 brings section 4 to the form the check holds (3021c7712). Settled by the two, not
   checked by the review.
6. **`lem doctor` and a brainstorm on Codex.** `cli/doctor/seat_needs.py` reads seven jobs, and
   the brainstorm is none, so a Codex brainstorm shows the program row alone. The repair made the
   brainstorm a `Job` (3021c7712). A design choice:
   - the plan's position: the brainstorm is a `Job`, in `RUNS_LEM` and the sets the builder
     reads;
   - the reviewer's position: a `Job` at Lem's default makes Claude Code required on a Mac with
     only Codex (`active.claude_parts`, `stages/init.md` step 1), and as an optional extra like
     the experts and the fallback a Codex brainstorm gets no command rule row
     (`active.codex_parts`); the shared seat rule lists no places.
   It went to `stages/plan.md`, step 5: the gate's judge answered cheap, and option C is in task
   1 (decision 2).
7. **The chart's fallback edge.** The chart went from the fallback's open to the owner's pick
   with no start read. Settled: the edge goes through a start read of the fallback, and an error
   there goes to "No brainstorm" (3021c7712). Settled by the two, not checked by the review.

Mechanisms a repair added: none. No repair added a guard, a job, a cache, a flag, a sync or a
retry; no layer stayed.

Raised after the first turn, not argued: none. Additions refused as unpriced: none.

What changed in the plan, by question and by task: the chart (7); task 1, `seat_needs.py` (6);
a new task 2, the tie of the proof to the companion's task (3); task 3, the probe (2) and section 4
of `lem-brainstorm` (5); task 4, the row of `docs/codex.md`
(6); the decisions, the tie of the proof (3) and the owner's direction (4).

Agreement carries no authority: the review before the pull request reads each settled position
as a claim.
