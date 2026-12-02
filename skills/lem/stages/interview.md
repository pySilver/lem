# The interview and the acceptance criteria

The standard track with an interview, after "The request" wrote the task's brief and the state
`held` with `the interview waits for the owner` (`stages/new.md`), and criteria that wait for his
yes. It runs in the task's own session, with him, and ends with criteria he approved, which the
lead may not change without the record saying so, and with the hand-over to the build. In a task
of the night it goes on without him ("Without him", at the end). A session that ended before the
end is opened again on his word (a click on the board's row, or `/lem status SLUG`), and the new
one goes on from the files these steps write as they go, so each step writes as it comes and never
after the last question.

Criteria that wait for his yes with no interview (a lead's, of a complete request) start at step
6, from the lead's `report.md`, which holds them on top with the personas' read: write them into
`criteria.md` with no test lines, and put them to him.

1. **Start the scout and the interview at once.** A fix whose investigation found its cause has
   no scout: the investigation's report is its facts of the code, and wherever these steps name
   the scout's report, read that one. Nor has a task whose fast-track builder found a full change:
   that builder's `report.md` is the scout's. A `scout.md` already in the task directory is a scout
   that ran for a session before you, and none starts again. The scout is a fresh read-only agent that
   reads the code around the ask and returns facts, not a plan: `spawn-builder` with the brief

   ```
   Read `skills/lem/prompts/scout.md` in the folder that `lem version` prints as `root`, and follow it; when `lem version` fails, stop and say that `lem` is not on the PATH, with `lem doctor` as the check.
   request: TASK_DIRECTORY/task.md
   checkout: the main checkout's absolute path
   task directory: TASK_DIRECTORY
   ```

   The interview does not wait for it, so it costs him no wait: on 2026-11-16 a scout took 26.7 s
   in a tiny repository and 116.5 s in Lem's own, 12 files opened in each (one request each).
   Log the start of each, so that the board draws both: `lem task
   span SLUG scout start` as the scout starts, and `lem task span SLUG interview start` before
   the first question. The scout is your builder, so its reply comes to you, and it is its
   report: write it word for word into `scout.md` in the task directory, and log `lem task span
   SLUG scout end`, its end. It is the one place where knowledge of the code comes up to you, and
   only as facts for the criteria: you still read no diff and write no code.
2. **The interview** is a meeting on six things: what the thing is, whether it is needed, why
   (and why now), for whom, what it affects, and the load it must hold. One question at a time,
   each with your own guess, so that he reacts and does not compose. A question he answers with
   a yes to your guess, or by typing a value (a name, a number, a word), is one line in the
   conversation: that is the owner's own exception to the page, "something fixed choice,
   trivial, without additional context". A question that sets two or more options side by side,
   each with what it changes for a person, goes on the question page (`ask-owner`), as his ruling
   says of every other question; put the options that are ready on one page, never one page per
   question. The questions come from the
   `lem-interview-me` method (`load-skill`); its restate and its explicit yes are the criteria
   and his yes to them (steps 4 to 7), so nothing is restated before the criteria and he says yes
   once. What it affects comes from the scout's report: a fact of it that changes what he asked
   for, or whether it is needed, goes into a question as it comes ("the export already writes an
   empty cell for a missing value; keep that for the note?"), also when the report comes after
   the last question, before his yes; take his answer. It may be technical: he is a developer.
   Ask only for the load figures that are missing, in plain numbers: how many (rows, items,
   requests, users, files: this feature's size), how fast it grows, and what must still hold at
   that size; the `## Scale` of the project's profile is your guess. A change with no load (a
   text, a rename, a page for one person) asks nothing: its load is `No load: REASON`. Each
   answer of his that sets the outcome goes into `interview-notes.md` in the task directory as
   it comes, one line each, the question in a few words and his answer as he gave it; a question
   that his ask, that file or `directions.md` already answers is not asked again. Ask only about
   a gap that can change the work.
3. **The directions.** What he names in the interview, a technology, a library, an approach, an
   option he picked between two, is a direction, and so is one he named in the talk that led to
   the ask (`talk.md`). Write each into `directions.md` in the task directory as he names it, one
   line each, with his words. The lead's plan follows them; a plan that departs from one is a
   decision of the build (`stages/build.md`, "A choice in the build"). Then write `task.md` again
   with the outcome and the "done when" his answers gave, once the last question is answered, and
   beside `## Outcome` a `## Why` (why, and why now) and a `## Whether` (his answer, and what
   spoke against the work), one or two lines each. Read `SKILL_DIR/prompts/writing.md` first:
   the `## Outcome` is its story of what he will see, Today and After, with a chart when the
   change is a flow or a rule with branches. Once it is written, log the end of the questions,
   `lem task span SLUG interview end`, also when they ended with
   your guesses in a task of the night: from then on the board says that you write the criteria, and no
   longer lists the task as his while the scout still reads and you write.
   A defect outside the request, that he names or that the scout's report shows, is no part of
   the task and is not lost: write it to `outside.md` in the task directory, one line each, with
   its place (`path` or `path:symbol`) and what is wrong. Do not ask him whether to file it, and
   do not put it into the criteria. The landing's polish pass takes each one by the bar of rule 6
   of the builder's standing rules, and the pull request lists what it fixed, what it filed and
   what it saw and did not file.
4. **The criteria**, when the scout's report is in and not before. Write them from his words, the
   directions, the project's profile and the report, in the form `lem criteria show --help` shows: the
   `## Acceptance criteria` heading, the line `Size: full, because ...`, and numbered criteria, each
   a business rule in plain language with one concrete example, with real names and values, and
   a case or a chart where `prompts/writing.md`, "In the acceptance criteria", asks for one. No
   test lines: the lead adds those. After them, and after `## How it works` when there is one,
   comes `## The load`, once: his numbers in one to three lines, or `No load: REASON`; a number
   a test can check cheaply is a criterion's example too. `lem criteria approve` checks only that
   the part is there, in that place, and is not a bare `No load`, and keeps it in his approval,
   where every later agent reads it (`load` in `lem criteria approved SLUG`). Keep the file as
   `criteria.md` in the task directory (over the fast track's one criterion, when the task came
   from there; its approval keeps that text), and for each criterion the facts of the report that
   shaped it, for his page. When his ask says "as
   a feature" or "in parts", the criteria go in a group for each part as `stages/feature.md` says.
5. **Show them in the conversation, and start the personas' read in the same moment**, after
   the grilling's start: `lem criteria grill SLUG start` (the grilling, below) is the first
   command once `criteria.md` is written, before the read's start and before a skip, so that its
   wait stands before his turn can begin; a task of the night has no grilling. The read runs unless each criterion names only the
   developer. Decide that first, in this order: (1) in doubt, the
   read runs; (2) a person in a criterion's example counts as named; (3) a person who is not the
   developer of this repository counts, whatever the word (a reader, a colleague, a customer who
   calls an API, a person who looks at a page). When a criterion names a person other than the
   developer (a customer, a clerk, a reader of a file), the read starts as below, and a task of
   the night takes no skip: its read always runs ("Without him"). When every
   criterion names only the developer, start no read and ask nothing (his ruling of 2026-12-02):
   write `lem criteria skip SLUG yes`, and put the criteria to him with step 6. Else write the
   criteria as plain text, each with the scout's facts that shaped it beside it, the load and the
   directions, and say that the personas read them now (a chart stays in the file and goes on the
   page of step 6). No page opens before the read is in.
   Log its start, `lem criteria read SLUG start --by lem`; the
   record below is its end. The read is the persona panel's
   "Reading acceptance criteria" mode (`load-skill`). It runs on one model family, the Claude
   seats only: the criteria page waits for this read on every standard-track task, and a second
   family would add a wait that nobody has measured against what it finds. So the record's
   `families` has one entry and the panel says that one family answered. A persona agent that
   does not answer leaves a partial
   read, which counts: the record says who did not answer and why. A read in which nobody
   answered is written down too, with `--answered 0`, no `--family` and each source in a
   `--silent`, and started once more. After a second such read in a row the criteria go on
   unread: the owner's yes of step 6 still freezes them, and the pull request is not green, with
   "the criteria were not read" first. A partial read counts by his word of 2026-11-16 ("Thats
   fine - just log and proceed"); the second try is the amendment's design. The landing refuses a
   request whose newest read had no answer and was the first. When the answers are in, copy the
   panel's `criteria-read.md` into the task directory as `criteria-read.md`, with each answer below
   it, its persona and its family named, in its words: a session after you puts his page up from
   that file and asks for no second read. Then write the one event the landing reads:

   ```bash
   lem criteria read SLUG done --by lem --asked N --answered N --family FAMILY --silent "PERSONA, FAMILY: WHAT STOPPED IT" --criteria N --flagged N [--split] --digest DIGEST
   ```

   `--asked` is the personas the panel asked and `--answered` those of whom at least one family
   answered; `--family` is given once for each family that answered; `--silent` names each source
   that gave no answer, once for each, and none when every one did. The form counts the personas
   who answered and has no field for their names. Check the panel's replies for those names.
   `--flagged` counts the criteria an answer called unexpected, confusing or wrong;
   `--split` says that the two families
   answered a criterion differently, which counts as a doubt too. `DIGEST` is the
   `digest` field of what `lem criteria digest SLUG --file FILE` prints
   for the criteria file the personas read, so that the record knows when he changes them after
   the read.

   **The skip.** The landing takes it only with an approval of his after it and before any
   lead of the task started, and the pull request then says "the personas did not read these
   criteria, because each names only the developer", with his approval, and stays green. `lem
   criteria skip` refuses it once a lead started and in a task of the night: on the standard
   track from a complete request the read is the only approval (`stages/plan.md`, step 1), and a
   task of the night always takes it ("Without him"). His "No, read them", and a
   change of the text, take it back (step 6).

   A task that Lem 0.4.8 held on its question whether to skip the read (`skip-read` in `lem task
   show SLUG`) goes on by this rule, and either word of `lem criteria skip` gives the
   interview's wait back. His saved answer to that question, when one came, decides first: on
   his no, `lem criteria skip SLUG no` and the read; on his yes, `lem criteria skip SLUG yes`.

   **The grilling.** One agent, or two each alone, reads the criteria against the code for
   obstacles: what would stop the work or come back to him after his yes. It writes no plan.
   `lem criteria grill SLUG start` reads `criteria.md` of the task directory and prints the brief,
   the checkout and each agent to start by its number, with its answer file: the experts' seats
   whose agent this machine has, two of two model families where both start, and the fallback
   seat, of the same lab, in the second place when only one starts. Start each with
   `ask-experts`, on that brief and that answer file, and start `lem criteria grill SLUG wait`
   with `run-in-background`. As an agent ends, `lem criteria grill SLUG done --seat N --file
   ANSWER`. When its agent reports an error while time is left (no tokens, no such model, its
   tool not on this machine), or ends with no answer, or `done` refuses its answer, close it with
   `lem criteria grill SLUG done --seat N --why "WHY" --stand-in`, and start the agent it prints
   as `stand_in`, as you started the first; it refuses when no fallback can stand in, and then
   close the agent with `--why` alone. The wait only reads: it ends when no agent is open, or 8
   minutes after the start, twice the longest of 12 scouts on record (1.8 to 4.0 minutes, Lem's
   own repository, 2026-11-27 to 2026-12-01), and prints what `lem criteria grilled SLUG` prints,
   the agents still `open` and whether the bound `passed`. Then, in this order: record each
   answer file of an open agent that is there, `lem criteria grill SLUG done --seat N --file
   ANSWER`; then stop each agent still open and close it with no stand-in, `lem criteria grill
   SLUG done --seat N --why "did not end within 8 minutes"`. You close every agent, and an agent
   that is closed takes no other answer: what his page shows is what the record holds. Step 6 puts it on his page. When `start` prints
   no agent, it wrote nothing and prints the line `said`, which step 6 puts on his page in place
   of the grilling. The grilling asks him nothing: an obstacle goes on his page, and he changes a
   criterion or says yes. It runs once for a task's criteria, and not again after a change of
   his (step 6). Criteria a lead wrote and the fast track have no grilling: there a lead or a
   builder reads the code.
6. **His yes.**
   - *He typed it in the conversation before the read was in*: take it, and wait for the read
     and for the grilling's wait, when one runs, before you freeze anything: his early yes
     freezes nothing until the read is in or skipped and each agent of the grilling is closed.
     After a skip, his yes freezes nothing until the page of the next bullet showed him the
     skip's line and he answered it. When the read is in and nobody is confused and the families
     agree, and the grilling's `block` is empty (each agent ended with no obstacle and no view,
     or no agent could start), say so in one line with the grilling's `checks` or `said`, open
     no page, and freeze the criteria on that yes (step 7). When a criterion is flagged, the
     families split, or the grilling's `block` holds anything (an obstacle, a guess, a failure),
     open the page below: his answer there is his yes. An approval written before the read is in
     counts for nothing: the build starts only after the read's record (or its skip), so that no
     lead starts before a doubt reaches him; and `lem criteria approve` refuses while an agent of
     the grilling is open.
   - *Otherwise*, when the read is in or skipped and each agent of the grilling is closed
     (criteria a lead wrote have none), open one page through `ask-owner`:
     - the personas' result on top, for each persona and each model family, with a split
       between the families said first, in one line ("the Opus answers doubt criterion 1, the Sol
       answers do not"); after a skip, the line "The personas did not read these criteria,
       because each names only the developer. To have them read first, answer "No, read
       them"." in its place, which his Inbox's question of the criteria says too;
     - each criterion, with the scout's facts that shaped it beside it, and its case and its chart
       as the file has them (a chart as the page's diagram block);
     - a criterion a persona flagged as you wrote it, with the answers that flagged it quoted beside
       it. Never reword it before he sees it: what changes it is his;
     - the load and the directions;
     - the grilling, when one ran, as `lem criteria grilled SLUG` prints it: its `checks`, Lem's
       lines, as they are, then its `block` as it is, one code block of what the agents wrote,
       each agent's obstacles and its guess of how the work can be built, which the page shows
       as plain text and never as Markdown; a heading says that the guesses are no plan. When
       `start` printed no agent, its line `said` in their place. An obstacle is no question,
       and the page asks one yes as before; his Inbox's question of the criteria carries the
       same parts.
   He approves, or changes a criterion, the load, a direction or the set. A direction he changes
   goes into `directions.md` in his words and touches no criterion: his yes to the criteria is
   still to come when his answer did not give it. A change of a criterion or of the set is never
   his yes, here, in his Inbox, or as a No with a note that the board of Lem 0.4.6 took
   (`prompts/session.md`, "An answer the board took"); it changes the criteria and asks again:
   1. **His No first.** His change, typed or given on the page, is his No to the criteria he read,
      and it counts from the moment you take it: record it as the answer of the criteria's question
      before you write a word of the new text, `lem criteria change SLUG --typed --words "HIS
      NOTE"`. It refuses when an answer the board of Lem 0.4.6 took came first, and says which: a
      Yes there approved the criteria already, and the task goes on from that approval as step 7
      ends; a No there is the change, from the note he wrote there, and his typed words are not
      taken. Say in one line which answer you took and from where.
   2. **The new text, in your words.** Write each criterion his note changes again, in the form of
      step 4: one rule in plain language with a concrete example, with real names and values (his
      "criterion 2 must also cover empty rows" gives "An export keeps an empty cell and an empty
      row: order 1042 with no note and a blank line exports both"). Keep the rule his note gives,
      as a rewrite of the personas' that keeps its rule is taken, and leave every criterion his
      note does not touch word for word; a load his note changes takes his numbers. Write the
      whole file, `criteria.md` with that change and no test line, as `criteria-change.md` in the
      task directory: a session after you finds it there.
   3. **The change**: `lem criteria change SLUG --file TASK_DIR/criteria-change.md --words "HIS
      NOTE"`. It keeps the text he answered, writes the new `criteria.md`, and writes the hold
      `the criteria wait for the owner: changed from the owner's note`, so that the row of what
      waits comes back as a new question, with the old text beside the new; it approves nothing. Its
      refusal that his Yes came first is the one of the first part. When it refuses that nothing
      changed, the file still says what he answered: write the change again. A No on record whose
      note changes no criterion (a direction, a question) takes no change: a direction goes into `directions.md` in his words, a
      question gets its answer on the page of the next part, and `lem criteria change SLUG
      --unchanged` writes the hold `the criteria wait for the owner: the owner's note changed
      no criterion`, so that the row of what waits comes back as a new question for his yes to the
      same text. His No on record refuses every yes to the question he answered until one of the two runs.
      The change also takes a skip of the read back, and `--unchanged` keeps it. After a change
      of criteria whose read was skipped, judge the new text by the rule of step 5 before the
      page asks again: when each criterion still names only the
      developer, `lem criteria skip SLUG yes` again; else the read runs on the new text first, and
      the page of the next part comes with its result. His "No, read them" changes
      no criterion and asks for the read: after the first part, run `lem criteria skip SLUG no`,
      then `--unchanged`, then the read of step 5, in this order, so that no row of his waits
      while the read runs; the page of the next part comes with the personas' result.
   4. **Ask again**: the page again, through `ask-owner`, with his note quoted on top; each pair the
      change printed, a changed criterion's old text beside its new text with its number before and
      after, a removed one with its old text, an added one with its new text; the criteria it left
      as they were; when the load changed, `load_before` beside `load_after` as the change
      printed them; and one line on the read. For criteria the personas read before the change,
      that line says that they read the text before the change and not this one: they do not
      read it again, and the pull request says that the criteria changed after their read. The
      grilling's lines stay, as `lem criteria grilled SLUG` prints them, with its line that they are
      of the criteria before the change: nobody grills the new text. For
      criteria whose read was skipped before the change, the third part judged this text: on
      top of the page is the personas' result of the read it ran on this text, or the skip's
      line of the bullets above when it wrote the skip again. A session after you takes the
      pairs and the loads from `lem criteria change SLUG --pairs`.
      After `--unchanged` the page has no pair and no such line: the criteria as they were, with
      what his note gave, and after his "No, read them" the personas' result of that read on
      top. His answer to this page is this step again: his yes, or another change.

   Only his yes approves the criteria: his yes to the page, or replied in his Inbox, is step 7,
   and a Yes the board of Lem 0.4.6 took approved them already (`by: owner` in `lem criteria
   approved SLUG`).

7. **Freeze them**: `lem criteria approve SLUG --file FILE`, on his yes and never on his change
   (step 6). After a change, FILE is `criteria.md` in the task directory, and his yes is to the
   text the page showed: the record keeps the `shown` that `lem criteria change` or its
   `--unchanged` printed, so that a text that moved since is approved by nobody, and no
   `--shown` is needed. `approve` refuses `criteria.md` of other bytes with `changed-meanwhile`,
   and another file with `shown-changed`: write the change again (step 6), and put it to him. The criteria are then kept word for word with a digest, and the plan's
   criteria have to be those, with only the test lines added: a criterion the build changes, adds or
   drops has its own record (`lem decisions criterion`), and the pull request is not green for it.
   His approval keeps the load too: an edit of `criteria.md` after it changes nothing that an
   agent reads, and a new load takes his yes again to a new file.
   Start no lead span before approval. The landing reads the typed interview and lead spans.
   Then the start of the build, `stages/start.md`: it may queue the task, and otherwise
   it writes the lead's state and hands the task to a fresh lead. Criteria that a lead put to him
   (a complete request) start nothing here: after his yes that lead builds on, as `stages/plan.md`
   says. A stop between the approval and
   the hand-over loses nothing: the session opened after it reads the record. The landing refuses a task on the standard track
   whose criteria nobody read and whose read was not skipped (step 5), one whose read found a
   doubt with no yes of his after it, and one that had an interview and whose criteria carry no
   approval of his, nor one with `--alone` in a task of the night: a clear read is no yes.

**Without him.** A task of the night (`night` in `lem task show SLUG`) takes these steps with no
question to him: your guess for each question left, each logged, `lem decisions log SLUG --by lem
--what "THE QUESTION" --chose "YOUR GUESS" --why WHY`; the personas' read, which a task of the
night never skips; each criterion it flagged settled as "A flagged criterion without him" in
`stages/ladder.md` says; then `lem criteria approve SLUG --file FILE --alone` with the criteria as
the ladder left them, and the end of step 7. The read's answers go into the pull request.
When he leaves a task of the day, nothing is written: the question or the page waits in this
session, and the interview's owner hold stays in place: the interview and his yes to the criteria
always wait for him.
