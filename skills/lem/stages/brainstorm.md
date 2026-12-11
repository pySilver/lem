# The brainstorm before the interview

Read when the owner answers "Brainstorm first" to the first ask of the interview
(`stages/interview.md`, step 2), and by a session after you that finds that answer in `lem
decisions list SLUG`. Only a task that runs with him reaches it.

A fresh agent on the seat `brainstorm` talks with him in a companion of this session, `SLUG ·
brainstorm`, with `lem-brainstorm` as its method. It writes `brainstorm.md` in the task directory as
it goes, shows him the ways in the task's Inbox thread over its own session, and ends with one
decision of the
record, "the brainstorm's pick". You read no code for it and ask him nothing while it runs: you
open the companion, wait for that decision, close the companion, and take his pick into the
interview. The task stays `shaping` with the interview's hold, and the interview's span stays open,
so the brainstorm's minutes count as the interview's: write no state, hold or span for it.

1. **Where it stands.** Read `lem decisions list SLUG` and look in the task directory first:
   - a decision whose `what` is "the brainstorm's pick, after his no to the drop": the brainstorm
     ended and he answered the drop. Do what the end of step 6 asks for "do nothing" and is not
     there yet ("do nothing" logged as a way he refused, his way's line in `directions.md`), ask
     nothing again, and go on at the questions on the thing (`stages/interview.md`, step 2);
   - a decision whose `what` is "the brainstorm's pick", with a way other than "do nothing" as its
     `chose`, whose line "The brainstorm's pick: HIS PICK" `directions.md` holds already: step 5
     ran. Go on at the questions on the thing (`stages/interview.md`, step 2), with
     `brainstorm.md` read first;
   - another decision whose `what` is "the brainstorm's pick": the brainstorm ended. Go on at
     step 5;
   - a decision whose `what` is "the brainstorm's seat" and whose `chose` is "no brainstorm ran":
     none can run. Go on at step 6;
   - neither, and `brainstorm.md` is there: it stopped in the talk. Open it again at step 2: its
     fresh agent reads `brainstorm.md` and goes on;
   - neither, and no `brainstorm.md`: it never started, and his "Brainstorm first" still holds.
     Step 2.

   A companion of the brainstorm that still runs (after a compaction of this session) is taken as
   it is: the harness part finds it by its name at step 3 and opens none.
2. **The seat and the brief.** `lem seat show SLUG brainstorm` prints the seat (`seat`, with its
   `model` and its `effort`) and its `fallback`: a Claude seat that may open the brainstorm when
   the seat's own start fails, or null when none may (`seats.fallback` is off, is not a Claude
   seat, or is the brainstorm's own seat). Write `brainstorm-brief.md` in the task directory with
   this and nothing more:

   ```
   Read `skills/lem-brainstorm/SKILL.md` in the folder that `lem version` prints as `root`, and follow it; when `lem version` fails, stop and say that `lem` is not on the PATH, with `lem doctor` as the check.
   task: SLUG
   checkout: the main checkout's absolute path
   task directory: the task directory's absolute path
   seat: the seat you run on
   ```

3. **Open it** (`open-task-session`, the brainstorm's) with that file, on that seat. The harness
   part opens the companion with the brief as its first prompt, waits for its first turn within a
   bound, and reads its screen: an error of a seat's kinds (`missing`, `login`, `tokens`,
   `usage-limit`, `model`) is a start that failed, with its kind and its words; no error is a
   start, also when the turn still runs at the bound, since a slow agent is no error.
   - **It started.** On the fallback, log it before anything else: `lem decisions log SLUG --by
     lem --what "the brainstorm's seat" --chose "the brainstorm ran on FALLBACK in place of SEAT"
     --why "SEAT gave an error as it started: KIND, ITS WORDS"`. Then step 4.
   - **The seat failed, and `fallback` names a seat.** Close the companion, write the brief again
     with the fallback as its `seat:` and one more line, `fallback: you run on FALLBACK in place of
     SEAT, whose start gave an error (KIND: ITS WORDS)`, which the agent's first line says, and
     open it once more on the fallback.
   - **No start**: `fallback` is null, or the fallback failed too. Close what is left of the
     companion, and log `lem decisions log SLUG --by lem --what "the brainstorm's seat" --chose "no
     brainstorm ran" --why "WHY"`, `WHY` the seat and the error of each start, or with a null
     fallback the seat's error and that no Claude seat may stand in for it. Say one line, "No
     brainstorm can run for SLUG: WHY. The interview goes on here.", and go on at step 6. No third
     start.

   The board's task panel and the pull request show each of the two lines with its why.
4. **The mark, the line, the wait.** Once the companion's first turn ended (the harness part says
   how you know), mark the companion as waiting for him (`mark-waiting`, on the companion, as the
   harness part says), then say one line: "SLUG waits for you in the session `SLUG ·
   brainstorm`." Its ways page is a talk's page: the companion puts it to the task's thread in his
   Inbox and shows that thread over the companion, where he answers. Then wait, in this loop:
   1. `run-in-background` with `lem session wait SLUG --event decision --companion ID`, `ID` the
      companion's id, and only then look in `lem decisions list SLUG` for the decision "the
      brainstorm's pick". The wait counts the decisions as it starts, so a pick logged before
      that is in your look, and one logged after it ends the wait. With the pick there, go on at
      step 5: its close of the companion ends that wait with `"gone": true`, an end that asks
      nothing of you.
   2. Else the wait's end wakes you. With `"gone": false`, go on at 1 again: a new decision ends
      the wait, also one that is not the pick (his careful word typed in another session logs
      one). With `"gone": true`, 3.
   3. The wait ends with `"gone": true` and the companion: look in `lem decisions list SLUG`
      once more. With the pick there, step 5. With no pick on record, the companion closed in the
      talk. Open it again at step 2, whose fresh agent goes on from `brainstorm.md`.
      When it is gone a second time in a row with no pick, open nothing: ask one line through
      `ask-owner`, "The brainstorm of SLUG closed twice with no pick. Brainstorm again, or the
      interview? (brainstorm / interview)". His "brainstorm" opens it at step 2. His "interview"
      ends it: `lem decisions log SLUG --by owner --what "the brainstorm's pick" --chose "no pick:
      the owner ended the brainstorm" --words "HIS WORDS" --why "he closed the brainstorm's session
      twice" --typed "SENTENCE"`, `SENTENCE` one whole sentence of his answer as he typed it here,
      the proof of his word (`SKILL.md`, "His word carries its proof"); then step 5.

   A wake `lem: SLUG inbox` while it runs, for his reply to the ways page (the companion sent it,
   so Lem's board server wakes this session too): take it as for any ask, with `lem ask show SLUG`
   and the `lem ask took` it lists, act on none of its picks, and go on waiting for the decision.
   The companion logs the pick; when your take came first, its own take says "answered before"
   with the answer on record, and it goes on from that.

   His words typed in this session while it runs: a word for the brainstorm (his answer to its
   question) gets one line, that it waits for him in `SLUG · brainstorm`; his "just build it", or
   another word that ends it, is the decision of his "interview" above, with his words as its
   `--words` and `--why`, and the wait's end finds it. His drop closes the companion too, as
   `stages/correct.md` closes the plan talk's pair.
5. **Close it, and take what it found.** With the pick on record, close the companion
   (`open-task-session`, the brainstorm's), also when it is gone already. Read `brainstorm.md`
   in the task directory, whole. His pick is the decision the brainstorm's agent logged as its
   last act, and nobody logs it again.
   - Each way that `## Ways` gives as refused is his decision, which the brainstorm's agent
     logged before his pick, with a sentence he typed in its session as the proof of his word:
     log none here, since his words in that session prove nothing in this one. The pull request
     names each, one line each, under his pick.
   - His pick of a way goes into `directions.md`, one line in his words, "The brainstorm's pick:
     HIS PICK", with his why, unless `directions.md` holds that line already. The lead's plan
     follows it. "do nothing" and "no pick" write no line here: after "do nothing", only the way
     he names after his no to the drop goes there (step 6).
6. **Back to the interview**, by what ended it:
   - **A way**: the questions on the thing start (`stages/interview.md`, step 2), with
     `brainstorm.md` read first; they ask nothing it answers.
   - **"do nothing"**: the next question is one line through `ask-owner`, "Drop SLUG, as your pick
     says? (y/n)". His yes is his `/lem drop SLUG` (`stages/correct.md`, "drop"), with his pick as
     its reason, and nothing is built. His no asks one line more, which way he wants. His answer
     is one more decision of his, `lem decisions log SLUG --by owner --what "the brainstorm's pick,
     after his no to the drop" --chose "HIS WAY" --words "HIS WORDS" --why "his no to the drop"
     --typed "SENTENCE"`, a whole sentence of his answer as he typed it here;
     "do nothing" is a way he refused, which you log here with `--typed` and the same sentence,
     `--what "a way of the brainstorm he refused" --chose "do nothing" --why "his no to the
     drop"`, and his way
     goes into `directions.md` as his pick, one line "The brainstorm's pick: HIS WAY", with his
     why. Then the questions on the thing start. The line "the
     brainstorm's pick: do nothing" stays in the pull request above the one of his way.
   - **No pick** ("no pick: the owner ended the brainstorm", "no pick: the owner refused every
     way", "no pick: nothing to brainstorm"), or "no brainstorm ran": the questions on the thing
     start, as after "Interview". A `brainstorm.md` that is there still answers what it holds, and
     its `## Open` is what is left to ask.
