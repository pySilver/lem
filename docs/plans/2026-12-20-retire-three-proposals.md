# Retire three backlog items

careful: yes, because it reaches the topic "A decision that is the owner's is taken without him": two of the three items exist by his word (his O2a in the plan of 2026-12-12 filed the queue item, and his "put into backlog" filed the Linear item), and the retirement rests on his standing rule to drop retired items and items that await evidence, which a reviewer should read against each item.

## Acceptance criteria

Size: full, because an autonomous task takes the standard track, and two of the items were filed on the owner's word.

1. The three items leave the backlog, and nothing else of it changes: after the merge, `docs/backlog/` holds none of `a-plain-inbox-reply-after-an-ask-with-no-question-that-waits-reaches-no-session.md`, `a-queued-task-starts-only-when-no-run-waits-so-held-places-keep-it-waiting-for-hours.md` and `linear-status-by-type-has-not-run.md`, and the board's Backlog no longer shows "A plain Inbox reply after an ask with no question that waits reaches no session", "A queued task starts only when no run waits, so held places keep it waiting for hours" or "The Linear status by its type has not run on a real ticket".
   - no test: the change removes three documents and no code; `git diff --name-status origin/main...docs/retire-three-proposals` shows the three `D` lines and nothing else
2. The change says why each item goes, with the place that holds the reason: the commit message and the pull request give, for each of the three files, one reason and its source.
   1. The plain Inbox reply item: criterion 3 of `docs/plans/2026-12-13-a-late-inbox-answer-delivers-its-note-once.md` and decision 3 of `docs/plans/2026-12-04-answered-reply-clears.md` keep a plain note after an ask with no question that waits unlisted, so that a "thanks" wakes no session; the item describes that chosen rule, not a defect.
   2. The queued task item: the owner's O2a in `docs/plans/2026-12-12-fewer-test-runs-at-once.md` kept the queue's wait for the load line and had this item filed; it names a wait of hours that can happen and no wait that was seen, so it awaits evidence.
   3. The Linear item: every check it lists needs a real Linear ticket, and this repository has no tracker, so it awaits a live ticket that this task does not use.
   - no test: the reasons are text of a commit message and a pull request, which the review reads
3. Lem behaves as before: no file of `src/`, `tests/`, `skills/`, `agents/`, `hooks/` or `docs/rulings/` changes, the queue duty still gives no turn while a run waits in the load line, a plain "thanks" after a complete ask still wakes no session, and no Linear ticket is read, made or moved.
   - no test: loud: the diff of criterion 1 shows any other file, and the suite on the base holds the two rules unchanged

## Tasks

1. One builder removes the three files with `git rm` in one commit on `docs/retire-three-proposals`, with the subject `docs(backlog): retire three items that a plan settled or that await evidence` and a body of three paragraphs, one for each file by its path, each with the reason and the source of criterion 2. It changes no other file. No tests: every criterion says why it needs no test, so the tester does not start. Files: the three files of `docs/backlog/`. The proof: `git diff --name-status origin/main...HEAD` in the worktree, and `git log -1 --format=%B`.

## Decisions

- The reasons were read in their sources before this plan (the lead, 2026-12-20):
  - `docs/plans/2026-12-13-a-late-inbox-answer-delivers-its-note-once.md`, criterion 3: "A plain note in another reply after that ask, which picks nothing, is not taken as a note of it"; `docs/plans/2026-12-04-answered-reply-clears.md`, task 1 and question 5 of its talk: "a note of his to such an ask stays unlisted, as today", decision 3 of that task. The code still holds it: `owed` of `src/lem/app/asks/late_listed.py` reads a reply for an ask that no longer waits only when it is a late answer.
  - `docs/plans/2026-12-12-fewer-test-runs-at-once.md`, "Items to file": "The queue duty (`src/lem/board/duties/queue.py`) starts a queued task only when no run waits ... (O2a)". The code still holds it: the docstring and `tick` of `src/lem/board/duties/queue.py` end the tick's turns while a live run waits in the load line.
  - `docs/backlog/linear-status-by-type-has-not-run.md` itself: "Nothing of this ran with a model and a real ticket", and each line of its list is a run on a real ticket; `lem settings show` gives `tracker: null` for this repository.
- The owner's standing rule for Lem's backlog, "drop local fixes after tests, retired items and ideas that need evidence", is the ground of the retirement; the ask names it as the owner's backlog delegation.
- Two references stay as they are, since the ask retires only these three files: line 28 of `docs/backlog/lem-watches-linear-for-issues-from-production.md` names the Linear item as the measure of a later step, and `docs/plans/2026-11-21-agents-md-read-on-demand/map.json` names it in a finished plan's map. A plan keeps its history, and the backlog item is another item's own text.

## What it will not verify

- No Linear ticket is read: the ask forbids a live ticket, and the third reason is the absence of one.
- No new measurement of the queue's wait: the owner's rule for Lem takes no measurement trials.
