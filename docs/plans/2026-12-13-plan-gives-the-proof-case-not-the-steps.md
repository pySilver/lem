# The plan gives the proof case, not the steps

careful: no, because the change edits only the instructions of the plan and of its talk: the parts
of the talk the owner ruled (one plan, one reviewer, the closed list, the ladder for its choices,
the visible pair; `docs/rulings/rulings.md`, "The plan talk is a pair") stay word for word, and no
text of a pull request's green, the landing, a record, a setting, a push or a test changes.

## Acceptance criteria

Size: full, because four texts of Lem change, read by three agents: the lead, the plan talk's reviewer and its defender.

1. A lead's plan gives each task the case that proves its outcome, names each rule two tasks must share with the caller, permission or event order behind it, and leaves the local steps to the builder: in the plan of split-refuses-after-one-pull-request, both tasks get one case (a Yes with "One pull request." proves the choice, and the split must refuse that same text, period included), and no task lists the steps of a comparison.
   - no test: a change of a stage text, whose test is a real task; the plans of split-refuses-after-one-pull-request and new-test-only-for-a-missed-break showed the need.
2. The reviewer of a plan talk challenges a false premise, a rule or dependency that tasks must agree on, a criterion that no task covers, a case with no expected result, and a step that a later No cannot undo or that reaches one of the project's careful topics (what must never go wrong); it leaves local methods and style to the builder unless a method breaks a required result, and then it shows the input and the failure: it asks whether the proof and the guard accept the same forms of "One pull request.", and not which string function compares them.
   - no test: a change of a prompt text, whose test is a real plan talk; the talks of the review in `.claude/reviews/2026-12-12/astra-deep-review/freehand/plan-talk-report.md` showed the need.
3. The defender answers the whole list in one turn, one line per question by its number, and commits the repairs of one answer in one commit whose message names each question on its own as `question N` with what its repair changed, never as a range alone.
   1. The reviewer's list holds questions 2 to 5.
   2. The defender repairs questions 2, 4 and 5 and refutes question 3 with a cite, in one turn.
   3. One commit holds the three repairs, and its message names `question 2`, `question 4` and `question 5`, each with what its repair changed.
   4. The lines of questions 2, 4 and 5 in `talk-turns.md` each carry that commit, and the line of question 3 carries its cite.
   - no test: a change of a prompt and a stage text, whose test is a real plan talk; the talks of the same review showed the need.
4. The reviewer checks each answer against the plan's proof case and the callers of the changed rule, also an answer where the defender agreed, and answers each by its number, closed or holds with why: when the defender conceded question 4 and repaired it, the reviewer reads the repair against that case before it writes closed.
   - no test: a change of a prompt text, whose test is a real plan talk; the talks of the same review showed the need.
5. The talk keeps its trigger, its closed list, the ladder for its open questions and its visible pair: a careful plan or a plan of more than three tasks still gets the talk, the list of questions still closes with the reviewer's first turn, a question that holds a second time still goes to the ladder of decisions after the talk and reaches the owner only by the circuit breaker, and the pair still runs in a companion of the task's session, where the owner can watch it.
   - no test: the change keeps these parts; the guards `the-plan-talk-is-a-pair` and `the-plan-talk-is-predictably-short` in `tests/unit/criteria/test_texts.py` read their sentences in `skills/lem/stages/talk.md`, and the landing's suite runs them.

## Tasks

1. **The six text spans.** Criteria 1 to 5. Files: `skills/lem/stages/plan.md`,
   `skills/lem/prompts/reviewer.md`, `skills/lem/prompts/defender.md`,
   `skills/lem/stages/talk.md`. Tests after: no criterion takes a test (a change of stage and
   prompt texts), so the tester has nothing to write; the builder runs the unit cases of
   `tests/unit/criteria/test_texts.py` and `tests/unit/texts/` and the gates.

   The proof case of this task: each of the six spans below reads in the file as written here,
   and the sentences criterion 5 keeps read as on the base. The spans are those of
   `plan-talk-report.md`, "Text for the trial", and part 1 of `report.md` in
   `.claude/reviews/2026-12-12/astra-deep-review/freehand/`; their line numbers are of
   `c1d672f0b`, and these four files have not changed since (`git diff --stat c1d672f0b HEAD`
   on them prints nothing at `5e3d0b48b`).

   1. `stages/plan.md`, the `## Tasks` bullet, right after "the files it expects to touch.":
      add "Point to the case that proves the outcome. Name any rule two tasks must share. Leave
      local steps to the builder. Cite the caller, permission or event order behind each shared
      rule or irreversible step." (change 1 of `report.md`, then span 1 of the trial).
   2. `prompts/reviewer.md`, the paragraph "A plan comes as a talk, ... does not end." (lines
      24 to 27): replace it whole with "Challenge a false premise, a rule or dependency that jobs
      must share, a criterion without a job or a case without a result. Challenge a step that a
      later No cannot undo or that reaches a careful topic. Leave local methods and style to the
      builder. If a method breaks a required result, show the input and the failure." In this
      file the plan's items are "tasks" elsewhere: write "tasks" for "jobs", as criterion 2 does.
   3. `prompts/defender.md`, step 3, the sentence after its title, "You are the plan's side in
      it: ... before you answer." (lines 23 and 24): replace it with "Check each claim in the
      code. Answer by number in one line per question. Give the changed result and commit or a
      refutation with a cite. Point to the plan for the proof and the price of an addition."
   4. `stages/talk.md`, the turns bullet, the sentence from "A repair's line goes in before its
      commit" through "(`question 3`)." (lines 62 and 63): replace it with "Before the edits, mark
      each repair as `N: repairing`. Commit the repairs of one answer together. Name each in the
      message as `question N` with its result. Put that commit on each line. Keep prior commits on
      a restart." The rule for a talk that goes on (lines 71 to 73) reads the log for a commit
      that names question N: it keeps working when one commit names several.
   5. `stages/talk.md`, "One repair per question", its first sentence, "For each question,
      repair the plan and commit, or refute the question with a cite." (line 82): replace it with
      "Answer the list together. For each number, repair the plan or refute the claim with a
      cite." The heading and the rest of the bullet stay.
   6. `prompts/reviewer.md`, the later-turn bullet, its first sentence, "In each later turn,
      answer each question ... or `holds`, with why." (lines 45 and 46): replace it with "In each
      later turn, check each answer against the case and the callers of the changed rule, even
      when the defender agreed. Answer by number, `closed` or `holds` with why." The words "In
      each later turn," stay at its head so that the bullet still says when it holds.

   Shared rule between spans 3, 4 and 5: the defender's one turn (span 3), the stage's "Answer the
   list together" (span 5) and the one commit per answer (span 4) must say the same thing; the
   reviewer's recheck (span 6) answers each number of that one turn. The word "together" in span
   5 and "one answer" in span 4 name the same turn.

## Decisions

- The reviewer's paragraph of lines 24 to 27 goes whole, as the trial text says (−65, +59
  words, `package.md` part B2, which the owner took). The closed list stays in the next bullet
  ("the list closes with that turn") and in `stages/talk.md`; the reason for a talk, a better
  design found together, stays in `stages/talk.md` with the owner's words.
- "jobs" of the trial's span 2 is written "tasks", the word the plan, the stage and the reviewer
  use for an item of `## Tasks`; the meaning is the same.
- Span 6 keeps "In each later turn," at its head: without it the bullet does not say which turns
  it governs. The word count changes by four, inside the soft limit.
- No documentation task: `docs/settings.md` says only that the planner defends and the reviewer
  argues, which stays true, and no other page of `docs/` names the talk's commits or its aim.

## What it will not verify

- That a plan talk costs fewer commits or finds more after the change: the trial's measure
  (`plan-talk-report.md`, "Measure and undo") is no part of this task.
