---
worth: later
where: src/lem/adapters/seat_reply.py:Reply
added: 2026-12-19
---
# A run on a seat leaves no token count, so a measurement of a change of Lem runs its arms twice

In the measurement of task test-cuts-checked-against-their-break on 2026-12-19, the lead ran 24
tester arms through `lem seat run SLUG tester`, on the seat `claude/opus:high`, to compare two
ways of removing a test for time and tokens, as the owner's rule for a change of Lem asks
("Compare real tasks with and without it for time, tokens, defects, repair rounds and owner
interventions"). No arm left a token count. `src/lem/adapters/seat_command.py:claude` passes
`--no-session-persistence` unless `Access.keep` is set, so Claude Code keeps no transcript of the
run, and `src/lem/adapters/seat_reply.py:Reply` keeps only `text` and `session_id` of the JSON
result and drops its `usage`.

The lead ran all 24 arms a second time as `lem-tester` subagents, whose transcripts it could sum
(decision 16 of that task): 14,526,846 tokens for one arm's 12 cases and 30,764,393 for the
other's, by `cuts2/tokens.py` in the task directory. The second run's arms were subagents of the lead's session, not the seat the
first run measured, so the times and the tokens of the table come from two different starts.
Each later measurement of a change of Lem on a seat meets the same gap.
