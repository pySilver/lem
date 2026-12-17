# Claude Code: ask-merger

A part of `../claude-code.md`, read when a landing starts the merge agent.

## ask-merger

One agent on the `result.seat` that `lem land merge-review SLUG` prints, whatever its `agent`:
`seat` is the line as written, which `lem seat show SLUG merger` prints too, the fallback's after
a `lem seat failed` that gave a stand-in. Before each start, a retry on the same `BRIEF` too,
compare the `seat` of `lem seat show SLUG merger` with the dispatch's: `lem seat run` opens the
first, and the record credits the reply to the second. When they differ, run `lem land
merge-review SLUG` again for a fresh dispatch on the seat in use. Check the dispatch's seat
against Constraints before each start. If a new limit rules out the stand-in, follow `SKILL.md`
on the owner's word to retry (`lem seat again SLUG --stand-in merger`). After that retry run
`lem land merge-review SLUG` again and check the new dispatch before you start the agent.

`BRIEF` is the path the `next` of `lem land merge-review SLUG` names
(`paths`), the brief's `result.brief`, named by the proposed tip, the base the read is against,
the round and the dispatch (`merge-brief-TIP-BASE-ROUND-N.md` in the task directory); `ANSWER` is
the file beside it whose name says `answer` in the place of `brief`
(`merge-answer-TIP-BASE-ROUND-N.md`). Give the agent that `BRIEF` and no other: a brief of a later
base is another read. Start it with the `Bash` tool, `run_in_background`:

```bash
lem seat run SLUG merger --brief BRIEF --report ANSWER
```

Lem starts the seat's agent, model and effort in the task's worktree, read-only. It reads the
main checkout too, which holds the task folder, and Lem's root, which holds its standing text, and
its brief gives what a `lem` command would print, so it runs none. A Claude merge agent gets the
file tools and a shell in Claude Code's sandbox, which writes no file of the worktree, of its git
folder, of the common git folder, of the main checkout or of Lem's root, so that no `git branch -f`
of it moves a branch; a Codex one runs in Codex's read-only sandbox. Not a subagent of the
`Agent` tool: its Bash has no sandbox, and the reach rule lets an agent you start write the task's worktree and move
the task's branch. The command writes the agent's reply into `ANSWER`, unless the agent wrote that
file in its run, and prints it as its reply.

**When the merge agent's agent gives an error**, `lem seat run` exits 1 with the code `seat-run`,
and its `why` holds the agent's own words. Use the kind from `second-opinion.md` (`missing`,
`login`, `tokens`, `usage-limit`, `model`): `could not start` with no such file, or the agent's own
message of no login, no tokens or a usage limit, or a model it does not know. A slow merge agent
is no error: wait for it. Such an end is no review: record nothing of it with `--file`.
Apply "The fallback check" of `second-opinion.md` with the merger's current limits in
Constraints. Under a limit add its `--only-fallback` to this command:

```bash
lem seat failed SLUG merger --seat "LINE" --error KIND --said "ITS WORDS"
```

`LINE` being the dispatched seat's `seat` string, and `ITS WORDS` the agent's
line of the error. Its `result` names the fallback that stands in for the merger from now on
(`blocked` false, and its `seat`): say its `say` in one line, then run `lem land merge-review SLUG`
again. It starts a new dispatch on the fallback's seat, with a brief of its own whose facts name
the stand-in. Start the agent with that dispatch's seat, brief and reply command: the reply of the
dispatch that failed is refused. Or its `blocked` is true: the task
is held `blocked` with the seat and the error, and "Waits for you" shows it; its pull request
stays open. Mark this session as waiting for the owner (`mark-waiting`) first, then say its `say`
in one line, the last text of your turn, and wait for his "go on": then `lem seat again SLUG`,
`lem land merge-review SLUG`, and start the agent from its dispatch.

Any other non-zero exit, or an `ANSWER` that is empty or not there, is a merge agent that did not answer: run `lem land
merge-review SLUG --no-answer --tip TIP --base BASE --dispatch N`, TIP, BASE and N as below. It counts as a reply
the step refuses: the first is refused, and the agent starts once more on the same `BRIEF` and
`ANSWER`, after the seat check above; the second end of that brief is recorded as a second
refused reply is (below), and its `next` says what follows.

Then `lem land merge-review SLUG --file "ANSWER" --tip TIP --base BASE --dispatch N`, TIP, BASE and
N being the `tip`, the `base` and the `dispatch` of the brief's `result`, which the command of its
`next` already holds. A
reply the step refuses (no verdict, or no call on a moved base) is a new start of the agent on the
same `BRIEF` and `ANSWER`, after the seat check above. A second refused reply of that brief is
recorded: on a moved base as `another round`, and on a base that did not move as a read that calls the owner, with no verdict,
so "Waits for you" shows him "Read the merge review"; start no agent again for that tip and base.
