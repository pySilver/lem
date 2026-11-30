---
worth: later
where: src/lem/adapters/claude_launch.py:launch_words
added: 2026-11-27
---
# A seat for each phase of a task's session

One seat, `seats.session`, sets the agent, the model and the effort of every session of a task: the
shape, the build and the landing. It takes only `claude` (`docs/settings.md`, `[seats]`). Each session
starts with the one launch line `launch_words` builds from that seat, and `lem session next` opens
each phase with it again.

The owner raised the wish to run the phases on other models, or under another harness, on
2026-11-27, in the interview of `fresh-session-takes-the-task`: "we might want to have different
models or even different harness for those steps".

Options:

- (a) Nothing now; one seat for every phase. Cost: none.
- (b) One seat for each phase (`seats.shape`, `seats.build`, `seats.land`), each falling back to
  `seats.session`. `lem session open` and `lem session next` take the seat of the phase they open.
  Cost: three keys of the settings, and their docs and tests; a new key goes beside the old one,
  so no change of a record's form.
- (c) A harness for each phase. Cost: a harness file for the second agent first (`AGENTS.md`: "A
  harness file exists only for an agent the contract was checked in"), then (b) with an agent part
  other than `claude`.

Recommendation: (a). Take (b) when the owner names a phase and a model for it. Take (c) only after
a second agent's harness file exists.
