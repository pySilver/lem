# Retire three backlog items

careful: yes, because it reaches the topic "A decision that is the owner's is taken without him": two of the three items exist by his word (his O2a in the plan of 2026-12-12 filed the queue item, and his "put into backlog" filed the Linear item), and the retirement rests on his standing rule to drop retired items and items that await evidence, which a reviewer should read against each item.

## Acceptance criteria

Size: full, because an autonomous task takes the standard track, and two of the items were filed on the owner's word.

1. The three items leave the backlog, and the change touches no other backlog file: the branch deletes exactly `docs/backlog/a-plain-inbox-reply-after-an-ask-with-no-question-that-waits-reaches-no-session.md`, `docs/backlog/a-queued-task-starts-only-when-no-run-waits-so-held-places-keep-it-waiting-for-hours.md` and `docs/backlog/linear-status-by-type-has-not-run.md`, adds only its own plan in `docs/plans/`, and changes no other file, so after the merge the board's Backlog no longer lists "A plain Inbox reply after an ask with no question that waits reaches no session", "A queued task starts only when no run waits, so held places keep it waiting for hours" or "The Linear status by its type has not run on a real ticket".
   - no test: the change removes three documents and no code; `git diff --name-status origin/main...docs/retire-three-proposals` shows the three `D` lines and the plan's `A` line, and nothing else
2. The commit message and the pull request say, for each of the three files, why it goes in plain words, the file and section that hold the reason, and who made the call.
   1. The plain-reply item names the cost of a rule chosen on purpose: after an ask whose questions all have their answers, a reply that picks nothing (his "thanks", and also an instruction such as "also sort the rows by date") is not listed and wakes no session for that ask. The rule is decision 3 of the task of `docs/plans/2026-12-04-answered-reply-clears.md` (its task 1, and question 5 of its plan talk), and criterion 3 of `docs/plans/2026-12-13-a-late-inbox-answer-delivers-its-note-once.md` kept it; the item itself names that decision as its cause, and that task's personas and an expert named the risk before it was kept.
   2. The queued-task item names a wait of hours that a queued task can have, and records no queued task that waited so: its numbers are the times the places were held. The owner kept the queue's rule and had the item filed: the item says so ("his O2a"), and "Items to file" of `docs/plans/2026-12-12-fewer-test-runs-at-once.md` files it with "(O2a)". A queued task seen to wait that long brings it back.
   3. The Linear item lists seven checks: six need a real Linear ticket, and the fifth on its list, the proposal of `/lem init` in a repository that shows Linear, needs a run of `/lem init` in such a repository. This repository has no tracker (`[tracker]` is a comment in `.lem/settings.toml`), and this task uses no ticket. The first task from a real Linear ticket brings the item back, with the list git keeps in the removed file.
   4. The call is the maintaining session's, under the owner's standing rule for Lem's backlog, which lives in his rules for agents in his Plannotator Inbox and not in this repository: "drop local fixes after tests, retired items and ideas that need evidence". The merge is the owner's, since the task runs without him.
   - no test: the reasons are text of a commit message and a pull request, which the review reads
3. Lem behaves as before: no file of `src/`, `tests/`, `skills/`, `agents/`, `hooks/` or `docs/rulings/` changes, so the rules on when a queued task starts, on which Inbox replies reach a session, and on how Lem handles a Linear ticket stay as they are; and this task reads, makes and moves no Linear ticket.
   - no test: loud: the diff of criterion 1 shows any other file, and each of these rules lives in a file that the change does not touch

## Tasks

1. One builder removes the three files with `git rm` in one commit on `docs/retire-three-proposals`, with the subject `docs(backlog): retire three items that a plan settled or that await evidence` and a body of four paragraphs: one for each file by its path, with its reason in plain words and the file and section that hold it (criterion 2, cases 1 to 3), and one that says who made the call and whose merge it is (case 4). It changes no other file. No tests: every criterion says why it needs no test, so the tester does not start. Files: the three files of `docs/backlog/`. The proof: `git diff --name-status origin/main...HEAD` in the worktree, and `git log -1 --format=%B`.

## Decisions

- The reasons were read in their sources before this plan (the lead, 2026-12-20):
  - `docs/plans/2026-12-13-a-late-inbox-answer-delivers-its-note-once.md`, criterion 3: "A plain note in another reply after that ask, which picks nothing, is not taken as a note of it"; `docs/plans/2026-12-04-answered-reply-clears.md`, task 1 and question 5 of its talk: "a note of his to such an ask stays unlisted, as today", decision 3 of that task. The code still holds it: `owed` of `src/lem/app/asks/late_listed.py` reads a reply for an ask that no longer waits only when it is a late answer.
  - `docs/plans/2026-12-12-fewer-test-runs-at-once.md`, "Items to file": "The queue duty (`src/lem/board/duties/queue.py`) starts a queued task only when no run waits ... (O2a)". The code still holds it: the docstring and `tick` of `src/lem/board/duties/queue.py` end the tick's turns while a live run waits in the load line.
  - `docs/backlog/linear-status-by-type-has-not-run.md` itself: "Nothing of this ran with a model and a real ticket"; six of the seven lines of its list are a run on a real ticket, and the fifth is a run of `/lem init` in a repository that shows Linear keys (`skills/lem/stages/init.md`, the `[tracker]` line of the proposal); `lem settings show` gives `tracker: null` for this repository.
- The owner's standing rule for Lem's backlog, "drop local fixes after tests, retired items and ideas that need evidence", is the ground of the retirement; it is in his rules for agents in his Plannotator Inbox, not in this repository, and the ask names it as the owner's backlog delegation.
- The criteria's text is the experts' pick (decision 3 of the task): the personas flagged all three criteria as first written, a dialectic confirmed false claims in that text and in the personas' rewrites, and both experts, of two families, picked the repaired rewrites, with Fable's three small repairs taken.
- Two references stay as they are, since the ask retires only these three files: line 28 of `docs/backlog/lem-watches-linear-for-issues-from-production.md` names the Linear item as the measure of a later step, and `docs/plans/2026-11-21-agents-md-read-on-demand/map.json` names it in a finished plan's map. A plan keeps its history, and the backlog item is another item's own text.

## What it will not verify

- No Linear ticket is read: the ask forbids a live ticket, and the third reason is the absence of one.
- No new measurement of the queue's wait: the owner's rule for Lem takes no measurement trials.
