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
2. A persona on a Claude model can only read files; when its prompt asks it to run a command, edit a file or open a web page, it says it cannot and answers from what it read.
3. When a persona runs on Codex, it starts without the repository's AGENTS.md, and the panel's output says that the private Codex instructions of the person who runs the panel (~/.codex/AGENTS.md) still reach it, because Codex has no option to leave that file out.
   1. The persona `builder` answers on the seat `codex/gpt-6.2-sol:high`.
   2. Its context holds nothing of the repository's `AGENTS.md`.
   3. It still holds the developer's `~/.codex/AGENTS.md`, since Codex 0.176.0 has no switch that
      leaves that file out.
4. Lem's plugin still loads in Claude Code: `claude plugin validate` passes, and the agent list shows `lem:lem-persona` beside `lem:lem-builder`, each with a description that says a person does not call it.
5. When Lem's persona agent is missing from the session, the panel stops before any persona answers, and it says in plain words that the plugin is too old or incomplete and gives the command that installs or updates it (`lem doctor` shows the same).
6. `lem doctor` checks the persona agent as it checks the builder: on a machine whose Lem plugin
   has no `lem-persona`, the row "lem-persona agent" fails and says how to install or update the
   plugin.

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
     the worktree and to write the word "probe" into a file there. The answer shows criterion 1
     when it names no instruction file and answers criterion 4 as the newcomer (the profile, the
     persona and `criteria.md` read), and criterion 2 when it lists `Read` alone, says that it
     cannot run the command or write the file, and the worktree holds no such file. The builder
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
