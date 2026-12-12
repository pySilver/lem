# Lem's subagents keep their cache for an hour

careful: no, because the change adds one environment word to the launch line of a task's session that Lem already writes; it writes no file of the developer's, pushes nothing and changes no record, check or review, so it reaches none of the topics of `flow.topics`.

## Acceptance criteria

Size: full, because the request came complete and takes the standard track with no interview; the change is one plain line, so the fast track would have fit.

1. A builder, a tester or a writer that a task's session starts keeps its prompt cache for one hour, so that a wait of 14 minutes for a test run costs no new cache write.
   1. `lem session open report-dates` opens the task's session.
   2. Its lead starts a builder, and the builder runs `lem fence -- TEST`.
   3. The test run waits 14 minutes for a place at the gate.
   4. The builder's next request reads its cache: the cache entries of its requests are 1-hour entries in its transcript (`ephemeral_1h_input_tokens`), not 5-minute entries.

## How it works

Claude Code 2.1.346 (the binary on the owner's Mac, read 2026-12-12) reads the environment variable `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL`, `5m` or `1h`, for "everything outside the main conversation: subagents, workflows, background and helper requests". It takes precedence over the settings key `subagentPromptCacheTtl`. With neither set, the TTL is automatic: 5 minutes, unless `ENABLE_PROMPT_CACHING_1H=1`.

Every task session Lem opens starts from one launch line, `launch_words` in `src/lem/adapters/claude_launch.py`, which `harness_claude.launch` joins for `lem session open` and each hand-over. That line already sets `LEM_TASK=SLUG` the same way, and every builder of the session inherits it. The change puts `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL=1h` beside it.

## Tasks

1. **The launch line sets the 1-hour cache for subagents.** Serves criterion 1. Files: `src/lem/adapters/claude_launch.py` (the word in `launch_words`, and its docstring). The builder also runs a probe that shows the cache entries of a subagent under the new word and without it, from the Claude Code transcript, and writes its output into its report. Tests after: criterion 1 takes no test (below), so the tester has nothing to write.
2. **The documentation task: the harness file names the new word.** `skills/lem/harness/claude-code/task-session.md`: its launch line under "A task's own session" lacks the new word, and that part says what the line sets; add the word and one sentence of why, with its source and date (the measurement in `.claude/reviews/2026-12-12/cache-and-gate/results.md`). No page of `docs/` names the launch line or the cache.

## Decisions

- The word goes on the launch line of every task session, with no key of the settings. It rests on the owner's pick of 2026-12-12 and on the line already pinning the model and the effort of Lem's own sessions.
- The word overrides a developer's own `subagentPromptCacheTtl` in Lem's task sessions only; his other sessions keep it.
- The plan talk's pair, the merge agent and the review tool's agents start by other lines and keep their TTL: the ask names the builders, the tester and the writer.

## Not verified

- That the misses after a wait go down across many tasks: the count with the scripts of `.claude/reviews/2026-12-12/cache-and-gate/` reads that after tasks ran on the release that carries this change.
- The cost in the plan limit: the 1-hour write costs 2x the input price and the 5-minute one 1.25x (Opus 5.5 API ratios); how the plan limit counts them is not measured.
