# Claude Code: the review tool

A part of `../claude-code.md`, read at the first round of the review tool, or when a review routes
one or checks its selected reports.

## The review tool

The review tool is `revmux:revmux`. It reads the project's lenses, prompts and profile only from
`./.revmux` at the root of the checkout, and `revmux init` writes its starter set there (config,
lenses, prompts). That folder is revmux's own: it stays there in every
project, the settings' `review` path names it, Lem never moves or links it, and the learn stage
writes a lesson into a lens, the profile or the rejected findings there.
What a profile or a lens is for: `revmux config`, run in the main checkout, prints each
profile with its `description` and its `roster` (the lenses each of its agents carries), and
each lens with its `description`. The review agent of `stages/land.md` reads that output when it
routes a review; the same lines head the files `prompts/profiles/NAME.md` and `lenses/NAME.md`.
In the starter set of `revmux init`, the profile for one small read is `focused` ("for a small or
time-boxed change": two agents), and the full set is the config's default profile,
`comprehensive`. A project with other profiles says in its `AGENTS.md` which one is its small
read. A round runs one profile (`--profile NAME`), or a set of lenses in the place of a profile's
roster (`--lenses a,b`); no run with `--lenses` was made here.
A review before a proposal runs in the main checkout, so that it reads the review folder as the
project has it, not as the change left it, with `--workdir` set to the task's worktree and
`--tasks-dir` set to the folder `reviews/` of the task directory. So the round leaves nothing in
the worktree, which the landing needs clean; revmux puts the round in `reviews/SLUG/RUN/`, and the
review agent puts revmux's output and its log beside it.
The `revmux:revmux` skill's questions to the user, its status lines and its offers after a round
are not for a review agent, which prepares the round itself, asks nobody and stops after its two
files. It runs the round through `lem land round`, never through the skill's own line of revmux.
A round's line, run with `run_in_background`: `agst lem land round SLUG
--run 01-initial --profile focused --workdir WORKTREE --tasks-dir TASK_DIR/reviews --output
OUTPUT --log LOG`, with `--lenses a,b` in the place of `--profile` for a set of lenses (the
command takes exactly one of the two). The command builds revmux's line from its own options:
`revmux --task SLUG --run 01-initial --profile focused --workdir WORKTREE --tasks-dir
TASK_DIR/reviews --no-tui`; both checkouts were clean after that line (revmux v0.2.7,
2026-11-16). `--config-dir PATH` names no project
folder: it puts PATH in the place of the user's own config folder (revmux v0.2.7, 2026-11-15).
A round runs in the background, as step 2 of the skill says, with its line wrapped in `agst`,
so that the task's session row in agterm shows `active` while the round runs. A background round
comes back to its review agent whatever its length: 92 of 92 did, the longest after 25.3 minutes
(a scan of the review agents' transcripts on one machine, 2026-11-24). A round in the foreground
does not: in a subagent, a command past the Bash tool's 10-minute limit is stopped with exit 143
and does not go on in the background (Claude Code 2.1.331, 2026-11-23). `lem land round` has no
time limit of its own: it runs until revmux ends.
`agst` is the wrapper of agterm's cookbook, `cookbook/long-commands-status/agst.sh` in
github.com/umputun/agterm, which a developer copies onto his `PATH`; agterm does not install it.
It marks the session in `AGTERM_SESSION_ID`, which the review agent's shell has from the task's
session, `active` before the command, then `completed --auto-reset` on exit 0 and `blocked
--auto-reset` on any other; outside agterm it only runs the command. revmux exits 1 when a round
reports findings (`references/output.md`, `revmux:revmux` 0.5.6), and `blocked`
says a session waits for the owner (`mark-waiting` in `../claude-code.md`). So `lem land round`
turns that exit into 0, and only a failed round (revmux's 2 or 3, a revmux not found, or a round
that ended with no word of its end) ends it with 1 and marks the row `blocked`.
The command opens an overlay on the session in `AGTERM_SESSION_ID`, the task's session, runs the
round there and hides the overlay at once; the overlay takes no focus. revmux then has a
terminal, so under `--no-tui` it sends its progress bar to the task's row in agterm's sidebar
(umputun/revmux#72, revmux v0.5.0; `lem doctor`'s row of revmux fails for an older release).
revmux runs with the environment of the review agent's shell, which the command passes on, so
its agents find their programs and keys as in that shell. Its stdout goes into OUTPUT, and its
stderr into LOG and onto the overlay's screen: the owner who opens the overlay
(`agtermctl session overlay show`, or agterm's own key) reads revmux's log lines as they come.
When revmux has ended, the round's end goes into `OUTPUT.exit` and the overlay closes, and the
bar goes with it. When agterm does not open the overlay (agterm does not answer the read of its
tree, the session already shows an overlay, another Mac presents it, agterm refuses the open, the
shell has no `AGTERM_SESSION_ID`, or the `lem` that runs the command is not there to run), the
command runs the round itself as before, with no terminal and no bar, its stderr into LOG only.
Each round that runs in the overlay leaves one empty `OUTPUT.run-ATTEMPT` beside OUTPUT; leave it
there.
(`src/lem/cli/land/round.py` and a live run with a stand-in for revmux in agterm 0.46.1,
2026-12-12.)
The command's result is its one JSON document, in the output file of the background task. Exit 0
is a round that ran, as `{"ok":true,"result":{"ran":"overlay","exit":1,"failed":false,
"output":"OUTPUT","log":"LOG"}}`: `exit` is revmux's 0 or 1, `ran` is `overlay` or
`background`, and the findings are in OUTPUT. Exit 1 is a failed round: the refusal
`round-failed`, whose `why` names revmux's exit or the runner's words, with the last lines of LOG
when revmux ran, and the result beside the refusal with `"failed":true`. So its exit status says
whether the round ran, never whether it found something (revmux's exits 0, 1 and 2 and a revmux
not found, tried with a stand-in for revmux, 2026-12-12). A result with `no_bar` ("the row showed
no bar: agterm did not open the round's overlay: ..." with agterm's words) or `shown` ("the
round's overlay stayed shown: agterm did not hide it: ...") puts that line, word for word, into
`review-N.md`, on exit 0 and on exit 1 alike.
A round's own files are in `reviews/SLUG/RUN/` (an early read's in its `folder`), and step 5 of
`prompts/review.md` reads the reports each source gave there, beside OUTPUT:
`stages/1-found.json` holds every source's reports before the merge, each with its `id`,
`sources`, `severity`, `confidence`, `title` and `body`; `stages/2-synthesized.json` holds the
merged set, from which the project's `.revmux/prompts/synthesis.md` may drop a report (one set
read drops a report of a single source with a confidence under 80 that is neither critical nor
major; the starter set of revmux 0.6.2 drops none); and `stages/3-verified.json` holds the
verifier's `verdict` and `reason` for each kept report, and those it put in `rejected`,
`immaterial`, `pre_existing` and `open_questions` (read in rounds of revmux v0.5.0, 2026-12-17).
The check of `prompts/review-check.md`, `lem seat run SLUG reviewer --brief FILE`, runs with
`run_in_background` too, as a round does, so that no 10-minute limit stops it. Its result
is its one JSON document, in the output file of the background task: on exit 0, the reply is
`result.text`; exit 1 is a refusal with its `why`, and exit 3 a fault with its line.
Before the first round, `command -v agst` says whether it is on the `PATH`. When it is not, the
round runs the plain line, `lem land round` with the same words and no `agst`, in the background
as well, and `review-N.md` says in one line that the row showed no mark of the round because
`agst` is not on the `PATH`. The round itself is the same, its overlay too.
