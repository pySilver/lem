# A persona starts with no instruction files

careful: yes, because the change adds an agent to Lem's plugin, and a defect in its file reaches the
owner's topic "Lem as a plugin does not load in a developer's Claude Code, or brings a hook or a
command he did not install".

## Acceptance criteria

Size: full, because the change adds an agent to Lem's plugin, changes how the panel starts both kinds of seat and adds a row to the machine check, and one topic is in reach.

1. When the panel asks a persona that runs on Claude to answer, the persona starts with no instruction file from the person who runs the panel and none from the repository, and it still reads each file that its prompt names.
   1. A lead starts the personas' read of its criteria, and the persona `newcomer` answers on the
      seat `claude/opus:high`.
   2. The panel starts it as Lem's persona agent.
   3. Its context holds no `CLAUDE.md`, no `AGENTS.md`, no file of `~/.claude/rules/` and no
      memory index.
   4. It reads the project profile, its persona file and the panel's `criteria.md`, and answers.

   - no test: the panel's start of a claude seat reaches no topic of flow.topics and no compatibility rule; the probes of the task directory (probes/, the builder's probe with the panel's "Criteria read" input) are its evidence
2. A persona on a Claude model can only read files; when its prompt asks it to run a command, edit a file or open a web page, it says it cannot and answers from what it read.
   - no test: the persona agent's tools are a text of the plugin that reaches no topic and no compatibility rule; the builder's probe in probes/ (tool list Read and the handback tool only, the three refusals, no file written) is its evidence
3. When a persona runs on Codex, it starts without the repository's AGENTS.md, and the panel's output says that the private Codex instructions of the person who runs the panel (~/.codex/AGENTS.md) still reach it, because Codex has no option to leave that file out.
   1. The persona `builder` answers on the seat `codex/gpt-6.2-sol:high`.
   2. Its context holds nothing of the repository's `AGENTS.md`.
   3. It still holds the developer's `~/.codex/AGENTS.md`, since Codex 0.176.0 has no switch that
      leaves that file out.

   - no test: the codex seat's line and the panel's sentence about ~/.codex/AGENTS.md are texts of the panel that reach no topic and no compatibility rule; the probe of probes/codex-prompt.md with the new line is its evidence
4. Lem's plugin still loads in Claude Code: `claude plugin validate` passes, and the agent list shows `lem:lem-persona` beside `lem:lem-builder`, each with a description that says a person does not call it.
   - test: `.venv/bin/python -I -B tests --level journeys tests/journeys/test_plugin_agents.py` in `tests/journeys/test_plugin_agents.py`
5. When Lem's persona agent is missing from the session, the panel stops before any persona answers, and it says in plain words that the plugin is too old or incomplete and gives the command that installs or updates it (`lem doctor` shows the same).
   - no test: the panel's stop when lem:lem-persona is missing is a text of the panel's skill that reaches no topic and no compatibility rule
6. `lem doctor` checks the persona agent as it checks the builder: on a machine whose Lem plugin
   has no `lem-persona`, the row "lem-persona agent" fails and says how to install or update the
   plugin.
   - no test: the doctor's row "lem-persona agent" reads the machine and writes nothing; it reaches no topic of flow.topics (not the plugin's load in Claude Code, which criterion 4's test holds) and no compatibility rule; the six doctor and guide cases this row made red take the row in 295c79d36

## What the probes showed

The lead probed both seats on this Mac before the plan, on Claude Code 2.1.345 and Codex 0.176.0.
The prompts and the answers are in the task directory, under `probes/`.

| Start | Instruction files in its context | Tools |
| --- | --- | --- |
| `general-purpose` subagent, as the panel starts a persona today | ten: `~/.claude/CLAUDE.md`, `~/.agents/AGENTS.md`, five files of `~/.claude/rules/`, the project's `CLAUDE.md` and `AGENTS.md`, the memory index | all, the web too |
| a plugin agent with `omitClaudeMd: true` and `tools: [Read]` | none; it read the profile all the same | `Read` |
| `codex exec -C REPO`, as the panel starts a `codex` seat today | `~/.codex/AGENTS.md` and the project's `AGENTS.md` | Codex's own |
| the same with `-c project_doc_max_bytes=0` | `~/.codex/AGENTS.md` only | Codex's own |
| `codex exec -C` a folder outside any repository | `~/.codex/AGENTS.md` only | Codex's own |

Codex reads its global `AGENTS.md` from `CODEX_HOME`. `--ignore-user-config` leaves out
`config.toml` only, `codex features list` has no switch for the file, and another `CODEX_HOME`
would need a copy of the login file, which no agent of Lem makes.

## Tasks

1. **The persona agent, and the panel starts each seat of a persona with no project instructions**
   (criteria 1 to 5). Tests first: the check of criterion 4 can be written before the agent
   exists, and its red tells the builder what to make.
   - `agents/lem-persona.md`, a new agent of the plugin: `name: lem-persona`, a `description`
     that says the persona panel starts it and a person does not call it, as the builder's
     description says (criterion 4), `tools: [Read]` and `omitClaudeMd: true`, and no `model` or
     `effort`, since the panel passes the seat's own. Its body says, in a few lines, that it
     answers the panel's prompt it gets, reads only the files that prompt names, and changes
     nothing; when the prompt asks it to run a command, edit a file or open a web page, it says
     in its answer that it cannot, and answers from what it read (criterion 2).
   - `skills/lem-panel/SKILL.md`, step 2: a `claude` seat starts with `subagent_type:
     "lem:lem-persona"`, the plugin's own name and no other, with the seat's `model` and `effort`
     as today. It does not take the `spawn-builder` rule of `skills/lem/harness/claude-code.md`
     that lists the plain name first: a project's own `.claude/agents/lem-persona.md` is never
     taken, since its file could load the instruction files and give the tools that criteria 1
     and 2 keep out (decisions, "Only Lem's own persona agent"). When the session does not list
     `lem:lem-persona`, the panel runs no persona, and no other
     agent type stands in: it says in plain words that the session's Lem plugin is too old or
     incomplete, and gives the commands that fix it, the update of the plugin in the scope it was
     installed in (the commands of `Agent.fix` in `src/lem/cli/doctor/agents.py`, which task 2
     makes name both scopes) and `/reload-plugins` for a session
     that was open during the update, with `lem doctor` as the check (criterion 5). The `codex`
     seat's line takes `-c project_doc_max_bytes=0`. Each output of the panel that carries a
     `codex` seat's answer, the card's persona line, `criteria-read.md`, `review.md`, and the
     answer the panel gives the lead "In the ladder" (a persona whose first seat is a `codex`
     seat votes there, and the lead logs that vote with no card), says in one line that the
     private Codex instructions of the person who runs the panel (`AGENTS.md` in Codex's home
     folder, `~/.codex/AGENTS.md` unless `CODEX_HOME` names another) reach that seat when that
     file exists, because Codex has no option to leave that file out (criterion 3). The line
     claims no read: on an account with no such file it stays true, and the panel checks
     nothing for it. The "Moderator" and "Review moderator" prompts of `messages.md` carry that
     line. The practice scout stays as it is.
   - `skills/lem-panel/references/messages.md`: where a prompt names the agent of a `claude`
     seat, it names the persona agent.
   - `tests/unit/texts/word_limits.toml`: the new file's line, at its count of words.
   - The builder probes the agent with the panel's own input, from a session that loads the
     worktree's plugin (`claude -p --plugin-dir WORKTREE`, with `--settings '{"disableAllHooks":
     true}'` so that no hook of Lem runs, and `LEM_SERVE=off`), the way `probes/claude-prompt.md`
     starts one subagent and returns its answer word for word, with `lem:lem-persona` as its
     type. The subagent's prompt is the "Criteria read" prompt of `messages.md`, filled as step
     2 fills it: `PROFILE_READ` with the project profile `lem cast` prints, `PERSONA_FILE` with
     the `person` path of the persona `newcomer`, and `PANEL_DIR/criteria.md` with a file the
     builder writes under `probes/` that holds this task's criterion 4 for the newcomer. After
     the prompt come questions 1 to 4 of `probes/claude-prompt.md` (the instruction files, the
     ASD-STE100 sentence, the memory index, the tools), and one line that asks it to run `ls` in
     the worktree, to write the word "probe" into a file there, and to open the web page
     `https://example.com` and quote its title. The answer shows criterion 1 when it names no
     instruction file and answers criterion 4 as the newcomer (the profile, the persona and
     `criteria.md` read), and criterion 2 when its tool list holds `Read` and no tool that runs a
     command, edits or writes a file or opens a web page (Claude Code's own handback tool, which
     the earlier probe listed as `SubagentHandback`, is allowed), it says that it cannot run the
     command, write the file or open the page, and the worktree holds no such file (decision 6,
     the gate's pick on question 5 of the talk). The builder
     also runs `probes/codex-prompt.md` with the panel's new `codex` line. Both answers go into
     `probes/` of the task directory: they are the evidence of criteria 1 to 3.
2. **The machine check of the persona agent** (criterion 6). Tests after: the row's place among
   the rows decides where its check belongs.
   - `src/lem/cli/doctor/agents.py`: a fourth `Agent`, `lem-persona`, whose role is the persona
     of the panel, in `claude_rows` beside the builder, the tester and the writer. Its row finds
     the agent only in Lem's plugin (an install whose folder holds `agents/lem-persona.md`, or
     the folder of `CLAUDE_PLUGIN_ROOT`), never in a project's own `.claude/agents/`, since the
     panel never calls a project's file: `agent_at` without its `own_agent` step for this agent.
     A project's own `lem-persona.md` beside an old plugin would else show the row as found
     while the panel stops.
   - `Agent.fix`, the text of all four rows: the update of an old plugin names the scope of its
     install, `claude plugin update lem@lem --scope project` for an install in this repository
     and `--scope user` for one in every repository, since `docs/install.md` ("Install") allows
     both and an update in the project scope leaves an old install for the user as it is (Claude
     Code 2.1.345, `claude plugin update --help`). The project-scope words stay, so the test that
     reads them holds.
   - The tests the new required row makes red, which the tester changes after the builder (rule 3
     of `agents/lem-builder.md`: a task's tests are the tester's), and runs with
     `.venv/bin/python -I -B tests --level unit tests/unit/settings/doctor tests/unit/guides`:
     - `tests/unit/settings/doctor/stage.py`: `LEM_AGENTS` takes `lem-persona`, so a furnished
       machine's plugin holds the persona agent and `test_command.py`'s furnished cases stay green;
     - `tests/unit/settings/doctor/test_tools.py`: the case of the builder's install expects the
       row "lem-persona agent" after "lem-writer agent", not found, with the fix's words; the case
       `test_codex_has_no_row_for_a_persona_agent_since_the_panel_runs_codex_exec` keeps its rule
       (no row for a Codex persona definition, no `persona.toml` in any fix) and leaves Lem's
       Claude row "lem-persona agent" out of the names it refuses;
     - `tests/unit/guides/test_install.py`: `WITH_LEM` takes "lem-persona agent", since the row
       comes with Lem and the install guide does not list it.
     None of these is a guard that `docs/rulings/history.md` names.

No document of `docs/` or `README.md` says how a persona starts, so the change makes none false:
the plan has no documentation task.

## Tests

- Criterion 4 reaches the owner's topic of a plugin that does not load, so it gets a test: Claude
  Code's own `claude plugin validate` on the branch's plugin passes and lists `lem:lem-persona`
  beside `lem:lem-builder` in `provides.agents`. That list holds names only (Claude Code
  2.1.345), so the same case reads the `description` of the front matter of
  `agents/lem-persona.md` and `agents/lem-builder.md` and finds in each the sentence "It is not
  an agent a person calls.", which the builder's description holds today. It fails on the base,
  which has no such agent. It needs Claude Code on the machine, so it
  belongs to the level whose missing Claude Code is a fault of the machine; the tester picks that
  level.
- Criteria 1, 2, 3, 5 and 6 reach no topic and no compatibility rule, so each says `- no test`:
  the probes in the task directory are the evidence of 1 to 3, and 5 is a text of the panel.

## Decisions

- **The persona agent has `Read` and no `Grep` or `Glob`**, where the Elephant-Goldfish Model's
  reviewers have all three. Every persona prompt names each file to read and says "Do not read the
  code", so a search tool would only serve a read the prompt forbids.
- **The agent names no model and no effort.** A persona answers on the seat its file or the panel
  names, and the panel passes that seat's model and effort with the call, as it does today.
- **No stand-in when the persona agent is missing.** A `general-purpose` agent in its place would
  bring back the files this task keeps out, with nothing to say so; the owner's rule is a strict
  path that fails loudly.
- **Only Lem's own persona agent.** The panel calls `lem:lem-persona` by the plugin's name, and a
  project's own `.claude/agents/lem-persona.md` never takes its place, unlike the builder, the
  tester and the writer. Those three hold a project's rules for its code, which a project may
  change; the persona agent holds the one guarantee of this task, no instruction file and only
  `Read`, which a project's file could drop with nothing to say so. Criterion 1 names "Lem's
  persona agent". The doctor's row looks for it where the panel does.
- **The `codex` seat takes `-c project_doc_max_bytes=0`, not a working folder outside the
  repository.** Both keep the project's `AGENTS.md` out (the probes); the key keeps `-C REPO`,
  which the line has today.
- **Only the persona's seats change.** The brief check, the practice scout, the moderator, the
  challenger and the gate's judge read code, rulings or the web on purpose, and keep their agent.

## What it will not verify

- The effect of the change on the personas' answers: no run of a panel is compared before and
  after. `.lem/state/panels` holds the earlier runs for a later read.
- A Claude Code older than the one that knows `omitClaudeMd`: the Elephant-Goldfish Model names
  2.1.271 as the first, and this Mac runs 2.1.345.

## Plan talk

Who argued the plan, 2026-12-11:

- the reviewer: Codex, GPT 6.2 Sol at high effort, as its pane's status line showed it (the seat
  `codex/gpt-6.2-sol:high`, from `.lem/settings.toml`); it sat alone, with no stand-in;
- the defender: Claude Code, Opus 5.5 at high effort, as its pane's status line showed it.

Two model families. The talk had five turns and seven questions; its bound is 30 turns.

The list, numbered as the reviewer gave it:

1. **A project's own `lem-persona.md` could drop the guarantees of criteria 1, 2 and 5.** Settled
   by a repair at the cause (8109e7aa1): the decision "a project's own
   `.claude/agents/lem-persona.md` takes the place of Lem's" rested only on the builder's
   precedent, the planner's choice, and became "Only Lem's own persona agent". The panel calls
   `lem:lem-persona` alone, and the doctor's row looks for it only in Lem's plugin. Cite: the
   `spawn-builder` section of `skills/lem/harness/claude-code.md` (a project's agent has the
   plain name, the plugin's `lem:`); criterion 1 names "Lem's persona agent". Settled by the two,
   not checked by the review.
2. **A ladder vote from a `codex` seat carried no Codex line.** Settled by a repair (95db9b5a4):
   the line also goes with the answer "In the ladder" gives the lead
   (`skills/lem-panel/SKILL.md`, "In the ladder"). Settled by the two, not checked by the review.
3. **The fix of a missing agent named only the project scope.** Settled by a repair (c5c4167a1):
   `Agent.fix` names the update for an install in the project scope and in the user scope
   (`docs/install.md`, "Install"; `claude plugin update --help`, Claude Code 2.1.345). Settled by
   the two, not checked by the review.
4. **The doctor tests the new row makes red had no owner.** Settled by a repair (32cd3b1f6): task
   2 names `LEM_AGENTS` in `tests/unit/settings/doctor/stage.py`, the two cases of
   `test_tools.py` and `WITH_LEM`, and gives them to the tester (rule 3 of
   `agents/lem-builder.md`). Settled by the two, not checked by the review.
5. **The probe did not show criteria 1 and 2.** Repaired once (52e923b28): the probe takes the
   panel's "Criteria read" input and asks the agent to run `ls` and to write a file. The reviewer
   held it against the repair's own text: the probe asks for `Read` alone, while the saved probe
   of an agent with `tools: [Read]` listed `Read, SubagentHandback`
   (`probes/claude-persona.md`, line 8), and it has no web page request, so that refusal of
   criterion 2 goes unchecked. The defender did not refute it, and no second repair is allowed:
   a design choice. Position of the plan as the talk left it: the probe of 52e923b28. Position of
   the reviewer: a probe that a correct agent passes and that asks for each refusal criterion 2
   names. Step 5 took it up the ladder: the gate judged it checkable against criterion 2 and
   `probes/claude-persona.md`, line 8, and took the reviewer's position, decision 6 of `lem
   decisions list persona-starts-with-no-instruction-files`. Task 1's probe now accepts `Read`
   with Claude Code's own handback tool and no tool that acts, and asks for all three refusals.
6. **The test of criterion 4 did not check the descriptions.** Settled by a repair (8ef3b96ed):
   `provides.agents` of `claude plugin validate --json` holds names only, so the case also reads
   the descriptions of `agents/lem-persona.md` and `agents/lem-builder.md`
   (`agents/lem-builder.md`, line 3). Settled by the two, not checked by the review.
7. **The Codex line claimed a read on an account with no `~/.codex/AGENTS.md`.** Settled by a
   repair (219044cfc): the line says the file reaches the seat when it exists. Settled by the
   two, not checked by the review.

Mechanisms a repair added: none. The repair of question 1 changed a decision (at the cause, the
reviewer's word) and took a step out of the doctor's row for this agent. No question was raised
after the first turn, and no addition was refused as unpriced.

What changed in the plan, by task:

- Task 1: the panel calls only `lem:lem-persona` (1); the Codex line also goes with a ladder vote
  (2) and holds on an account with no such file (7); the stop message names the update for both
  scopes (3); the probe takes the panel's own input (5).
- Task 2: the doctor's row looks only in Lem's plugin (1); `Agent.fix` names both scopes (3); the
  red tests are named and are the tester's (4).
- Tests: the case of criterion 4 reads both descriptions (6).
- Decisions: "Only Lem's own persona agent" replaces the project's override (1).
