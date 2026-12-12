---
name: lem-dialectic
description: "Lem's proof and counter-proof of one claim, by two agents. Lem's plan stage loads it; the owner calls it as `/lem dialectic`."
disable-model-invocation: true
argument-hint: '<statement to analyze>'
allowed-tools: Bash, Read, Grep, Glob, Task, AskUserQuestion
---

# Dialectic Analysis

Objective analysis of a statement by running two agents with opposing goals in parallel, then synthesizing findings.

## Process

### Step 1: Launch Parallel Agents

**CRITICAL: Both Task tool calls (`subagent_type: "general-purpose"`, `model: "opus"`) MUST be in a single message for true parallel execution.** Do NOT use run_in_background. Do NOT launch sequentially. Foreground agents in the same message run in parallel and block until both complete.

**Agent 1 (Thesis)** — find all POSITIVE evidence:
- what works well, improvements, correct patterns
- supporting facts, proof the statement is TRUE
- benefits, strengths, successful outcomes

**Agent 2 (Antithesis)** — find all NEGATIVE evidence:
- what's problematic, issues, risks, anti-patterns
- edge cases, proof the statement is FALSE
- weaknesses, failure modes, hidden costs

Both agents must provide specific file paths and line numbers when analyzing code.

Each agent's prompt also says: "Run no command in the owner's name: it is the task's session's
alone, and Lem refuses it to each agent that session starts."

### Step 2: Synthesize

After both agents complete, synthesize findings into an objective conclusion:
- weigh evidence from both sides
- identify where thesis and antithesis agree (strongest signal)
- note unresolved tensions

### Step 3: Verify

**CRITICAL** — after presenting the synthesis, verify it against actual implementation:
- read the specific files and line numbers referenced by both agents
- confirm the evidence cited actually exists in the codebase
- check the implementation flow matches the claims made
- verify the synthesis accurately reflects the actual code context
- identify any misinterpretations or missing context from agent reports
- revise synthesis if verification reveals inaccuracies

## In the ladder

A lead's level 3 of a decision in doubt (`stages/ladder.md` in the `lem` skill), when the
personas split. The statement is "OPTION is the right pick for DECISION", with the option the
personas voted for most. Step 1 only, with the same two agents
(`subagent_type: "general-purpose"`, `model: "opus"`), read-only, and the two agents answer in
this form, which the lead reads: the thesis lists what holds the option, each with its file and line; the
antithesis ends with the line `no break`, or names each break with its file and line, a break
being a criterion or a direction the option breaks, a ruling of the owner's it contradicts, or a
reason it cannot be built. A cost or a risk is no break: the personas weighed those. No
synthesis: the lead opens each cite (step 3) and applies the count.

## Use Cases

**Architecture decisions:**
```
/lem dialectic this microservice split improves maintainability
```

**Bug analysis:**
```
/lem dialectic the connection pool fixes the timeout issue
```

**Performance claims:**
```
/lem dialectic caching reduced database load by 80%
```

**Refactoring safety:**
```
/lem dialectic extracting this interface simplifies testing
```

**Code review:**
```
/lem dialectic this implementation is thread-safe
```

**Review changes:**
```
/lem dialectic review the changes in server.go
```

## Key Principles

- **Eliminate confirmation bias** — examining both sides simultaneously prevents anchoring on the first conclusion
- **Evidence-based** — agents must cite specific files, lines, and facts, not general claims
- **Verification required** — synthesis must be checked against actual code before presenting
- **Objective conclusion** — the goal is truth, not winning either side
