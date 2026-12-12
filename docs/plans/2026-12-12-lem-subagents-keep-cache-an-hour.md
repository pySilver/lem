# Lem's subagents keep their cache for an hour

careful: no, because the change adds one key to the frontmatter of three agent files that Lem ships; it writes no file of the developer's, yields to his own cache setting, pushes nothing and changes no record, check or review, so it reaches none of the topics of `flow.topics`.

## Acceptance criteria

Size: full, because the request came complete and takes the standard track with no interview; the change is one plain line, so the fast track would have fit.

1. A builder, a tester or a writer that a task's session starts keeps its prompt cache for one hour, so that a wait of 14 minutes for a test run costs no new cache write.
   1. `lem session open report-dates` opens the task's session.
   2. Its lead starts a builder, and the builder runs `lem fence -- TEST`.
   3. The test run waits 14 minutes for a place at the gate.
   4. The builder's next request reads its cache: the cache entries of its requests are 1-hour entries in its transcript (`ephemeral_1h_input_tokens`), not 5-minute entries.
   - no test: the change reaches no topic of flow.topics and no compatibility rule; the probe of task 1 (reports/01-agent-files.md) shows it once

## How it works

Claude Code's prompt-caching page (code.claude.com/docs/en/prompt-caching, read 2026-12-12 in the owner's other session) says that a subagent gets the 5-minute TTL, also on a subscription, and names three controls: the settings key `subagentPromptCacheTtl`, the variable `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL`, and `experimental: {cacheTtl: "1h"}` in an agent file's frontmatter. The frontmatter key holds for that one agent, only when no subagent setting or variable is set, from Claude Code 2.1.248, and not while a subscription draws on usage credits. `FORCE_PROMPT_CACHING_5M=1` beats all three.

Lem ships its builder, tester and writer as `agents/lem-builder.md`, `agents/lem-tester.md` and `agents/lem-writer.md`, whose frontmatter already sets their model and effort. The change adds the cache key there, so the three agents keep their cache for one hour wherever a session starts them, in every repository, and a developer's own setting still wins.

A first build put `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL=1h` on the launch line of a task's session (commit 0ff5ee8cf). Task 1 reverts it: that variable reached every subagent of the session and overrode a developer's own `subagentPromptCacheTtl` (decision 4).

The change puts none of `FORCE_PROMPT_CACHING_5M`, `CLAUDE_CODE_PROMPT_CACHE_TTL` or `ENABLE_PROMPT_CACHING_1H` into an environment: revmux 0.5.0 gives its claude children `FORCE_PROMPT_CACHING_5M=1` unless its own environment holds one of them (umputun/revmux#82).

## Tasks

1. **The three agent files set the 1-hour cache.** Serves criterion 1. Files: `agents/lem-builder.md`, `agents/lem-tester.md`, `agents/lem-writer.md` (the frontmatter key), and the revert of commit 0ff5ee8cf (`src/lem/adapters/claude_launch.py`). The builder runs a probe that shows the cache entries of an agent with the key and of one without it, from the Claude Code transcripts, and writes its output into its report. Tests after: criterion 1 takes no test (below), so the tester has nothing to write.
2. **The documentation task: the harness file names the key.** `skills/lem/harness/claude-code.md`, "spawn-builder": it says the agent's frontmatter sets the model and the effort; add the cache key and one sentence of why, with its source and date (the measurement in `.claude/reviews/2026-12-12/cache-and-gate/results.md`, and the prompt-caching page). No page of `docs/` names the cache.

## Decisions

- The key goes into Lem's three agent files, with no key of Lem's settings and no variable on a launch line (decision 4): it reaches only the agents the ask names, and a developer's own `subagentPromptCacheTtl` or variable still wins.
- A project's own `.claude/agents/lem-builder.md` (or tester, or writer) replaces Lem's, and keeps whatever cache its own file says.
- The plan talk's pair, the merge agent, the persona agent and the review tool's agents keep their TTL: the ask names the builders, the tester and the writer.

## Not verified

- That the misses after a wait go down across many tasks: the count with the scripts of `.claude/reviews/2026-12-12/cache-and-gate/` reads that after tasks ran on the release that carries this change.
- The cost in the plan limit: the 1-hour write costs 2x the input price and the 5-minute one 1.25x (Opus 5.5 API ratios); how the plan limit counts them is not measured.
- The key's name has `experimental` in it, and a later Claude Code may change it.
