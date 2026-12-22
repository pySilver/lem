# Retire the last backlog items

careful: yes, because "A decision that is the owner's is taken without him": task 1 changes when a session skips its question to him on the fast track.

## Acceptance criteria

Size: full, because the change removes the last four backlog items and corrects three steps that Lem's agents follow.

1. After the merge the backlog in `docs/backlog/` is empty, and the pull request says for each of its last four items why it left: the item "a run with a carriage return is filed twice" left because none of the 405 recorded review findings holds a carriage return.
   - no test: loud: `git ls-files docs/backlog` lists each file that is left, and the pull request shows its decisions

2. On the fast track, the owner's "y" or "careful" to a criterion that somebody else wrote does two things: it approves the criterion, and it answers "Fast track, not careful?". Once his approval is on record, no later session asks him either question again while the task stays on the fast track. His "careful" gives the change the full review; after his "y", the review can still call the change careful.
   1. A colleague wrote the ticket "The button says Save". Lem shows the owner its one criterion and asks "Approve? Fast track, not careful. (y / n / careful)".
   2. He types "careful". The session writes that word on record first, and his approval after it.
   3. The session ends there, and a new session takes the task up.
   4. The new session finds both on record, asks him nothing, and starts the builder. The change gets the full review.
   - no test: a text for agents, whose test is a real task (`AGENTS.md`, "Checks"); it reaches "A decision that is the owner's is taken without him"

3. A line that opens with the name of one of three helpers starts that helper when it has this form: `/lem panel FILE`, `/lem root-cause DEFECT`, or `/lem ask-expert` alone or with a question. So `/lem root-cause the export loses its last row` looks for that cause. When the name is a part of the thing the line speaks of, the line opens a task: `/lem root-cause analysis of the logs is slow` opens a task about the analysis. When Lem cannot tell which one the owner means, it asks one question first.
   - no test: a text for agents, whose test is a real task (`AGENTS.md`, "Checks"); no topic

4. When a criterion about what a person sees has no test and no screenshot, the reason for the missing screenshot stands on that criterion's own `- no test:` line, where the review looks for it: `- no test: a layout of the board, which none of the project's topics names. No picture: the page needs a login`.
   - no test: a text for agents, whose test is a real task (`AGENTS.md`, "Checks"); no topic

## Why each item leaves

The evidence of the commits on `docs/close-last-backlog-item`, which the squash merge does not keep on `main`:

| Item | Why it leaves |
| --- | --- |
| a run with a carriage return is filed twice when two rounds see it | No recorded use: none of the 405 recorded findings holds a carriage return. |
| an item filed at the path of a base item that the branch removed is left out | No recorded use: none of the 99 recorded edits of backlog files puts a new item at the path of a removed one. |
| an option with a doubled space makes two experts who agree read as experts who split | No recorded use: 378 decision records hold 175 expert decisions and 346 answers, none with a changed spacing. |
| criterion 7 of `docs/plans/2026-12-21-keep-the-lead-as-recipient.md` is unmet | agterm refuses the live restart without its Live sessions mode, and that mode restarts every session of the Mac. The plan itself now says that criterion 7 is not verified. |

## Rules and their places

- **The owner's typed "y" or "careful" to a criterion that somebody else wrote answers the fast line too, and that answer is on record before the approval. A bare Yes, as in his Inbox, approves the criterion alone, and the start asks the fast line once.** Search: "the fast line", "whether the task is careful", "approval of" and "the criteria wait for the owner" in `skills`, `agents`, `docs` and `src/lem`; one layer down, `first_steps.py`, whose first line says after the approval that nothing waits; a fast line that still waits is a hold, with no first line (`src/lem/model/task/first_line.py:line_of`). Places, of task 1 and of the repair of review 1: `skills/lem/stages/start.md` step 4, `skills/lem/stages/fast.md` step 1, `skills/lem/prompts/session.md` "What comes next", "The shape" and "The fast track", and the docstring of `first_steps.py:waits_for_him`. The approval takes the hold off in the same write (`src/lem/model/criteria/approve.py:approved`), and the phase is then `fast` (`src/lem/app/sessions/phase.py:phase_of`), so a session that starts after it reads "The fast track" and never "The shape". The rule ends where the task leaves the fast track (decision 10 of the record).
- **A line that opens with a helper's name is a call only in the guide's three forms, and in doubt Lem asks one question first.** Search: "root-cause", "lem panel" and "ask-expert" in `skills`, `docs` and `README.md`; "interview about this first" in `skills`, `docs` and `src`. Place, of task 1: `skills/lem/commands.md`, the last paragraph of "When his words could mean two things"; `docs/index.md` already shows the three forms.
- **The reason for a missing picture stands on the criterion's `- no test:` line.** Search: "No picture", "no picture", "pictures that prove it" and "- no test:" in `skills`, `agents` and `REVIEW.md`. Places, of task 1: `agents/lem-tester.md` rule 2, `skills/lem/stages/build.md` "The report"; of the repair of review 1: `skills/lem/stages/fast.md` step 3, where the session's own pictures take the reason's place on that line.
  - Writers that take the line from rule 2 of the tester's file, so they need no edit: `skills/lem/prompts/small.md` steps 3 and 8 (the fast track's builder), `skills/lem/prompts/landing-check.md`, `skills/lem/stages/build-repair.md`. `small.md` step 9 keeps the same reason in the reply.
  - Writers that put a line in the place of a test out of reach, with no edit: `skills/lem/prompts/landing-findings.md` step 2 and the brief of it in `skills/lem/stages/land.md` step 5. The line they write is the `- no test: REASON` of the same rule 2, which holds its form in one place (`agents/lem-builder.md` rule 3).
  - The reader, with no edit: `skills/lem/prompts/review.md` step 7, which makes missing pictures with no `No picture: REASON` in the criterion's line a must-fix; `skills/lem/prompts/feature-review.md` takes a part's own review.

## Tasks

1. The documentation task, and the only one: bring the finished change into the branch as it is. The change is the difference between `452990ef5` and commit `f8cc968de7b8d92cdf30efe077e81c2940c57bc2` of the local branch `docs/close-last-backlog-item`. Write `git -C WORKTREE diff --binary 452990ef5 f8cc968de` to `change.patch` in the task directory, put it in with `git -C WORKTREE apply --index`, and commit it. Then `git -C WORKTREE diff f8cc968de HEAD --stat` shows this plan and nothing else. Change no sentence of that commit: a sentence that is false or missing goes into the report. Run the tests that read these texts, through the fence: `lem fence -- .venv/bin/python -I -B tests --level unit tests/unit/texts/test_word_counts.py tests/unit/guides/test_plugin_shape.py`; the landing runs the whole level. Check two things and report them: Lem reads a repository with no `docs/backlog/` folder as an empty backlog, and no tracked file still points at a removed item. Serves criteria 1 to 4. Files: the four of `docs/backlog/`, `docs/plans/2026-12-21-jev-raises-only-recorded-use.md`, `docs/plans/2026-12-21-keep-the-lead-as-recipient.md`, `skills/lem/commands.md`, `skills/lem/prompts/session.md`, `skills/lem/stages/build.md`, `skills/lem/stages/fast.md`, `skills/lem/stages/start.md`, `agents/lem-tester.md`.

## Plan talk

Argued on 2026-12-22 in six turns. Reviewer: Codex, GPT 6.3 Astra, high. Defender: Claude Code, Opus 5.6, high. Two families.

Both paragraphs of the reviewer's say-back agreed with the criteria and the code, so there was no question 1.

2. **Does a Yes in the Inbox answer the fast line?** Open; the ladder decided it after the talk: decision 11 of the record. The moved question shows only "Approve the criteria of SLUG?", Yes and No (`src/lem/model/asks/criteria_page.py:question_block`), and 4 of the 11 recorded owner approvals of somebody else's fast criterion came from there (task records, 2026-12-22); `peer-journeys-pass-again` is one. Position A: the Yes alone answers it, as criterion 2 and `src/lem/model/task/first_steps.py:waits_for_him` say; his careful word counts until the merge. Position B: the question also says that Lem reads the change as the fast track, not careful, and that he types "careful" in the task's session for the full review, one line in `src/lem/app/asks/criteria_draft.py:page_of`. A note "careful" in the Inbox proves no careful choice (`src/lem/app/owner/asked_reply.py:Choice.picked`).
3. **What takes a session that starts after the approval to the start stage?** A design choice; the ladder decided it after the talk for position B: decision 10 of the record. The first repair, task 1.2, covers that session, but its words also match a task on its way to the standard track whose session died before the new read (`skills/lem/prompts/small.md` step 5, `skills/lem/stages/correct.md`, "His word for the standard track"): a builder would start again. Position A: the words as they stand. Position B: the same words with that limit, which criterion 2 has too: "while the task stays on the fast track".
4. **Who performs the merge?** Settled: nobody. The change comes in as one commit of its difference (`agents/lem-builder.md` rule 5, `skills/lem/prompts/lead.md` step 4); settled by the two, not checked by the review.
5. **What puts each item's reason into the pull request?** Settled: decisions 5 to 8 of the record (`src/lem/app/landing/pr_decisions.py:taken_for`); settled by the two, not checked by the review.
6. **Does the one question tell a helper from a task?** Settled: it names both readings (`skills/lem/commands.md`, "When his words could mean two things", step 3); settled by the two, not checked by the review.
7. **Which writers and readers hold the picture's reason?** Settled: the places are listed, and none needs an edit, since each line comes from rule 2 of `agents/lem-tester.md`. The words that a review "already asks" for the pictures were wrong (`skills/lem/prompts/review.md` step 1 says "may ask") and are out of the plan; settled by the two, not checked by the review.
8. **Which permitted run gives the text results?** Settled: two test files through the fence (`agents/lem-builder.md` rule 4, `AGENTS.md`, "Checks"); settled by the two, not checked by the review.

Mechanisms added: none. Raised, not argued: none. Refused as unpriced: none.

What changed in the talk: decision 1 and task 1 (question 4), decision 2 (5), task 1.2 and the first rule's places (3), task 1.3 and the second rule (6), the third rule's places (7), the test run of task 1 (8). After the talk, by the ladder: task 1.2 and decision 10 of the record (question 3), tasks 2 and 3 and decision 11 of the record (question 2).

After the talk the lead took its additions out of the tasks (decision 4 below). The section above is the record of the talk; the tasks it names 1.2, 1.3, 2 and 3 are not part of this plan.

## Decisions

1. The change comes in as one commit of its difference, not with `git merge --ff-only` as the ask says: this plan is committed first, so the branch cannot fast-forward, and neither a lead nor a builder may merge (`skills/lem/prompts/lead.md` step 4, `agents/lem-builder.md` rule 5). The tree is the same, and the merge to `main` is a squash.
2. The evidence for each removed item stands in this plan, because the squash merge leaves the branch's commit messages off `main`. The pull request says it too: the lead logged one decision for each item (5 to 8 of `lem decisions list`), and the pull request lists each decision of the record (`src/lem/app/landing/pr_text.py:decided`).
3. The ask names one criterion. The plan has four, one for each thing that a person can see, so that the review can judge the three corrected steps apart.

4. The additions of the plan talk stay out: a careful Yes in the Inbox question (code), the entry of a session after the approval in `session.md`, and another question in `commands.md`. The ask limits this task: it "builds nothing new" and "changes nothing else unless the review finds a defect". The report gives the three findings to the landing's review, which judges each one against the criteria.
5. Review 1 found two of the three to be defects and one a cheap fix outside the change, and their repair is text alone. `session.md` sends a session that finds the approval on record to the start. A bare Yes in the Inbox approves the criterion alone, and the start asks the fast line once (decision 13 of the record). The question in `commands.md` names both readings. The careful Yes in the Inbox stays out, since it needs code.

## Not verified

- No live run of a session that takes up a fast task after its approval. A stage file's test is a real task (`AGENTS.md`, "Checks"); the case that showed the need is `peer-journeys-pass-again` (2026-12-18).
- The counts in the table are the maintaining session's, from its commit messages.
