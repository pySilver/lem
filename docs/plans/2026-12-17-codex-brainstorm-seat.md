# Codex in the brainstorm's seat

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
2. Claude Code still runs the optional brainstorm with the existing defaults.
   1. Leave the seat settings at their defaults.
   2. The interview offers `claude/fable:high`. The default fallback stays `claude/opus:high`.
   3. Choose the brainstorm and confirm an option. The interview continues with that choice.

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
  G --> F
  F --> I["The interview takes his pick as a direction"]
```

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
   - The tests the tester writes: a settings file with `brainstorm = "codex/gpt-6.3-astra:high"`
     reads (refused today); `lem seat show SLUG brainstorm` on that seat prints the Codex line
     with the model, the effort and the brief; a Codex fallback beside a Claude seat prints its
     `fallback_command`. Criterion 2's defaults are held by
     `tests/unit/settings/test_load.py::test_with_no_file_every_value_is_lems_default` on the base
     (the tester checks it with a break first, rule 2 of `agents/lem-tester.md`).
   - Files: `src/lem/settings/seats.py`, `src/lem/settings/shared.py`,
     `src/lem/app/sessions/seats.py`, `src/lem/app/sessions/seating.py`,
     `src/lem/cli/seat/show.py`, `src/lem/app/init/template.py`, the tests of
     `tests/unit/settings/` and `tests/unit/sessions/` that read these.

2. **The stage and the harness open a Codex companion, and both lines are run once in agterm.**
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
     Codex thread. Change only a sentence that is false on Codex.
   - The probe (the owner's direction "Check both paths end to end"): in agterm, from this task's
     worktree app (`.venv/bin/lem`), with the brainstorm seat set to `codex/gpt-6.3-astra:high`
     by a local settings file that the probe removes after, open a companion exactly as the
     harness part now says, with a probe brief in the task directory that asks the agent to answer
     one word and stop; run its steps 3, 4 and 5 (the start read, the wait for the first turn,
     the waiting mark, the close). Then the same with the defaults, on `claude/fable:high`. Write
     what each step printed into `probe-brainstorm.md` in the task directory, and remove the probe
     brief, the settings file and every session the probe opened.
   - Files: `skills/lem/stages/brainstorm.md`, `skills/lem/harness/claude-code/brainstorm.md`,
     `skills/lem/harness/codex.md`, maybe `skills/lem-brainstorm/SKILL.md`.

3. **The documentation says the brainstorm runs on Claude Code or Codex.** The writer.
   - `docs/codex.md:10`: "Only the optional brainstorm needs Claude Code" is false; with this
     change no job needs Claude Code.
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
  words (`codex_talk.own_turns`) already proves it in a Codex thread, as the Codex lead's trial
  of 2026-12-11 showed for two typed answers. An Inbox pick alone stays no proof (the scout's
  question 3).
- **The app gives the Codex line, not the harness text.** One function gives every interactive
  Codex line (`codex_launch`), so the brainstorm's line starts `--no-daemon` like the others.
- **The interview needs no change.** Its brainstorm question names the `seat` that `lem seat show
  SLUG brainstorm` prints (`skills/lem/stages/interview.md`, the brainstorm question), so it
  offers `codex/gpt-6.3-astra:high` once the settings read it.
- **No record changes form.** `lem seat show`'s output gains two keys; no record, event or state
  of a task is written in a new form.

## What it will not verify

- A whole brainstorm on Codex with the owner's typed pick: it needs the owner at the companion.
  The probe checks the launch, the start read, the mark and the close on both agents; the proof
  of his typed sentence in a Codex thread is the reader the Codex lead already uses.
- The scout's question 1 (a Codex thread Lem cannot verify for a here shape): that is the other
  part, `codex-here-interview`.
