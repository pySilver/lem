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

- **The owner's approval of a criterion that somebody else wrote answers the fast line, and a careful word of his is on record before that approval.** Search: "the fast line", "whether the task is careful", "approval of" and "the criteria wait for the owner" in `skills`, `agents`, `docs` and `src/lem`; one layer down, `first_steps.py`, which already reads the approval this way. Places, all of task 1: `skills/lem/stages/start.md` step 4, `skills/lem/stages/fast.md` step 1, `skills/lem/prompts/session.md` "What comes next", "The shape" and "The fast track". The approval takes the hold off in the same write (`src/lem/model/criteria/approve.py:approved`), and the phase is then `fast` (`src/lem/app/sessions/phase.py:phase_of`), so a session that starts after it reads "The fast track" and never "The shape". The rule ends where the task leaves the fast track (decision 4).
  - The question itself, of task 2, so that his answer in the Inbox is an answer to both (decision 5). Search: "PICK_YES", "APPROVE", "criteria_rule" and "question_block" in `src/lem`; "bare Yes" and "Yes and No" in `skills` and `docs`. The text: `src/lem/model/asks/criteria_page.py:question_block` and `src/lem/app/asks/criteria_draft.py:page_of`. The read of his pick: `src/lem/model/asks/criteria_rule.py:reading`, `src/lem/app/asks/criteria_took.py`, `src/lem/app/asks/took_inbox.py:criteria_of`, `src/lem/app/owner/asked.py` and `src/lem/app/owner/word_reply.py` (his pick as the proof of an approval). His careful word: `src/lem/app/owner/asked_reply.py:Choice.picked` takes a pick on this question as its proof today, and `src/lem/model/decisions/marks.py:marked` sets the mark for a choice that opens with "careful". `src/lem/model/asks/kind.py` keeps a line for a bare Yes and No only, and the kind of the criteria's ask comes from their `Size:` line.
  - The texts that say its two answers, of task 3: `skills/lem/stages/fast.md` step 1 and `skills/lem/harness/claude-code/ask-owner.md`, "The criteria".
- **A line that opens with a helper's name is a call only in the guide's three forms, and in doubt one question names both readings.** Search: "root-cause", "lem panel" and "ask-expert" in `skills`, `docs` and `README.md`; "interview about this first" in `skills`, `docs` and `src`. Place, of task 1: `skills/lem/commands.md`, the last paragraph of "When his words could mean two things"; `docs/index.md` already shows the three forms.
- **The reason for a missing picture stands on the criterion's `- no test:` line.** Search: "No picture", "no picture", "pictures that prove it" and "- no test:" in `skills`, `agents` and `REVIEW.md`. Places, of task 1: `agents/lem-tester.md` rule 2, `skills/lem/stages/build.md` "The report".
  - Writers that take the line from rule 2 of the tester's file, so they need no edit: `skills/lem/prompts/small.md` steps 3 and 8 (the fast track's builder), `skills/lem/prompts/landing-check.md`, `skills/lem/stages/build-repair.md`. `small.md` step 9 and `skills/lem/stages/fast.md` step 3 keep the same reason in the reply and the report.
  - Writers that put a line in the place of a test out of reach, with no edit: `skills/lem/prompts/landing-findings.md` step 2 and the brief of it in `skills/lem/stages/land.md` step 5. The line they write is the `- no test: REASON` of the same rule 2, which holds its form in one place (`agents/lem-builder.md` rule 3).
  - The reader, with no edit: `skills/lem/prompts/review.md` step 7, which makes missing pictures with no `No picture: REASON` in the criterion's line a must-fix; `skills/lem/prompts/feature-review.md` takes a part's own review.

## Tasks

1. Bring the finished change into the branch, a task of texts for the writer, then correct the two places where it does not reach its criterion. Three commits, each by its paths.
   1. The change is the difference between `452990ef5` and commit `f8cc968de7b8d92cdf30efe077e81c2940c57bc2` of the local branch `docs/close-last-backlog-item`. Write `git -C WORKTREE diff --binary 452990ef5 f8cc968de` to `change.patch` in the task directory, put it in with `git -C WORKTREE apply --index`, and commit it. Then `git -C WORKTREE diff f8cc968de HEAD --stat` shows this plan and nothing else. Change no other sentence of that commit: a sentence that is false or missing goes into the report.
   2. `skills/lem/prompts/session.md`, for criterion 2: a session of the phase `fast` that takes up a task still `shaping`, whose criterion somebody else wrote and the owner approved (`by: owner` in `lem criteria approved SLUG`), goes in at `stages/start.md`, as one that a hand-over from the shape opened does, and never at step 1 of the fast track, which would put the hold back and ask again. A task on its way to the standard track is not one of these, and goes on where that move stopped: its state line opens with "the criteria wait for the owner: the small change is a full change", with the builder's reason after it (`stages/fast.md` step 3), or the record holds the owner's decision on the track, "standard track" (`stages/correct.md`, "His word for the standard track"). The check of his approval under "The shape", which `main` has today, stays as it is.
   3. `skills/lem/commands.md`, for criterion 3: when Lem cannot tell a helper's call from an ask, or one helper from another, its one question names the two readings, Lem's guess first, with one word to answer for each: for `/lem panel export` beside a file named `export`, "Read the file export with the personas, or open a task about it? (panel/task)". The question on an interview stays for a line that could want an interview.

   Run the tests that read these texts, through the fence: `lem fence -- .venv/bin/python -I -B tests --level unit tests/unit/texts/test_word_counts.py tests/unit/guides/test_plugin_shape.py`; the landing runs the whole level. Check two things and report them: Lem reads a repository with no `docs/backlog/` folder as an empty backlog, and no tracked file still points at a removed item. Serves criteria 1 to 4. Runs alone, before task 2. Files: the four of `docs/backlog/`, `docs/plans/2026-12-21-jev-raises-only-recorded-use.md`, `docs/plans/2026-12-21-keep-the-lead-as-recipient.md`, `skills/lem/commands.md`, `skills/lem/prompts/session.md`, `skills/lem/stages/build.md`, `skills/lem/stages/fast.md`, `skills/lem/stages/start.md`, `agents/lem-tester.md`.

2. The Inbox question of a fast criterion offers the same choice as the terminal's, tests first. When the criteria's ask is a line, the one criterion of the fast track, its question says that Lem reads the change as one plain change, with one read, and it has three answers: Yes, a careful Yes and No. The label of the careful one opens with "Careful" and says what it brings: the full review, and that he merges the change himself. Results:
   - the careful answer with no note approves the criterion as Yes does, and his careful word, with that reply as its proof, is on record no later than the approval, so a session that starts between the two still finds it;
   - Yes with no note approves and sets no careful mark; No is his No, as today; a note goes to the session's read, as today, and the pick beside it still proves what he picked;
   - when he made the task careful before, the question says so and has Yes and No;
   - the page of the standard track's criteria stays as it is;
   - an ask with Yes and No that a release before put, and that still waits, is answered as today. A release before reads the third answer as no answer, so the criteria go on waiting for his yes: nothing is approved and nothing is lost.

   This reaches "A decision that is the owner's is taken without him", and a careful word that is lost shows no error, so criterion 2 gets a test: the pick in the Inbox, then the approval and the careful mark on the record. The lead writes its line from the tester's report in the place of the `- no test:` line above. Serves criterion 2. Waits for task 1. Files: the ones of `src/lem` that the first rule names under "The question itself", and test files of `tests/unit/asks`.

3. The documentation task: the texts that say the two answers of this question. `skills/lem/stages/fast.md` step 1 (its "bare Yes and No", and that his careful answer in the Inbox is his careful word with no second step), `skills/lem/harness/claude-code/ask-owner.md`, "The criteria" (the rule that reads his answer), and each page of `docs/` that a search for the question finds false; `docs/flow.md`, "The fast track", already says that the same question asks both. Serves criterion 2. Waits for task 2. Files: those texts.

## Plan talk

Argued on 2026-12-22 in six turns. Reviewer: Codex, GPT 6.3 Astra, high. Defender: Claude Code, Opus 5.6, high. Two families.

Both paragraphs of the reviewer's say-back agreed with the criteria and the code, so there was no question 1.

2. **Does a Yes in the Inbox answer the fast line?** Open; the ladder decided it after the talk: decision 5. The moved question shows only "Approve the criteria of SLUG?", Yes and No (`src/lem/model/asks/criteria_page.py:question_block`), and 4 of the 11 recorded owner approvals of somebody else's fast criterion came from there (task records, 2026-12-22); `peer-journeys-pass-again` is one. Position A: the Yes alone answers it, as criterion 2 and `src/lem/model/task/first_steps.py:waits_for_him` say; his careful word counts until the merge. Position B: the question also says that Lem reads the change as the fast track, not careful, and that he types "careful" in the task's session for the full review, one line in `src/lem/app/asks/criteria_draft.py:page_of`. A note "careful" in the Inbox proves no careful choice (`src/lem/app/owner/asked_reply.py:Choice.picked`).
3. **What takes a session that starts after the approval to the start stage?** A design choice; the ladder decided it after the talk for position B: decision 4. The first repair, task 1.2, covers that session, but its words also match a task on its way to the standard track whose session died before the new read (`skills/lem/prompts/small.md` step 5, `skills/lem/stages/correct.md`, "His word for the standard track"): a builder would start again. Position A: the words as they stand. Position B: the same words with that limit, which criterion 2 has too: "while the task stays on the fast track".
4. **Who performs the merge?** Settled: nobody. The change comes in as one commit of its difference (`agents/lem-builder.md` rule 5, `skills/lem/prompts/lead.md` step 4); settled by the two, not checked by the review.
5. **What puts each item's reason into the pull request?** Settled: decisions 5 to 8 of the record (`src/lem/app/landing/pr_decisions.py:taken_for`); settled by the two, not checked by the review.
6. **Does the one question tell a helper from a task?** Settled: it names both readings (`skills/lem/commands.md`, "When his words could mean two things", step 3); settled by the two, not checked by the review.
7. **Which writers and readers hold the picture's reason?** Settled: the places are listed, and none needs an edit, since each line comes from rule 2 of `agents/lem-tester.md`. The words that a review "already asks" for the pictures were wrong (`skills/lem/prompts/review.md` step 1 says "may ask") and are out of the plan; settled by the two, not checked by the review.
8. **Which permitted run gives the text results?** Settled: two test files through the fence (`agents/lem-builder.md` rule 4, `AGENTS.md`, "Checks"); settled by the two, not checked by the review.

Mechanisms added: none. Raised, not argued: none. Refused as unpriced: none.

What changed in the talk: decision 1 and task 1 (question 4), decision 2 (5), task 1.2 and the first rule's places (3), task 1.3 and the second rule (6), the third rule's places (7), the test run of task 1 (8). After the talk, by the ladder: task 1.2 and decision 4 (question 3), tasks 2 and 3 and decision 5 (question 2).

## Decisions

1. The change comes in as one commit of its difference, not with `git merge --ff-only` as the ask says: this plan is committed first, so the branch cannot fast-forward, and neither a lead nor a builder may merge (`skills/lem/prompts/lead.md` step 4, `agents/lem-builder.md` rule 5). The tree is the same, and the merge to `main` is a squash.
2. The evidence for each removed item stands in this plan, because the squash merge leaves the branch's commit messages off `main`. The pull request says it too: the lead logged one decision for each item (5 to 8 of `lem decisions list`), and the pull request lists each decision of the record (`src/lem/app/landing/pr_text.py:decided`).
3. The ask names one criterion. The plan has four, one for each thing that a person can see, so that the review can judge the three corrected steps apart.

4. A session that starts after his approval sends a task to its builder only while the task stays on the fast track. The gate settled it by the stage rules that send such a task to the standard track (decision 10 of the record).
5. The Inbox question of a fast criterion has a third answer, a careful Yes. The gate held the question, and both personas, the developer and the newcomer, picked it: he meets this question away from the Mac, where he can not type "careful" in the task's session. The kept design, his Yes alone with no word on the review, was the defender's pick and got no vote. The developer added that he would not hold a release for it, and would then take one line of text first. It adds code to a change that its ask calls texts only; the ask allows a change for a defect that a review finds, and the talk found this one before the code came in.

## Not verified

- No live run of a session that takes up a fast task after its approval. A stage file's test is a real task (`AGENTS.md`, "Checks"); the case that showed the need is `peer-journeys-pass-again` (2026-12-18).
- The counts in the table are the maintaining session's, from its commit messages.
