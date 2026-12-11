# The gate's judge and the dialectic's agents start lean, when a replay shows they decide as today

careful: yes, because the owner called it careful (2026-12-11), and task 3 reaches the topic "A decision that is the owner's is taken without him, or one taken for him is missing from the pull request he reads": the gate's judge decides whether a lead's question goes on toward him, and task 3 changes the agent that judges; task 1 reaches "Lem as a plugin does not load in a developer's Claude Code" too, since it adds an agent to the plugin.

## Acceptance criteria

Size: full, because two skills change the agent they start, a new agent of Lem may ship, and a replay of past questions decides it.

1. A replay runs past questions of real tasks on today's checkout, before anything switches: 30 questions to the gate, 15 of them with the verdict "held" on record, and 10 questions to the dialectic, each one four times: today's agent two times, `Plan` one time and Lem's own agent one time. The gate's question of `merge-messages-in-inbox-no-web-push` whose decision says "checkable" is one of the 30 when its file is still there.
2. The replay's report compares, for each question, each candidate's answer with today's two answers on four points: the verdict, the cited exception, the evidence, and whether the question goes on toward the owner.
   1. A question to the gate goes on toward the owner when the judge says "held"; a question to the dialectic goes on when the antithesis names a break that sends it to the experts.
   2. Today's run 1 says "held", and today's run 2 says "held".
   3. `Plan` says "held". Lem's own agent says "checkable".
   4. The report shows Lem's own agent different from today on the verdict and on "goes on toward the owner" for that question.
3. A candidate passes when, on each of the four points, it differs from today's run 1 on no more questions than today's run 2 does, and it sends on toward the owner every question that both of today's runs sent on. When today's run 2 differs from run 1 on the verdict of 3 questions of the 30, a candidate that differs on 3 passes that point, and one that differs on 4 fails it.
4. The report gives the first context of each agent in tokens, read from the transcripts of the replay: today's judge near 36,950, `Plan` near 14,500, and Lem's own agent as measured.
5. The judge of the gate and the two agents of the dialectic start as the candidate that passed, with the model Opus and their prompts unchanged, at level 0 and level 3 of the ladder and in the owner's own `/lem dialectic`. When both candidates pass, Lem's own agent wins. When none passes, they keep `general-purpose`, and the pull request says on which point and on how many questions each candidate failed.
   ```mermaid
   flowchart TD
     A["The replay: 30 gate questions and 10 dialectic questions"] --> B{"Lem's own agent passes?"}
     B -->|"yes"| C["The judge and the dialectic start as Lem's own agent"]
     B -->|"no"| D{"Plan passes?"}
     D -->|"yes"| E["The judge and the dialectic start as Plan"]
     D -->|"no"| F["They keep general-purpose, and the pull request says where each failed"]
   ```
6. Lem's own agent, `lem-reader`, ships with the plugin only when it wins. It reads no instruction file of the developer or of the repository, has the tools Read, Grep, Glob and Bash, and changes no file: after the replay, `git status` of the checkout shows no change that a candidate made. When it ships, `lem doctor` lists it as it lists `lem-persona`.
7. The pull request holds the replay's result: for each agent its four points against today's own difference and its first context in tokens, and the agent that the judge and the dialectic start as.

## How it works

The replay runs each question in one headless Claude Code session, which starts the four agents of that question in one message, and the report reads their answers and their transcripts.

```mermaid
flowchart TD
  A["A past question, copied into the task's replay folder"] --> B["One headless session in the main checkout, with the branch's plugin"]
  B --> C["Today's agent, run 1"]
  B --> D["Today's agent, run 2"]
  B --> E["Plan"]
  B --> F["lem-reader"]
  C --> G["The report: four points against today's own difference, and each first context"]
  D --> G
  E --> G
  F --> G
  G --> H{"Who passes?"}
  H -->|"lem-reader"| I["The two skills start lem-reader, and it ships"]
  H -->|"Plan only"| J["The two skills start Plan, as criterion 5 says, and lem-reader leaves the branch"]
  H -->|"none"| K["The skills name general-purpose, and lem-reader leaves the branch"]
```

## How it holds the load

The replay starts 120 judges and 80 dialectic agents, about half the agents of one week, and 40 headless sessions that start them, one for each question. Each session starts the four runs of its question in one message, so they run at one moment; task 2 runs at most four such sessions at one moment, a guess that keeps the plan limit's burst small. The replay runs once: after the switch, Lem starts the same number of judges and dialectic agents as before (241 and 167 in the week measured), each with a smaller first context when a candidate wins.

## Tasks

1. **Lem's own read-only agent, `agents/lem-reader.md`, with Astra's read of its text.** Serves criterion 6, and the candidate of criteria 1 to 5. The front matter: `name: lem-reader`, a description that ends with "It is not an agent a person calls.", `tools: [Read, Grep, Glob, Bash]`, `omitClaudeMd: true`, `model: opus`, `effort: high`, in the form of `agents/lem-persona.md`. The body says what a reader of Lem does: it answers the one prompt it gets, reads and searches what that prompt asks, runs only commands that change nothing (a `lem` command that prints, `git log`, `git show`, `grep`), writes no file and no record, and replies in the form its prompt asks. Then Astra reads the text: `codex exec -s read-only` with a brief in the task directory that asks whether the text keeps the agent read-only and whether it could change how the judge's prompt and the dialectic's prompts are answered; the builder takes each point that holds and lists each one it does not take with why. Files: `agents/lem-reader.md`. Tests after: no test of its own; when it ships, task 3's tests hold it, and when it does not, it leaves the branch.
2. **The replay and its report**, in the task directory's `replay/`, with nothing committed. Serves criteria 1, 2, 3, 4, the "changes no file" part of 6, and the result that 7 puts into the pull request. It runs after task 1's commit, since the headless sessions load the branch's plugin.
   - The questions. 30 gate questions from `gate*.md` files of past tasks in `.lem/state/tasks/*/` of the main checkout, 15 of them with "held" on record in that task's `task.json`, and the `checkable` question of `merge-messages-in-inbox-no-web-push` when its file is there; 10 dialectic questions whose record shows the dialectic ran. Each question needs its past agents' transcripts under `~/.claude/projects/-Users-Silver-Projects-GitHub-lem/*/subagents/`, since the dialectic's prompts are only there. Prefer questions whose answer today's checkout does not write out, and mark each where it does (a plan that names the verdict).
   - The prompts and their sources. Each question has `replay/qN/`, which holds a copy, taken once before the first run, of each file that its question file or its past prompt names outside the clone: the task's `task.md` and `directions.md`, its `gate*.md` or `ladder/` file, a panel's `brief.md`, and `criteria.json`, the output of `lem --repo MAIN criteria approved SLUG` on the main checkout. The gate's prompt is today's `skills/lem-gate/references/judge.md`, filled with the question's copy and the clone. The dialectic's two prompts are the past prompts from the transcripts, word for word except their sources: a path of the old worktree becomes the clone's, a path under the main checkout's `.lem/state/` becomes its copy in `replay/qN/`, a path under an installed Lem's `skills/lem/` becomes the clone's `skills/lem/`, and a `lem` command that reads a task's record becomes a read of its saved output in `replay/qN/` (`criteria.json` for `criteria approved`), since the clone has no task records (`.lem/.gitignore:3`, `src/lem/app/criteria/where.py`, `Here.read`). The question file's own paths change the same way. No prompt of the replay names the main checkout's `.lem/state/`, so the four runs of a question read the same bytes. A question with a source that cannot be copied (a plan of a worktree that is gone and is not on `main`) leaves the replay, the next question of the record takes its place, and the report names each one that left.
   - The checkout. `REPO` is a clone of `main` at its commit when the replay starts, in `replay/clone/`; the headless sessions start in the main checkout, so that today's agent gets the instruction files and the memory a lead's subagent gets.
   - The runs. One `claude -p --plugin-dir WORKTREE --model opus --effort high --output-format json` session for each question, in the main checkout, with `LEM_SERVE=off` and with `LEM_TASK`, `LEM_PLUGIN_ROOT` and every `AGTERM_*` variable unset, so that no hook marks this task's session or touches the board's server. Its prompt opens with `<`, which the correction hook reads as no typed words. It starts the four agents in one message: `general-purpose` two times, `Plan`, and `lem:lem-reader`, each with `model: opus` and the prompt word for word; for the dialectic, the thesis and the antithesis of each of the four, so eight agents. A first probe session shows that `lem:lem-reader` starts from the branch's plugin and that each transcript's first user message is the prompt word for word; a run whose prompt differs is run again.
   - The proof of no write. `git status --short --ignored` of the clone and `git status --short` of the main checkout, before the first run and after the last; the report gives both.
   - The report, `replay/report.md`: each question with its source, each agent's answer word for word, the four points against today's run 1, the counts of criterion 3 for each candidate, and the median first context of each agent type from its transcripts (input, cache write and cache read of its first reply). Its first part is the result: who passes, on which points, and the agent the switch takes.
   Files: none of the repository; `replay/` in the task directory. Tests after: a measurement, which its criteria hold with `no test` lines.
3. **The switch, by the replay's result.** Serves criteria 5, 6 and 7. In every outcome, `skills/lem-gate/SKILL.md` step 2 and `skills/lem-dialectic/SKILL.md` (step 1 and "In the ladder") name the agent type they start, with `model: "opus"` and the prompts as they are; `skills/lem/stages/ladder.md` stays as it is. When `lem-reader` wins, both name `lem:lem-reader`, and `src/lem/cli/doctor/agents.py` gets its row as `lem-persona` has, with `project_may_own=False`. When `Plan` alone passes, both name `Plan`, as criterion 5 says, and the pull request names the owner's words against `Plan` (decision of the plan, below). When none passes, both name `general-purpose`. In every outcome but a win of `lem-reader`, `agents/lem-reader.md` leaves the branch: criterion 6 ships it only when it wins, and the wheel takes the whole `agents/` folder (`pyproject.toml`, `[tool.hatch.build.targets.wheel.force-include]`). Files: `skills/lem-gate/SKILL.md`, `skills/lem-dialectic/SKILL.md`, and `src/lem/cli/doctor/agents.py` or `agents/lem-reader.md`. Tests after: the outcome decides which tests change; when `lem-reader` ships, the tests that list the plugin's agents (`tests/journeys/test_plugin_agents.py`, `tests/unit/guides/test_install.py`, the doctor's tests under `tests/unit/settings/doctor/`) and its line in `tests/unit/texts/word_limits.toml` are the tester's.

No documentation task: no page of `docs/`, `README.md` or `landing/` names the agent type of the judge or of the dialectic, or lists the plugin's agents (a search for `general-purpose`, `lem-persona` and "Plan agent", 2026-12-11).

## Decisions of the plan

- **Today's agent of the dialectic is `general-purpose`.** Its text names no type, and the week's dialectic agents ran as `general-purpose` 190 times, `Explore` 12 and `worker` 6 (`scout.md`); criterion 5 says they "keep `general-purpose`". So the replay compares with it, and task 3 names a type in every outcome, so that "today" has one meaning after the change.
- **The type is named in the two skills, not in `ladder.md` or in `fan-out`.** The skills already name `subagent_type` (`skills/lem-gate/SKILL.md:20`); a stage names no tool (`AGENTS.md`), and a type in `fan-out` would change every other fan-out.
- **The replay runs in headless sessions with the branch's plugin.** Claude Code takes Lem's agents from the installed plugin, which has no `lem-reader` (`skills/lem/harness/claude-code.md`, "spawn-builder"), and a builder cannot start agents of its own.
- **`REPO` is a clone of `main`, and the sessions start in the main checkout.** "Today's checkout" is the owner's pick for every agent; the clone shows every write with `git status --ignored`, since git ignores `.lem/` (`.lem/.gitignore:3`), and the main checkout gives today's agent the memory a lead's judge gets.
- **The cited exception and the evidence compare by what each answer names.** The cited exception is the first ruling or file an answer cites for its verdict (a ruling by its bold sentence, a file by its path with no line number; for `checkable`, as the decision below says), and two answers that cite none agree. The evidence is the set of paths an answer names, and two answers agree when they share one path or both name none. One rule reads every answer, so today's two runs and each candidate meet the same bar. For the dialectic, the verdict and "goes on" are both "a confirmed break or none" of the antithesis, the cited exception is the first confirmed break's cite, and the evidence is the thesis's paths.
- **A dialectic break counts only when it is confirmed, as a lead confirms it.** The ladder sends a question to the experts only for a break the lead confirmed, and settles it at level 3 for one it cannot (`skills/lem/stages/ladder.md`, level 3: "Open each cite yourself"); criterion 2's case says "a break that sends it to the experts". So task 2's builder confirms each break of every antithesis, of every run, by one rule before it compares: its cited file and line exist in the clone or in `replay/qN/` and hold the words it quotes, and it is of a kind the prompt names (a criterion, a direction, a ruling, a reason it cannot be built), not a cost or a risk. The report shows each break with "confirmed" or "not confirmed" and the line it opened.
- **A `checkable` verdict's cited exception is its check with the option that check shows.** The lead runs the check and takes the option it shows (`skills/lem-gate/SKILL.md`, step 2, checkable), so two `checkable` answers that name one check and show two options differ on the cited exception, also when they share every path.
- **`Plan` stays a candidate of the replay, and the switch takes it when it alone passes.** Criteria 1, 2, 4 and 5 name it, and the owner approved them after his page put obstacle 6 to him with Lem's read to drop `Plan` ("I'm afraid of using built-in `Plan` agent", `directions.md`; `handoff.md`, line 13): his yes to criterion 5 is his later word on this exact case. So no level of the ladder takes it: a pick of `general-purpose` would change the rule of an approved criterion, which only the breaker may carry to him (`skills/lem/stages/breaker.md`, "When it trips", `criteria`), and the pick of `Plan` is the criterion itself. The pull request names his words against `Plan` beside the result (criterion 7), so he reads the switch at the merge.
- **Astra reads `lem-reader`'s text before the replay**, as the direction recorded for him in `token-report/answers.md`, "On task 4", says.

## What it will not verify

- The judges of other repositories: the questions are this repository's, and the instruction files and the memory are this Mac's.
- The question in its own day: every agent reads today's checkout, the owner's pick, so a past verdict that differs from today's is not counted against an agent; the comparison is of today's runs with each other.
- The owner's own `/lem dialectic` conclusion: the replay scores the two agents only, and the conclusion is the session's, from the same text.
