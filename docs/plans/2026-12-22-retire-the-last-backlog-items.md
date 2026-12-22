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

- **The owner's approval of a criterion that somebody else wrote answers the fast line, and a careful word of his is on record before that approval.** Search: "the fast line", "whether the task is careful", "approval of" and "the criteria wait for the owner" in `skills`, `agents`, `docs` and `src/lem`; one layer down, `first_steps.py`, which already reads the approval this way. Places, all of task 1: `skills/lem/stages/start.md` step 4, `skills/lem/stages/fast.md` step 1, `skills/lem/prompts/session.md` "What comes next".
- **A line that opens with a helper's name is a call only in the guide's three forms.** Search: "root-cause", "lem panel" and "ask-expert" in `skills`, `docs` and `README.md`. Place, of task 1: `skills/lem/commands.md`; `docs/index.md` already shows the three forms.
- **The reason for a missing picture stands on the criterion's `- no test:` line.** Search: "No picture", "no picture" and "pictures that prove it" in `skills`, `agents` and `REVIEW.md`. Places, of task 1: `agents/lem-tester.md` rule 2, `skills/lem/stages/build.md` "The report".

## Tasks

1. The documentation task: bring the finished change into the branch. It is commit `f8cc968de7b8d92cdf30efe077e81c2940c57bc2` of the local branch `docs/close-last-backlog-item`: `git -C WORKTREE merge --no-ff f8cc968de7b8d92cdf30efe077e81c2940c57bc2`. Then `git diff f8cc968de7b8d92cdf30efe077e81c2940c57bc2 HEAD --stat` shows this plan and nothing else. Run the text tests, `.venv/bin/python -I -B tests --level unit tests/unit/texts tests/unit/guides`. Change no sentence of that commit: a sentence that is false or missing goes into the report. Check two things and report them: Lem reads a repository with no `docs/backlog/` folder as an empty backlog, and no tracked file still points at a removed item. Serves criteria 1 to 4. Files: the four of `docs/backlog/`, `docs/plans/2026-12-21-jev-raises-only-recorded-use.md`, `docs/plans/2026-12-21-keep-the-lead-as-recipient.md`, `skills/lem/commands.md`, `skills/lem/prompts/session.md`, `skills/lem/stages/build.md`, `skills/lem/stages/fast.md`, `skills/lem/stages/start.md`, `agents/lem-tester.md`.

## Decisions

1. The change comes in with a merge commit, not with `--ff-only` as the ask says: this plan is committed first, so the branch cannot fast-forward. The tree is the same, and the merge to `main` is a squash.
2. The evidence for each removed item stands in this plan, because the squash merge leaves the branch's commit messages off `main`.
3. The ask names one criterion. The plan has four, one for each thing that a person can see, so that the review can judge the three corrected steps apart.

## Not verified

- No live run of a session that takes up a fast task after its approval. A stage file's test is a real task (`AGENTS.md`, "Checks"); the case that showed the need is `peer-journeys-pass-again` (2026-12-18).
- The counts in the table are the maintaining session's, from its commit messages.
