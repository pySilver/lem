---
worth: later
where: tools/decision_count.py
added: 2026-12-05
---
# A coordinator between the tasks waits for the count of his answers that a question repeats

The idea: one agent between every open task and the owner, which takes each question first and
passes on only what it cannot answer. He raised it on 2026-12-05 from another developer's setup
(the lower agents send no notice, a coordinator stands between the main agent and the workers, and
only what three levels could not solve reaches the person), with his own case: three to five tasks
open at once, and the board to see what waits for him.

What Lem has of it today. A builder never asks him, only the task's session does, and a decision in
doubt climbs the ladder before it could reach him (`docs/rulings/rulings.md`, "The build asks him
nothing, the ladder always decides"). In the 14 days to 2026-12-05 the levels settled 236 decisions
without him: the lead 144, the gate 45, Lem's own rules 41, the dialectic 3, the personas 2, the
experts 1 (`.venv/bin/python -I -B tools/decision_count.py`, read that day). What reaches him is
what the rulings give to him alone: the interview, his yes to the criteria, a merge that is his, a
breaker. A coordinator cannot answer those; it could only put them in an order, and "Waits for
you" on the board already lists them from the records.

The misreading this item stops: that Lem lacks the filter of that setup. It has the filter inside
each task. What it lacks is a look across tasks, and the one gap seen there is a question that
repeats an answer he gave another task. On 2026-12-01, of four questions two tasks put to him, one
repeated an answer he had given the other task minutes before (the maintaining session's notes of
that day). Nobody has counted it since: the tool above says of itself that "The questions that
reached the owner are not counted here".

Options:

- (a) No coordinator, and the count first: of the questions that reach him, how many repeat an
  answer of his that another open task already holds. It belongs beside the count of the waits
  past his yes, which the task `go-alone-and-the-count-of-waits` builds. No new agent, no new
  session.
- (b) The question gate reads his recent answers in the other open tasks of the repository before
  a question goes out, and answers from one when it fits, logged as the gate's decision. A small
  change of one level that exists; it needs the count to say whether it is worth its tokens.
- (c) A coordinator agent for each project. It is a session that must stay alive, it reads the
  state through a model where the board reads the records, and it goes against "there is no Lem
  session" and "A question of a task has one place" (`docs/rulings/rulings.md`).

Recommendation: (a) now, then (b) if the count is high, and (c) only if (b) does not reach it. He
agreed on 2026-12-05: "I agree with that reasoning." It stands with his answer of 2026-12-01 to
the same question: a queue with a count and no coordinator yet, with the count to decide.

The unknown that settles the `later`: the share of the questions that reach him which repeat an
earlier answer of his. No number is set for "high"; he reads the count and rules.

Surfaced in the owner's talk of 2026-12-05 on Lem and Plannotator.
