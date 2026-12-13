# Each rule of Lem's agent texts said once, and read only on its path

careful: yes. The review procedure leaves `stages/land.md` (the owner's topic "The landing lets
through a change that should not land"), and his No to the criteria and the first approval move to
files read on demand (his topic "A decision that is the owner's is taken without him"): a sentence
lost in a move could let either happen.

## Acceptance criteria

Size: full, because the change cuts and moves text in seventeen agent texts, from five parts of a review and thirteen patches written on an older base, and each cut must keep every rule.

1. The landing stage tells the session to start the review agent and to write its record down, and
   only the review agent's own text says how the review chooses its route: the careful call, the
   choice within the floor, one reason for each profile run or left out, and the use of an early
   read's answer.
   1. A session in step 5 of the landing reads `stages/land.md` and finds no sentence on which
      profiles a review runs.
   2. The review agent reads `prompts/review.md` and finds each of those rules there, as today.
   3. The session still runs `lem land read SLUG --record reviews/review-N.json`, and each
      refusal of that step (`under-floor`, `no-careful-call`, `careful-not-full`, `attempt`,
      `bar`, `must`, `proof`, `tip`) is still named in step 5.
   - no test: it reaches the topics "The landing lets through a change that should not land" and "A pull request says green when it should not" (the review's route leaves `stages/land.md`, and `prompts/review.md` loses two sentences), and it is a change to a stage file and to the review's prompt, texts for agents whose test is a real task (AGENTS.md, "Checks")
2. The build stage says each rule of a builder's brief once: the line about another open task that
   changes the same files says no more that it stands beside the line about another builder of the
   task, and the build stage no more lists the fields of a builder's report, which the builder's
   standing rules give.
   1. A lead reads `stages/build.md` step 2 and still finds that a brief names the other builder's
      paths and the other open tasks that change the same files.
   2. A lead reads that the builder brings the report's form with it, and reads the report file,
      never a summary, and writes a refused report into the file word for word.
   3. A builder reads `agents/lem-builder.md` and finds each field of the report there, as today.
   - no test: it reaches the topics "A builder or a lead works outside its brief" (the brief's line on another open task that changes the same files) and "A decision that is the owner's is taken without him, or one taken for him is missing from the pull request he reads" (the report's decisions, which the pull request reads), and it is a change to a stage file, whose test is a real task (AGENTS.md, "Checks")
3. The builder's standing rules name a job of the landing by `prompts/landing.md` alone, which
   lists each job with its file: a builder whose brief names `prompts/landing.md` and the polish
   pass reads `landing-polish.md`, as today, and the rules of its writes and its reply stay with
   that clause.
   - no test: it reaches the topic "A builder or a lead works outside its brief" (the clause that names the writes a landing job's file allows beyond rules 5 and 6), and it is a change to the builder's standing rules, a text for agents whose test is a real task (AGENTS.md, "Checks")
4. A lead whose task has approved criteria reads no part of the procedure for a first approval: it
   lives in `stages/plan-criteria.md`, word for word as `stages/plan.md` has it today, and
   `stages/plan.md` keeps one line that sends a lead with no approved criteria there.
   1. Task A had an interview and the owner's yes; its lead runs `lem criteria approved A`, copies
      the criteria, and never opens `stages/plan-criteria.md`.
   2. Task B is a complete request with no approved criteria; its lead opens
      `stages/plan-criteria.md`, writes the criteria, has the personas read them and freezes them
      with `--read`, or `--alone` in an autonomous task, as today.
   3. Both leads then run `lem criteria record SLUG`, from `stages/plan.md`.
   - no test: it reaches the topics "A decision that is the owner's is taken without him" (the first approval of the criteria and the split after it move or stay) and "A task's record is lost or wrong" (its approved criteria), and it is a change to stage files, whose test is a real task (AGENTS.md, "Checks")
5. A task's session reads what to do with the owner's No on record only when `lem task show SLUG`
   gives `board_answer`: the section "His No on record" lives in `stages/criteria-note.md`, word
   for word as `prompts/session.md` has it today, and `prompts/session.md` keeps its heading with
   one line that sends a session with `board_answer` there.
   1. A session starts with no `board_answer` on the record; its system prompt holds no word of
      the procedure.
   2. A session starts after the session before it recorded the owner's "No, one pull request
      for each part" and stopped; `lem task show SLUG` gives `board_answer`, the session reads
      `stages/criteria-note.md`, makes the change from his note with no second typed answer, and
      asks him again, as today.
   - no test: it reaches the topic "A decision that is the owner's is taken without him" (his No on record moves to a file read on demand), and it is a change to the session's prompt and a stage file, texts for agents whose test is a real task (AGENTS.md, "Checks")
6. Each cut of the thirteen patches of the rules-as-code review goes into main's text by its
   meaning when main's code still holds the rule that the cut text gave; a cut whose rule the code
   no longer holds, or whose text main changed, stays out, and the report names it with the
   reason. No agent does anything other than before.
   1. Patch 01 cuts the list of the fields of `session.md` from `prompts/session.md`; the builder
      reads that `lem session open` still writes each field, and cuts it.
   2. Patch 03 applies to an older `stages/land.md`; the builder finds each cut span in main's
      text, and takes only those whose words and rule are still the same.
   - no test: it reaches the topics "The landing lets through a change that should not land" (`stages/land.md`, `land-repair.md`, `land-again.md`, `land-owner.md`, `prompts/merge.md`), "A pull request says green when it should not" (`prompts/review.md`, `stages/ladder.md`), "A decision that is the owner's is taken without him" (`harness/claude-code/ask-owner.md`, `stages/interview.md`, `stages/land-owner.md`) and "A change bends a ruling of the owner" (the places of `docs/rulings/history.md` in these texts), and it is a change to texts for agents, whose test is a real task (AGENTS.md, "Checks")
7. Each new text has its row in `tests/unit/texts/word_limits.toml` at its count of words, the
   word-count test passes, and the texts of `skills/` and `agents/` hold fewer words in all than on
   the base: the three standing texts of a task session (`skills/lem/SKILL.md`,
   `skills/lem/harness/claude-code.md`, `skills/lem/prompts/session.md`) hold at least 300 fewer
   words by `wc -w` than on the base.
   - no test: no limit goes up, so the bar goes no lower: the two new rows of `tests/unit/texts/word_limits.toml` are at their texts' counts and the row of `stages/plan.md` goes down, as the message of `tests/words.py::findings` asks; a count of words is no rule and reaches no topic, and the word-count test of `tests/unit/texts/test_word_counts.py` reads each row

## Tasks

1. The cuts of report parts 2, 3 and 4: `skills/lem/stages/land.md` step 5,
   `skills/lem/stages/build.md` step 2, `agents/lem-builder.md`'s clause of the landing jobs.
   Criteria 1, 2, 3. Tests after: the word-count test only, which holds no rule of the text.
2. The move of report part 5: `skills/lem/stages/plan.md` step 1's procedure for criteria with no
   approval to `skills/lem/stages/plan-criteria.md`, with its row in
   `tests/unit/texts/word_limits.toml`. One sentence of that block stays in `stages/plan.md`:
   "After the approval (his yes, `--read` or `--alone` below), with no "One pull request" of his
   on record and no `plan_only` (step 2), commit no plan: remove the plan file you began, and run
   "The split" of `stages/feature.md` with that file, whose tick puts Lem's comment of the parts on
   a ticket", as a bullet of its own after the line that sends a lead with no approved criteria to
   the new file, so that every lead reads it, with its scope: the bullet names only criteria in
   groups that the lead wrote into `criteria.md` in the task directory (the gate's pick, decision
   6 of the task's record), so a lead with ungrouped criteria, or with criteria approved at an
   interview, never removes its plan file. In it only the words the move makes wrong change, and
   the words of that scope come before it: "below" names `stages/plan-criteria.md`, and "that
   file" names `criteria.md` in the task directory. The row of `stages/plan.md` goes down to its new count (the decisions' first line).
   Criteria 4, 7. Tests after: the same reason.
3. The move of report part 6: the section "His No on record" of `skills/lem/prompts/session.md`
   to `skills/lem/stages/criteria-note.md`, with its row; the row of `prompts/session.md` goes down
   only when its count falls under it (the decisions' first line). Criteria 5, 7. Tests after: the same
   reason.
4. The patches of the session's path, by their meaning: 01 (`prompts/session.md`), 02
   (`stages/new.md`), 04 (`stages/ladder.md`), 06 (`harness/claude-code/task-session.md`), 07
   (`harness/claude-code/ask-owner.md`), 10 (`SKILL.md`), 18 (`stages/interview.md`). Criterion
   6. Tests after: the same reason.
5. The patches of the landing's path, by their meaning: 03 (`stages/land.md`), 11
   (`stages/land-repair.md`), 12 (`stages/land-again.md`), 13 (`stages/land-owner.md`), 16
   (`prompts/merge.md`), 19 (`prompts/review.md`). Criterion 6. Tests after: the same reason.

The tasks run one after another, in this order: tasks 1, 3, 4 and 5 edit the same files.
No documentation task: no page of `docs/` names these sentences (a builder that finds one says so
in its report, and the plan then takes a documentation task).

## Plan talk

Who argued the plan: the reviewer, Codex, GPT 6.3 Astra at high (its pane's status line; the
seat `codex/gpt-6.3-astra:high` of `.lem/settings.toml`, another family than the defender's); the
defender, Claude Code, Opus 5.5 at high (its pane's status line). One reviewer sat; 4 turns, within
the bound of 18.

The say-back agreed with the criteria and with the code: no question 1.

2. **A lead that resumes after its approval and before the split misses the split.** The split
   after a lead's approval (`stages/plan.md`, lines 88–91 at 6583b9c47) sat inside the block that
   moves; a lead that resumes with approved criteria (`src/lem/app/criteria/marks.py::approved`)
   never opens `stages/plan-criteria.md`, and once `lem task planned` records a plan
   `src/lem/model/task/split_when.py::before_build` refuses the split. Repair 3957906f5: the
   sentence stays in `stages/plan.md` as a bullet every lead reads. It held at the cause: the
   detached sentence lost its scope "A large request ... in groups", so the lead of an ungrouped
   task would remove its draft, and `src/lem/model/task/parts.py::parts_of` refuses criteria with
   no part heading. The defender had no refutation. A design choice: the plan as the talk left it
   (the sentence detached) against its reversal (the whole block moves, and the resumed lead's
   gap stays). `stages/plan.md`, step 5, decided it after the talk: the gate, checkable by that
   code, took a third option, the sentence in `stages/plan.md` with its scope, criteria in groups
   that the lead wrote (decision 6 of the task's record; task 2 and "Decisions of the plan").
3. **The header of a patch is no proof of a cut.** Patch 03 cuts the lent place of a serial
   command that waits for its lock (`stages/land.md`, step 4); its header names `phases.opened`,
   `phases.preparing` and `green.found`, and the rule is in
   `src/lem/app/landing/checks_serial.py::waits`, `checks_lend.py::waited` and `Lend.back`.
   Repair c3ce6b220: decision 2 reads the code that holds each cut's rule, found by a search when
   the header names other code. Settled, closed at the cause; settled by the two, not checked by
   the review.
4. **The row of a source text goes down.** The plan kept the rows of the texts that shrink; the
   message of `tests/words.py::findings` for a new text lowers the row of each text its words came
   from where the count is under it, and the owner's word is needed only to raise a row. Repair
   8beffe314: decision 1 follows that message. Settled, closed at the cause; settled by the two,
   not checked by the review.
5. **A wrong path.** The last decision cited `src/lem/land.py`, which does not exist. Repair
   b505aac84: it cites `propose_criteria.py::INTERVIEW`, `propose_doubts.py::elsewhere`,
   `criteria/clear.py` and `criteria/skip.py`. Settled, closed; settled by the two, not checked by
   the review.

No repair added a mechanism: repairs 2, 3 and 4 changed a decision of the plan, and 5 a cite. No
question was raised after the first turn, and no addition was refused.

What changed in the plan: task 2 (the split sentence, question 2; the row of `stages/plan.md`,
question 4), task 3 (the row of `prompts/session.md`, question 4), the decisions: the first line
(question 4), the second (question 3), a new one on the split (question 2), the last one's cites
(question 5).

## Cuts left out

Each cut of the thirteen patches that stays out, with its reason, one line each. The builders of
tasks 4 and 5 fill this part.

- 06-task-session.patch, `skills/lem/harness/claude-code/task-session.md`, "The medians come from a
  throwaway repository": no code holds it; the measurement of the hook's cost per Bash call is
  in this text alone, and the docstring of `src/lem/hooks/git_files.py` keeps only the 10 ms of
  one run of git.
- 10-skill.patch, `skills/lem/SKILL.md`, "In `open`, and in `landed` while the worktree is there":
  main changed this text since 547037dd3 (the server's one wake for the step in `open` comes
  first, and `landed` alone gets no wake), so the patch's words are not main's.
- 12-land-again.patch, `skills/lem/stages/land-again.md`, "## Step 2 / A review carries over a
  rebase only when": the code holds it only in part: `model/landing/base.py::judged` keeps
  `unshown` and the carry, and `model/landing/merge_approval_why.py` ends the owner's merge with
  `rebased.why_unshown`, but `read` asks for its read with the reason
  `model/landing/review.py::STALE`, never with the `unshown` reason (`why_unshown` has that one
  caller); and `stages/land-owner.md` step 8 ("as `stages/land-again.md` says") points at it.

## Decisions of the plan

- Each new text gets its row at its count, and the row of each text its words came from
  (`stages/plan.md` for task 2, `prompts/session.md` for task 3) goes down to that text's count
  where the count is under the row, and stays where the count is over it: the message of
  `tests/words.py::findings` for a text with no limit says so, and the owner's word is needed only
  to raise a row (`docs/rulings/rulings.md`, "The plan, the build and the tests"). `stages/plan.md`
  (4,975 words, row 4,621) falls under its row after the move; `prompts/session.md` (6,398 words,
  row 5,021) stays over it. The rows of the texts that only shrink by a cut stay, and so does
  `total`, as that message says.
- A cut of a patch rests on code of main that holds the rule the cut text gave. Before each cut
  the builder reads that code: the function the header names when it holds the rule, else the
  code a search of `src/lem` finds for it (the header of patch 03 names `phases.opened`,
  `phases.preparing` and `green.found` for the whole file, but the lent place of a serial command
  that waits for its lock, `stages/land.md`, step 4, is held by
  `src/lem/app/landing/checks_serial.py::waits`, `checks_lend.py::waited` and `Lend.back`). The
  report names that code for each cut it took. A cut whose rule the builder finds in no code stays
  out and goes to "Cuts left out" with that reason. The headers were read at 547037dd3.
- The moved texts change no word, but for a path inside them that the move makes wrong (a
  `SKILL_DIR` path, "this file", "step 3 of 'Read, in this order'"), which names the same place
  from the new file.
- The split after a lead's approval stays in `stages/plan.md` (task 2): it runs after an
  approval, so it is no part of the procedure for a first approval that criterion 4 moves, and a
  lead with approved criteria must read it. A lead that stopped after `lem criteria approve SLUG
  --read` (or `--alone`, or his yes on a doubt) and before the split resumes with approved
  criteria (`src/lem/app/criteria/marks.py::approved`), never opens `stages/plan-criteria.md`, and
  would commit a plan of the whole; once `lem task planned` records it,
  `src/lem/model/task/split_when.py::before_build` refuses the split (question 2 of the talk).
  The bullet keeps the scope of the sentence it came from, criteria in groups that the lead wrote
  into `criteria.md`: detached from it, the lead of an ungrouped task would remove its plan file,
  and `src/lem/model/task/parts.py::parts_of` refuses criteria with no part heading. The gate took
  this pick as checkable by that code, over the detached sentence and over the move of the whole
  block (decision 6, `lem decisions log --by gate`).

- The places that name `stages/plan.md`, step 1 (`stages/new.md:335,342`, `stages/build.md:22`,
  `stages/feature.md:27,118`, `stages/start.md:98`, the refusals of `lem land propose` in
  `src/lem/model/landing/propose_criteria.py::INTERVIEW` and
  `src/lem/model/landing/propose_doubts.py::elsewhere`, and those of `lem criteria` in
  `src/lem/model/criteria/clear.py` and `src/lem/model/criteria/skip.py`) and those that name "His No on record" (`prompts/session.md:56`,
  `src/lem/app/tasks/shown_answer.py:2`) stay as they are: step 1 and the heading stay, and each
  sends its reader on to the new file.

## What it will not verify

That an agent of a real task acts the same after the change: a text's test is a real task. The
review reads each cut against the rule it carried.
