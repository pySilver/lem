# The fast track

One criterion, his own sentence made exact, no topic in reach and no question open. One builder
makes the change. The landing checks it. It gets one read, or the full review on his careful
word. Before the builder starts, `stages/start.md`, step 4, takes his answer from the open
or asks its one line. For a ticket or an item somebody else wrote, the line asks for his yes
to the criterion too. The task stays in this session from the request to the merge, except
when the owner chose `here`. Then his session hands the task to a session of the phase `fast`,
which carries it to the merge. A task that step 7 of "The request" (`stages/request.md`) queues
closes this session there, and the session that takes it on when the wait ends starts at its
builder (`prompts/session.md`, "A queued task").

1. **The criterion.** Write it to `criteria.md` in the task directory, in the form `lem criteria
   --help` shows, with `Size: small, because ...` and the one criterion. Before approval, check it
   against the owner's ask and name in it every case he names for that rule. If the ask has a
   second rule, take the standard track. To approve the criterion in his name:

   ```bash
   lem criteria approve SLUG --small
   ```

   With `--small` the file is that `criteria.md`, and the command needs no `--file`. It stays there
   and is never committed: its builder adds the test line under the criterion in that file. An
   approval in his name is only ever a task's first contract: `lem criteria approve` refuses it once
   any approval exists. The personas do not read it; the pull request says so.
   A request that is not his own sentence, a task of the night (`night` in `lem task show SLUG`),
   a ticket or an item somebody else wrote, or a task the key `--auto` opened (`autonomous` in
   `lem task show SLUG`), gets no approval in his name: write the brief of step 2 first, with the
   line `request by: someone else` for such a ticket or item. `lem criteria approve` refuses
   `--small` for such a task, `--alone` for his own request on the night's path, and `--alone` for
   a task that runs with him (`with-owner`):
   - *A ticket or an item somebody else wrote*, in a task that runs with him: its criterion waits
     for his yes before its builder starts. Its read, at step 8 of "The request"
     (`stages/request.md`), is this wait: `--wait criteria` puts the hold `owner: criteria` on the
     task.

     ```bash
     lem task read SLUG --type fix --why "WHY" --track small --then fast --someone-else --wait criteria
     ```

     Say its `say`. Then show him the criterion as `criteria.md` has it, its case with it, and put
     it to him through `ask-owner`, as the criteria's ask: for the fast track's one criterion it is
     a line, "Approve the criteria of SLUG?", with a bare Yes and No. Say the fast track's one line
     with it: "Approve the criteria of SLUG? Fast track, not careful. (y / n / careful)". When
     `lem task show SLUG` already holds `owner_careful`, say "Approve the criteria of SLUG? Fast
     track, careful by your word. (y / n)" in its place: his "y" there is his yes alone, with no
     answer to log. To the first line, his "y" is
     his yes and his answer to the line; his "careful" is his yes and his careful word: log either
     answer as `stages/start.md`, step 4, says, before you record the approval, so that a session
     that starts between the two still finds it. That step then asks nothing more. A Yes to the
     question without that line, as in his Inbox, which shows neither the track nor careful, is his
     yes to the criterion alone: log no answer to the line, and that step asks it once. His "n" is
     his No, below. A yes to one criterion he can read above it stays in the conversation, as a yes to a
     guess does in the interview (`stages/interview.md`, step 2). His yes, typed here, is his
     approval, recorded as `ask-owner` says, and the pull request is green for it. After his
     approval, `stages/start.md`: it starts the one builder. His words on what the criterion should
     say, with his No, are a change of his: they go into `criteria.md` in his words, the read with
     `--wait criteria` is given again, and the criterion is put to him again as a new ask. Such a
     change is never his yes, also when the same reply says "Yes". His No with no words asks him
     what the criterion should say, where the criterion waits.
     His "standard", or a change that makes it more than one plain change, takes the standard
     track (`stages/correct.md`, "His word for the standard track").
   - *A task on the night's path* (the night opened it): `lem criteria approve SLUG --file
     TASK_DIR/criteria.md --alone`, and its builder starts with no wait. Its pull request is then
     not green, and the merge agent calls him.
   - *Any other autonomous task* (the key opened it, or it went alone on the release before): his
     note on the criterion, which only a task of the release before can hold in his Inbox, goes
     into `criteria.md` first, as step 1 of "Without him" in `stages/interview.md` says; then the
     personas read its one criterion, as `stages/interview.md` step 5 runs the read, with its
     record, and never a skip; when they flag it, settle it as "A flagged criterion without him"
     of `stages/ladder.md` says, TAKER being `--by lem` and FILE `TASK_DIR/criteria.md`. Then
     `lem criteria approve SLUG --file TASK_DIR/criteria.md --alone`, never `--small`, and its
     builder starts with no wait. `--alone` refuses criteria that the newest read did not read
     (`not-read`). The merge is his
     unless the project permits a link correction and Lem proves it. Use the proposal's
     actual result. Never infer permission from the size of the change.
2. **The brief**, `brief.md` in the task directory, with this and nothing more:

   ```
   Read `skills/lem/prompts/small.md` in the folder that `lem version` prints as `root`, and follow it; when `lem version` fails, stop and say that `lem` is not on the PATH, with `lem doctor` as the check.
   task: SLUG
   branch: the branch of step 2 of "The request" (`stages/request.md`)
   worktree: the path `lem task worktree SLUG --path` prints
   task directory: the task directory's absolute path
   ```

   On the first setup task the owner chooses, show him the builder's tests, the input
   and the failure on the base. Use `ask-owner` before the fix. Record his actual answer.
   A complete request on the no-touch path and a task that runs without him skip that stop.
   When the builder could repeat a failure, add its line from Failed before the start.
   For a ticket or an item somebody else wrote, add `request by: someone else`, as step 4 of "The
   request" (`stages/request.md`) says. For a task whose record holds an item of `docs/backlog/`
   (`backlog_item` in `lem task show SLUG`), add `item: PATH` with that path, even when his Keep wrote it untracked in
   the main checkout. The builder removes only an item the branch tracks; the cleanup after the
   merge removes the untracked item unless somebody changed it, under the rule in `SKILL.md`. An old reviewer's item in
   `.lem/state/backlog/` gets no `item:` line, and Lem removes it after the merge.
   For a change of one of four kinds, add the one line of its kind below, word for word: each is
   the check a builder missed for that kind in the replay of ten tasks on 2026-12-12, where a fresh
   judge refused the change. A change of none of them gets no such line, and a brief gets one at
   most: a change of two kinds takes the line of the first of them in this list.
   - *Marks alone*, where words stay and only their marks change (bold, a heading, a list):
     `check: remove the new marks from a copy and compare its words with the base; no word may differ (the replay of 2026-12-12, task stop-ruling-marks-the-sessions-form, PR 282: a builder added a word to a ruling)`
   - *A process stop*, where a process or its children stop on a signal:
     `check: send real stop signals to the parent at startup and during the wait, and see that every child exits (the replay of 2026-12-12, task rebuild-stops-with-its-landing, PR 120: a SIGTERM left a child alive)`
   - *A removal* of something a user saw (a note, a command, a key, a view):
     `check: search the guides for what the user saw and correct each false sentence (the replay of 2026-12-12, task board-update-note-goes, PR 210: a guide still promised the removed note)`
   - *A view*, a change that shows on a page or a screen:
     `check: prove the result in each view, width and theme the criterion names (the replay of 2026-12-12, task board-shows-plugin-version, PR 136: a fixture changed with no test of its views)`

   Steps 1 and 2 come at step 5 of "The request" (`stages/request.md`), then
   its steps 7 and 8: its builder starts as `stages/start.md` says, after the move to `building`.
3. **When it stops**, take any repeatable failure from the reply into Failed at once, and a
   local choice with its reason into Settled, even on a return to the standard track.
   Run `lem task span SLUG small end`. Its reply is its report, of eight lines
   at most and a bullet after them for each defect it called under the bar, and you write
   `report.md` in the task directory from it word for word, but for its line of pictures: each
   picture it names goes in as a paragraph of its own, its link and its caption under it
   (`![WHAT IT SHOWS](media/NAME-before.png)`, then `*WHAT DIFFERS*` on the next line). A
   `No picture:` line because no browser could start where the builder runs is yours to take
   (`prompts/session.md`, "When a worker cannot read its brief or run a check"): your pictures and
   the line `Pictures taken by the session` take its place, and in `criteria.md` the names of your
   pictures take the place of `No picture: REASON` on the criterion's `- no test:` line. The
   builder's line stays, with your reason beside its own, only when you could not take them
   either. Another `No picture:` line stays as the builder wrote it. The bullets, each
   `` - `PLACE`: TITLE; under: REASON ``, go word for word under `## Seen, not filed` at the end
   of `report.md`, where the review's read asks the Jev model about each. When the reply names a
   fix's test, which on this track is one for a compatibility rule (a fix that reaches a topic
   leaves the track), log it, `lem decisions log SLUG --by lem --what "the fix's test" --chose "a
   silent break of RULE" --why "WHAT SHOWED NO ERROR"`, from the reply, which the pull request
   lists. Its state says what follows:
   - `ready`: the landing, `stages/land.md`, here in this session, with the fast track's steps
     there, up to its pull request with no question on the way;
   - `shaping` with the line `the criteria wait for the owner: the small change is a full change`:
     its builder found a topic in reach, a second rule, a decision the criterion does not settle,
     or more than one plain change. Tell him in one line that it takes the standard track and why,
     from the report. Read the request again for the standard track, with the type, its reason and
     the careful topics of the read before (`lem task show SLUG`) and a topic the builder found;
     the read keeps who wrote the request:

     ```bash
     lem task read SLUG --type TYPE --why "WHY" --track full --then interview --wait interview
     ```

     Write the lead's brief (`stages/lead-brief.md`) over the fast track's, then take
     `stages/interview.md` here: it reads the builder's `report.md` as the scout's report, asks no
     mockup question, since the task came from the fast track (its step 2), and its
     commits stay on the branch for the lead. His approval of the criteria on the standard track
     replaces the fast track's. So does an approval with `--alone` of a night's task, or of another
     autonomous task after the personas' read of the grown criteria, also over a fast-track
     approval that was `--alone` itself: both stay in the record, and the pull request is not green
     for it.
