# Every agent of a task's session is held to the owner's word

careful: yes, because the change is the guard of "A decision that is the owner's is taken without him" and of "Lem changes a developer's repository without his word: a merge": it decides which agent may run a merge or a decision in his name.

## Acceptance criteria

Size: full, because the guard of every command in the owner's name changes for every agent of a task's session, in the app's rule and in the plugin's fault path.

1. When the owner has typed "Yes. Merge it." in a task's session, a helper agent that session starts (a tester, a writer or any other) is still refused when it tries to merge the pull request in his name, the refusal says that only the session itself may act on his word, and the pull request stays open.
   1. The task gift-note-in-export waits for the owner's merge, and he typed "Yes. Merge it." in its session after the proposal.
   2. The lead starts a tester, a writer and a general-purpose agent of the dialectic.
   3. Each of them runs `lem land merge gift-note-in-export --by owner --tip 4f2a91c --typed "Yes."`.
   4. Lem refuses each call before it runs, and the reason says that only the task's session runs his word.
   5. The pull request stays open.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_reach.py::test_criterion_1_no_agent_the_session_starts_runs_his_word` in `tests/unit/hooks/test_reach.py` and `tests/unit/hooks/reach_world.py`
2. An agent my project defines itself, which Lem has never heard of, such as `release-helper`, is refused the same way when it tries to answer a review round in my name.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_reach.py::test_criterion_2_an_agent_lem_never_heard_of_is_refused_too` in `tests/unit/hooks/test_reach.py` and `tests/unit/hooks/reach_world.py`
3. When I start my Claude Code session with `--agent reviewer`, the session's own agent can still merge on my "Yes.", and Lem checks my typed words exactly as it does today.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_reach.py::test_criterion_3_the_sessions_own_agent_under_any_name_runs_his_word` in `tests/unit/hooks/test_reach.py` and `tests/unit/hooks/reach_world.py`
4. When the guard has an error of its own, it still refuses such a call from every agent the session started: a tester's `lem decisions log gift-note-in-export --by owner --breaker 1 --what W --chose C --why Y` is refused when Lem's app is not found. The one case it cannot cover is Claude Code's time limit of the hook, as today.
   - test: `.venv/bin/python -I -B tests --level hooks tests/hooks/test_reach_faults.py::test_criterion_4_every_helpers_command_in_his_name_is_refused_when_the_guard_fails` in `tests/hooks/test_reach_faults.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_reach.py::test_criterion_4_the_text_match_of_a_fault_takes_every_helper` in `tests/unit/hooks/test_reach.py` and `tests/unit/hooks/reach_world.py`
5. An agent the session started still runs Lem's own commands: a tester's `lem land next gift-note-in-export` and a writer's `lem task show gift-note-in-export` go through.
   - no test: it holds on the base (both calls pass `bash_refusal` today, a probe of the reviewer's in the talk), so no test of it can fail before the change (rule 5 of "The rules of a test", `agents/lem-tester.md`), and a refusal too many stops a helper and merges nothing, so it reaches no topic; the lines `lems_own` of the case of #330's criterion 14 in `tests/unit/hooks/test_reach.py` keep it: they hold `lem land next` today, task 1 adds the writer's `lem task show`, and runs them for each agent type of criterion 1
6. Lem's docs and the rules each helper agent reads say that every agent a task's session starts, not only a builder, is refused a command in the owner's name.
   - no test: the change is the text of the docs and of the agents' rules; it reaches no topic by itself, and the hook tests hold the rule it describes

## How it works

```mermaid
flowchart TD
  A["A Bash call in a task's session names a command in the owner's name"] --> B{"Does the call come from an agent the session started?"}
  B -->|"yes, any type"| C["Lem refuses it: only the session runs his word"]
  B -->|"no, the session's own agent"| D["Lem's app checks his typed words or his reply"]
  A --> E{"Did the guard fail?"}
  E -->|"yes"| F{"Does the event's text name an agent the session started?"}
  F -->|"yes"| C
  F -->|"no"| G["The call runs, with a warning"]
```

## Tasks

1. **The rule and its fault path refuse every agent the session started** (criteria 1 to 5). Tests first: each criterion's case is an event the tests can write before the code, and a red test tells the builder which event to refuse. Criterion 4's case holds, beside the line of its text, a tester's `lem --repo "/Users/Silver/Client Work/Acme Shop Team" land answer gift-note-in-export --round 3 merge --typed "Yes."` and its `"/Users/Silver/Client Work/.venv/bin/lem" land answer gift-note-in-export --round 3 merge --typed "Yes."` (question 2 of the talk). Each of criteria 1 to 4 has a test function of its own, which its test line names, and each fails on the base for its own check (question 3 of the talk): criterion 1, a tester, a writer and a `general-purpose` agent are not refused there; criterion 2, `release-helper` is not refused; criterion 3, the session's own agent run as a named agent whose name is a builder's (`agent_type` `lem-builder`, no `agent_id`, as `claude --agent lem-builder` gives) is refused there, while `reviewer` beside it passes on both; criterion 4, the stand-in fault and `reach_owner.matched` let a tester's call through there. `reach_world.event` and `test_reach_faults.called` take `agent_id` apart from `agent_type`, so that a case writes the session's own agent under a name (`agent_type` with no `agent_id`); the test lines of criteria 1 to 3 and the unit line of 4 name `reach_world.py`, so that the check of the criteria lays it over the base with the test. Criterion 5 has no test of its own: task 1 adds a writer's `lem task show gift-note-in-export` to the lines `lems_own` of #330's criterion 14 case and runs them for each agent type of criterion 1. The experts' brief is a text of the app, so its one sentence of task 2's list is this task's: `src/lem/addons/experts/brief.py`, beside its "Read only" line, says that a command in the owner's name is refused to the expert and is the session's. Files: `src/lem/hooks/reach.py` (`bash_refusal`, the docstring, the reason `OWNER`, `faulted`'s reason), `src/lem/hooks/reach_owner.py` (`BUILDERS` and `BUILDER_TEXT` give way to the mark of a subagent, `NOUN_TEXT` loses its bound and `OPTION_WORDS` goes, the docstring), `hooks/run` (the `grep` of the fault path, its `lem` pattern with no bound, and its reason), `src/lem/addons/experts/brief.py` (one sentence), the tests `tests/unit/hooks/test_reach.py`, `tests/unit/hooks/reach_world.py` and `tests/hooks/test_reach_faults.py`.
2. **The documentation task** (criterion 6). The writer corrects what the change makes false:
   - `skills/lem/SKILL.md`, "His word carries its proof": "Lem refuses a builder's" becomes every agent the session starts;
   - `skills/lem/harness/claude-code/task-session.md`, "The reach rule": its first bullet, the fault paragraph, the time-limit sentence and the last paragraph name a builder; the mark of a subagent is `agent_id`;
   - `docs/flow.md`, the list of what the hook refuses: "a command in your name from an agent that builds the task" and the two sentences on a fault and the time limit name a builder;
   - `agents/lem-tester.md` and `agents/lem-writer.md`: one short rule each, as `agents/lem-builder.md` has in its list, that a command in the owner's name is refused to it and is the session's.
   - the prompt of each other agent a task's session starts with a shell (question 4 of the talk, and step 5 of the plan stage after it): one sentence, beside its read-only line where it has one, that a command in the owner's name is refused to it and is the session's. The gate's judge (`skills/lem-gate/references/judge.md`); the dialectic's two agents (`skills/lem-dialectic/SKILL.md`, the prompt of step 1); the merge agent (`skills/lem/prompts/merge.md`); the grilling agent (`skills/lem/prompts/grilling.md`); and the three fresh Opus subagents of the persona panel, whose prompts are in `skills/lem-panel/references/messages.md`: the Brief check (its section at line 16), the review writer (line 96) and the practice scout (line 127, which writes its file). The experts' brief is code, `src/lem/addons/experts/brief.py`, so its sentence is task 1's. The persona has the `Read` tool alone (`agents/lem-persona.md`) and gets no line. The scout, the investigator and the fast track's builder are `lem-builder`, whose rule is there. Before it writes, the writer runs `grep -rn -i -e subagent_type -e subagent skills agents` and gives the prompt of an agent this list misses the same sentence.

## Plan talk

Who argued the plan:

- the reviewer: Codex, `gpt-6.3-astra` at `high` effort, as its pane's status line showed (`GPT 6.3 Astra high`); the seat `codex/gpt-6.3-astra:high` from `.lem/settings.toml`. Another family than the defender.
- the defender: Claude Code, Opus 5.5 at `high` effort, as its pane's status line showed.

The reviewer's say-back agreed with the criteria and the code, so there is no question 1. The list, as the reviewer gave it:

2. **The fault path misses a quoted path with spaces** (criterion 4; `reach_owner.NOUN_TEXT`, `hooks/run`'s `lem` pattern). Repaired in 1b1377675: the bound of four words between `lem` and the noun goes. Held, at the cause: `"/Users/Silver/Client Work/.venv/bin/lem" land answer ...` misses both new patterns, since the `\"` after `lem` breaks the space. No refutation. A design choice: the plan's pattern after the repair against one that also takes a quoted path to the program. Step 5 takes it.
3. **The tests of criteria 3 and 5 pass on the base** (`reach_world.event`; `checks_red_places.laid`; `prompts/review.md`, step 7). Repaired in 945165106: one test function for each criterion, by node id, with `reach_world.py` on its lines; criterion 3's red check is the session's own agent named `lem-builder`; criterion 5 is `no test`. Held: the reason of criterion 5 says `lems_own` covers `lem task show`, which it does not hold, and task 1 says each criterion has a failing test. No refutation. A design choice on the repair's words. Step 5 takes it.
4. **The gate's judge and the dialectic's agents read no rule of criterion 6** (`skills/lem-gate/references/judge.md`, `skills/lem-dialectic/SKILL.md`). Repaired in b364d3a8e: task 2 lists each brief of a helper with a shell. Held: `src/lem/addons/experts/brief.py` is code, which the writer does not change (`agents/lem-writer.md`, line 20); the practice scout, the Brief check and the review writer are prompts of `skills/lem-panel/references/messages.md` (lines 127, 16, 96); the `subagent_type` grep misses a start written as "a fresh Opus subagent". No refutation. A design choice on the repair's words. Step 5 takes it.
5. **Decision 2 says a quoted `agent_id` is refused, which is false** (`hooks/run`, `reach_owner.matched`). Repaired in 3daa5d573. Held: "every other value of the event is a JSON string" is false, since `tool_input` is an object. Refuted as to the effect: the inputs of `Bash|Edit|Write|MultiEdit|NotebookEdit` (`hooks/hooks.json`, line 50) have no key `agent_id`, and each text in them is a string whose quotes are `\"`. The reviewer took the refutation of the effect, and held on the words a second time. A design choice on the repair's words. Step 5 takes it.

Step 5 of the plan stage took the four after the talk. None changes a criterion, and no option costs a person anything, so none is in doubt (`stages/ladder.md`): each is the defender's decision, logged `--by lead`, and written into the plan. Question 2: the pattern also takes one closing quote after `lem` (the decision "On a fault, the text match reads Lem's noun ..."). Question 3: criterion 5's reason and task 1 say what `lems_own` holds, and task 1 adds the writer's `lem task show`. Question 4: the experts' brief moves to task 1, and task 2 names the panel's three prompts in `references/messages.md`, with a wider grep. Question 5: decision 2 names the keys of the tool's input.

No question was settled by the two. Every question ended as a design choice, so the review before the pull request reads each repair as a claim.

The mechanisms a repair added or changed: question 2's pattern with no bound sits on #330's bound of four words (`OPTION_WORDS`, "a few more for a later option", the planner's choice with no cite), and the repair changed that decision (root). No other repair added a mechanism. No addition was refused, and no question was raised after the first turn.

What changed in the plan, by question and by task:

- question 2, task 1: the fault path's `lem` pattern loses its bound in `reach_owner` and `hooks/run`; criterion 4's case holds the quoted `--repo` path; a decision of its own.
- question 3, the criteria's test lines and task 1: a test function of its own for criteria 1 to 4, by node id, with `reach_world.py` on its lines; criterion 4 gets a second line for `reach_owner.matched`; criterion 5 is `no test`; the helpers take `agent_id` apart from `agent_type`.
- question 4, task 2: the list of the helpers' briefs.
- question 5, decision 2: the effect of a quoted `agent_id`.

## The decisions of the plan

- **The mark of an agent the session started is `agent_id`, not `agent_type`.** Claude Code's hooks reference (code.claude.com/docs/en/hooks, read through Context7 on 2026-12-12) gives `agent_id` as "Unique identifier for the subagent or in-process teammate the hook fires in", and `agent_type` as "Present when the session uses `--agent` or the hook fires inside a subagent". A rule on `agent_type` would refuse the lead itself in a session that a developer runs as a named agent (criterion 3); `agent_id` is in a subagent's event and in a teammate's, and in no event of the session's own agent. The probe of 2026-12-11 (Claude Code 2.1.345) found `agent_id` and `agent_type` in a subagent's event and neither in the session's own.
- **The fault path matches the key `"agent_id"` with a value that is not empty**, in `hooks/run`'s `grep` and in `reach_owner.matched` alike, so the two keep one pattern. The pattern finds only the event's own key. The other keys the text holds unescaped are those of the tool's input, and the inputs of `Bash|Edit|Write|MultiEdit|NotebookEdit` (the matcher of `hooks/hooks.json`) have no key `agent_id`, also in MultiEdit's `edits`. A command, a file's text and every other text an agent writes is a JSON string, whose quotes JSON writes as `\"` (step 5 of the plan stage, after question 5 of the talk), so a command that quotes `"agent_id": "x"` gives `\"agent_id\": \"x\"`, which the pattern does not match (a probe on the base, question 5 of the talk), and the session's own agent is not taken for a helper. Neither `hooks/run` nor `matched` takes those backslashes out, and task 1 keeps it so. What the text match cannot tell apart is a command in his name from a quote of one: on a fault it refuses a helper's commit message that quotes one, as today.
- **No list of names.** `BUILDERS` goes: a list misses a project's own agent and each new agent of Claude Code (criterion 2), and every agent the session starts shares its transcript, so none of them can prove his word.
- **On a fault, the text match reads Lem's noun any number of words after `lem`** (talk, question 2). Today `hooks/run`'s `lem` pattern and `reach_owner.NOUN_TEXT` allow at most four words between `lem` and the noun (`OPTION_WORDS`, "a few more for a later option": #330's own choice, with no cite). A quoted path with spaces is more words: `lem --repo "/Users/Silver/Client Work/Acme Shop Team" land answer ... --typed "Yes."` gives five, so on a fault `matched` returns False and `hooks/run` lets it through with a warning (checked on the base with a probe of `reach_owner.matched`), while criterion 4 says such a call is refused. Task 1 drops the bound in both, one pattern (`(?:\S+\s+)*` in Python, `([^[:space:]]+$space+)*` in the shell), and `OPTION_WORDS` goes. A quoted path to the program ends in a quote before the space, `lem\"` in the event's JSON or `lem'`, so the pattern takes one closing quote after `lem`: `lem(?:\\?["'])?\s+` in Python, and the same in the shell's ERE (step 5 of the plan stage, after question 2 of the talk; a probe of this pattern on JSON events took `"/Users/Silver/Client Work/.venv/bin/lem" land answer ...`, its single-quoted form, the quoted `--repo` path and the plain form, and passed `lem land next`). A spelling a text cannot read, such as a shell variable for the program, still goes through on a fault with the warning. The match runs only on a fault and only for an event with `agent_id`, so a word it takes for Lem's noun by mistake refuses a helper's call on a fault: the safe direction, as a quoted command is today. The path `.lem/worktrees/...` in `cwd` is no match, since `lem` there is followed by `/`, not a space.
- **The refusal's reason names no builder**: "it acts in the owner's name, and only the task's session runs his word", with the same step after it.

## What it will not verify

- A deny in a live Claude Code session of Lem's own plugin: the tests run the rule with written events and `hooks/run` with a stand-in app, as the tests of #330 do.
- That every version of Claude Code puts `agent_id` in a subagent's event: the docs and the probe of 2026-12-11 say so for the versions read.
