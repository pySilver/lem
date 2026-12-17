# The interview and the acceptance criteria

For the standard track with an interview, after "The request" wrote the task's brief and the state
`held` with `the interview waits for the owner` (`stages/new.md`), and for criteria that wait for
his yes. It runs in the task's own session, with him, and ends with the hand-over to the build and
criteria he approved, which the lead may not change without the record saying so. An autonomous
task goes on without him ("Without him", at the end). A session that ended early is opened again
on his word (a click on the board's row, or the command its line in a bare `/lem` names), and
goes on from the files these steps write: each step writes as it comes, never after the last
question.

Criteria that wait for his yes with no interview (a lead's, of a complete request) start at step
6, from the lead's `report.md`, which holds them on top with the personas' read: write them into
`criteria.md` with no test lines, and put them to him.

1. **Start the scout and the interview at once.** No scout starts for a fix whose investigation
   found its cause, nor for a task whose fast-track builder found a full change: wherever these
   steps name the scout's report, read the investigation's report, or that builder's `report.md`.
   None starts again when a `scout.md` is already in the task directory: a scout ran for a session
   before you. The scout is a fresh read-only agent that reads the code around the ask and returns
   facts, not a plan: `spawn-builder` with the brief

   ```
   Read `ROOT/skills/lem/prompts/scout.md` and follow it; Lem's root, which holds each file of Lem that it names, is `ROOT`. When you cannot read it, stop and say so.
   request: TASK_DIRECTORY/task.md
   checkout: the main checkout's absolute path
   task directory: TASK_DIRECTORY
   topics: TOPICS
   ```

   `TOPICS` is `flow.topics` of `lem settings show`, as a JSON list, written out in full: the
   topics Lem counts, of the base branch's committed settings, which the main checkout's own file
   may not be. `ROOT` is the `root` that `lem version` printed to you, written out in full: a
   scout that a seat of `lem seat run` starts may have no shell for `lem version`, and Lem gives
   it the read of that folder and of the main checkout, and no write in either.

   The interview does not wait for it: on 2026-11-16 a scout took 26.7 s in a tiny repository and
   116.5 s in Lem's own, 12 files opened in each (one request each), before it reported the
   nearest code and what was tried there, whose added time is not measured. Log the start of
   each: `lem task span SLUG scout start` as the scout starts, and `lem task span SLUG interview
   start` before the first question. The scout is your builder: its reply comes to you and is its
   report. Write it word for word into `scout.md` in the task directory, and log its end, `lem
   task span SLUG scout end`. It is the one place where knowledge of the code comes up to you,
   and only as facts for the criteria: you still read no diff and write no code.
2. **The interview.** **Its first questions: careful, the stop after the plan, a brainstorm
   first, and a mockup first.** Its first ask opens with three questions, and a fourth, the
   mockup's, when a person sees the outcome (below), each with Lem's guess as its `Recommended:`
   line and the guess's option first, before any question on what the thing is; the questions on
   the thing that are ready go into the same ask, after them, unless the guess is "Brainstorm
   first" or a mockup (below):

   ```
   :::question
   Careful? Lem's guess: no

   Careful adds a talk on the plan before any code, and the full review before the merge.

   1. You asked: "the export should show the gift notes".
   2. The read finds no topic of what must never go wrong.

   - [ ] Not careful — pro: the build starts after the plan, with no talk; cost: the review is only as large as the change needs
   - [ ] Careful — pro: the plan and the diff get the closest read; cost: the talk and the review add time before the merge (not measured)

   Recommended: Not careful

   Why: the read names no topic of what must never go wrong
   :::

   :::question
   Stop after the plan for your read, or build? Lem's guess: build

   The lead writes a plan before any code; this sets whether it waits for you there.

   1. You asked: "the export should show the gift notes".
   2. Your ask says nothing of a read of the plan first.

   - [ ] Build — pro: the lead builds after the plan, with no stop; cost: you see no plan before the code
   - [ ] Stop after the plan — pro: you read the committed plan before any code; cost: the build waits for your word

   Recommended: Build

   Why: the request sets no design, and you did not ask for the plan only
   :::

   :::question
   Brainstorm first, or the interview? Lem's guess: brainstorm first

   A brainstorm shows the ways to your result before the questions narrow it.

   1. You asked: "the export should show the gift notes".
   2. It names a result and no way to it.

   - [ ] Brainstorm first — pro: you pick a way among several before the questions; cost: one more session beside this one, on claude/fable:high, for some minutes of talk (a guess, not measured)
   - [ ] Interview — pro: the questions on the thing start here at once; cost: only the way you typed is looked at

   Recommended: Brainstorm first

   Why: the ask names a result and no way to it
   :::
   ```

   Each block takes the form of a choice on a page (`ask-owner`): its context, a story of his
   ask in his words and of what makes the guess (the read's topic, his words on the plan, the
   result and the ways his ask names), a pro and a cost on each option's line, and its `Why:`;
   `lem ask put` refuses a block that lacks one. Keep the lines short: the samples' blocks count
   115 to 118 of the 120 words a question holds (2026-12-11).

   The careful guess is the read's: "Careful", with its topic in the `Why:` line, when the read
   named one (`shape.careful` in `lem task show SLUG`), else "Not careful". The stop's guess is
   "Stop after the plan" when the record holds `plan_only` (his "plan only" in the ask), or when
   the request sets a design: it adds product code that later code will copy, a new data model, a
   new interface, or a first pattern such as a first service layer or a first use of a library in
   the product (the pattern test of `stages/plan.md`, step 2). A test, a check, a script for the
   developer alone, or a new column in an export that exists sets none. Else it is "Build". Read
   the request from his words in the ask, and from the scout's facts only when they came before
   the first ask: else a first use of a library is a guess from his words, and his answer
   corrects it. The rule is his of 2026-12-11; how often it guesses right on real requests is not
   measured. The `Why:` line names what the request sets, or his "plan only", or for "Build" that
   the request sets no design and did not ask for the plan only. "keep each customer's addresses
   in a table of their own" gets

   ```
   :::question
   Stop after the plan for your read, or build? Lem's guess: stop after the plan

   The lead writes a plan before any code; this sets whether it waits for you there.

   1. You asked: "keep each customer's addresses in a table of their own".
   2. That table is a new data model.

   - [ ] Stop after the plan — pro: you read the committed plan before any code; cost: the build waits for your word
   - [ ] Build — pro: the lead builds after the plan, with no stop; cost: you see no plan before the code

   Recommended: Stop after the plan

   Why: the request sets a new data model, a table of addresses
   :::
   ```

   One answer of his that keeps the guesses ("yes", "ok", Approve) keeps each; he changes one in
   the same answer ("careful, and build"). When the record already holds his careful word
   (`owner_careful` in `lem task show SLUG`: his words in the ask, or his "make it careful" after
   the first line), ask no careful question: say in one line "SLUG is careful by your word.", and
   log nothing new for it, since nothing clears his mark. Take his answers as they come, before the
   next question:
   - log each, as his, with `--typed "SENTENCE"`, one whole sentence of his answer as he typed it
     here, the proof of his word (`SKILL.md`, "His word carries its proof"). For his answer in his
     Inbox, `--reply ID` in place of `--typed`, and `--chose` the label he picked ("careful", "not
     careful", "build", "stop after the plan"): a "careful" label is what marks the task, and a
     note such as "Careful until the merge." would not. A reply proves only his pick or a whole
     sentence of his note on that answer, and the note's sentence is `--chose` only for a decision
     that has no label, such as "the split" ("One pull request"). His answer on a page proves no
     decision: ask him to type it here. His careful is `lem
     decisions log SLUG --by owner --what "whether the task is careful" --chose "careful until its
     merge" --why "HIS ANSWER" --typed "SENTENCE"`, which marks the task careful
     until its merge (`stages/correct.md`, "His careful word"); "not careful" with `--chose "not
     careful"`, never a `--chose` that starts with "careful", which would mark it; and the stop
     with `--what "the stop after the plan" --chose "build"` or `--chose "stop after the plan"`;
   - then the read again, with the words of the read before (`lem task show SLUG`: the type, its
     reason, the track, `--then interview`, and its order and the tasks it waited for when it has
     them), `--wait interview`, and: each `--careful` topic of the read before for careful, none
     for "not careful", which takes the read's topics off; `--plan-only` for the stop, `--build`
     for build, which clears a stop his ask asked for. Its `say` is the first line again: do not
     say it.
   His "not careful" is his word on the request only. The lead still reads its plan against the
   topics (`stages/plan.md`, step 2), and the review reads the diff against them: when either finds
   a topic in reach, the task is careful again, and the pull request says his answer and why it
   became careful. The pull request lists his two answers as his decisions.

   **The brainstorm question.** A brainstorm is a fresh agent that looks wide at the ask before
   the interview narrows it, shows him the ways to his result, and ends at his pick
   (`lem-brainstorm`). Lem's guess is "Brainstorm first" when the ask names a result and no way to
   it ("the export should show the gift notes"), or a way where several are possible, and
   "Interview" when it names the thing to build ("add the column gift_note after notes in
   orders.csv"). The rule is a guess from his words of 2026-12-08, not measured: his answer
   corrects it. The `Why:` line names what in the ask made the guess. The `cost:` of "Brainstorm
   first" names the `seat` that `lem seat show SLUG brainstorm` prints, which a project may set to
   another than Fable, and keeps its time labeled as a guess. When he picks "Brainstorm first"
   against the guess "Interview", his answers to the questions on the thing in that ask stay in
   `interview-notes.md`, which the brainstorm reads. Log his answer as his, `lem decisions log SLUG
   --by owner --what "brainstorm first, or the interview" --chose "brainstorm first"` or `--chose
   "interview"`, `--why "HIS ANSWER"` and `--typed "SENTENCE"` as above, which the pull request lists with the two above. On
   "Interview", the questions on the thing start. On "Brainstorm first", read
   `stages/brainstorm.md` and follow it; the questions on the thing wait for its end. A session
   after his answer finds it in `lem decisions list SLUG`, and on "brainstorm first" reads that
   file, which tells where the brainstorm stands.

   **The mockup question.** A mockup is a page of the outcome with made-up data that he tries
   before any criterion: Lem makes a version, he notes on it, Lem makes the next, until his "it is
   right" (`stages/mockup.md`). Lem's guess of its kind, by this rule, a guess from his words of
   2026-12-14, not measured; his answer corrects it:
   - no person sees the outcome (a job, a retry, a check, a change of stored data): no question;
   - made-up data cannot show the outcome (it needs a real repository's state, a live server's
     timing): no question. Say why in one line, "No mockup: the outcome needs a real repository's
     state", log it, `lem decisions log SLUG --by lem --what "a mockup first" --chose "no mockup"
     --why "WHY"`, and go on as after his "No mockup";
   - a click changes what the person sees (a button that opens a confirm, a tab, a form that
     answers): "Clickable";
   - one screen with nothing to change: "A quick look", one static page, nothing to click.

   "the order page gets a Refund button with a confirm" gets the guess "Clickable"; "each order
   row shows a gift-note chip" gets "A quick look"; "a failed export is tried once more" gets no
   question. A quick look is not the sketch: it comes before the criteria and takes his notes,
   version after version; the sketch comes once, on the criteria page (step 6). The `cost:` of a
   mockup keeps its time labeled as not measured.

   ```
   :::question
   A mockup first? Lem's guess: clickable

   You try made-up pages, and note them, before any criterion.

   1. You asked: "the order page gets a Refund button with a confirm".
   2. A click on Refund opens the confirm: two screens.

   - [ ] Clickable — pro: you click through both screens first; cost: versions to try before the questions (not measured)
   - [ ] A quick look — pro: one static page, nothing to click, that takes notes; cost: no confirm opens
   - [ ] No mockup — pro: the questions start at once; cost: a static sketch on the criteria page is your first look

   Recommended: Clickable

   Why: step 2, a click changes the screen
   :::
   ```

   Log his answer as his, `--what "a mockup first"` with `--chose "clickable"`, `--chose "a quick
   look"` or `--chose "no mockup"`, `--why` and `--typed` (or `--reply`) as above, which the pull
   request lists with the three above. His kind is the one made, also against the guess. On "No
   mockup" today's interview goes on: the questions on the thing, and the sketch on the criteria
   page. On a kind, the round of `stages/mockup.md` comes at the entry of the questions on the
   thing (below), after the brainstorm when one runs. No mockup question, and no line for it, in a
   task on the fast track, in one that came from there (its `criteria.md` says `Size: small`),
   whether its builder moved it (`stages/new.md`) or his word did (`stages/correct.md`), in an
   autonomous task ("Without him"), and in a task with no interview.

   **The questions on the thing.** **The mockup round comes first**, at this one entry, whatever
   led here (his "Interview", any end of a brainstorm, a session opened again): when his answer
   to "A mockup first?" in `lem decisions list SLUG` is a kind and `directions.md` holds no line
   `The approved mockup:`, read `stages/mockup.md` and follow it; the questions on the thing wait
   for its end. After it, read the approved version, `directions.md` and his notes on each
   version in `interview-notes.md`. Ask only what they leave open. Where his approval left
   a contradiction, settle that value here before the criteria, even on a restart. Take a
   question already put and keep his answer as `stages/mockup.md`, step 4, says. His approval
   stands.
   The interview is a meeting on six things: what the thing is, whether it is needed, why (and why now), for whom, what it affects, and the load it must hold.
   Each question carries your own guess, first among its options. While the task runs with him a
   line waits in this session alone, and his Inbox gets nothing of it until he is away from the
   Mac: then Lem's board server moves it once to the task's thread in his Inbox, and you ask
   nothing new until he answered it, there or typed here. A page goes at once to the task's thread
   in his Inbox and shows alone over this session (`prompts/session.md`, "While the owner is
   needed"). You write it in one of two forms. A question he answers with a yes to your guess, or
   by typing a value (a name, a number, a word), is a line: the bare yes or no, or one question in
   words, which stays one line in the terminal; that is the owner's own exception to the page,
   "something fixed choice, trivial, without additional context". A question that sets two or
   more options side by side, each with what it changes for a person, or that needs a picture or a
   chart, is a page. Each choice on it takes the form `ask-owner` gives ("A choice on a page"): its
   context, a story of one run in numbered steps with real names and values, a pro and a cost on
   each option's line, and your guess with its `Why:`; a flowchart at the message's top level,
   just above its block, when the choice changes the steps of a run; a sketch marked "Sketch, not
   the product" when he sees the result ("Where does the export put the gift note?" shows the CSV
   header of each option, and no chart, since a column's place changes no run). Put every
   question that is ready on that one page, never one page per question, with no explainer: he
   asks for one when he wants it, and `ask-owner` says how you make it then (`--kind
   interview`). The questions come from the
   `lem-interview-me` method (`load-skill`); its restate and its explicit yes are the criteria and
   his yes to them (steps 4 to 7), so nothing is restated before the criteria and he says yes
   once. What it affects comes from the scout's report: a fact of it that changes what he asked
   for, or whether it is needed, goes into a question as it comes ("the export already writes an
   empty cell for a missing value; keep that for the note?"), also when the report comes after
   the last question, before his yes; take his answer. It may be technical: he is a developer.
   The report's nearest code is no fact of that kind: it is the guess of the question on what it
   affects, first among its options, only while that question is still open, never a question of
   its own. The question's own prompt, not only a `Why:` line or an option, names its file and its
   symbol, what that code does in a few words, a revert or removed function the report names there
   with its commit, and that a yes makes it a direction the plan follows ("Build it the way
   `copy_notes` in `shop/invoice.py` keeps the notes of an invoice in their order? A yes makes it a
   direction the plan follows."): a line shows only the prompt, and a decision of Lem's keeps it
   as its `what`. Nothing holds the question open for the report: a question already put, answered
   or not, keeps its guess and is never put again for it, and when his ask already says what it
   affects, nothing is asked. The find then stays in `scout.md`, which the lead reads. With no
   nearest code, guess from the rest of the report.
   Ask only for the load figures that are missing, in plain numbers: how many (rows, items,
   requests, users, files: this feature's size), how fast it grows, and what must still hold at
   that size; the `## Scale` of the project's profile is your guess. A change with no load (a
   text, a rename, a page for one person) asks nothing: its load is `No load: REASON`. Each
   answer of his that sets the outcome goes into `interview-notes.md` in the task directory as
   it comes, one line each, the question in a few words and his answer as he gave it; a question
   that his ask, that file, `brainstorm.md`, `directions.md` or the approved mockup already
   answers is not asked again.
   After a brainstorm, read `brainstorm.md` in the task directory before the first question on the
   thing: its result, his pick and what he did not know answer what the thing is, whether it is
   needed, why and for whom as far as they go, and its `## Open` is what is left to ask. Ask only
   about a gap that can change the work.
3. **The directions.** What he names in the interview, a technology, a library, an approach, an
   option he picked between two, is a direction, and so is one he named in the talk that led to
   the ask (`talk.md`), and his pick of a brainstorm, which `stages/brainstorm.md` writes there
   from `brainstorm.md`. Write each into `directions.md` in the task directory as he names it, one
   line each, with his words. Keep his mockup choices there once, also one he first gave
   with his approval. In the outcome and the "done when" they override the mockup.
   His yes to the guess of the nearest code (step 2) is a direction
   too, written there with his yes. A guess nobody confirmed is no direction and stays out of
   `directions.md`, and its decision of Lem's names the file and the symbol of the code it rests
   on, which the question's prompt carries: in an autonomous task it is logged as "Without him",
   step 1, says, the question in the same words. That prompt's "a yes" is his yes: Lem's pick of
   it makes no direction. The lead's plan follows the directions; a plan that departs from one is a
   decision of the build (`stages/build.md`, "A choice in the build"). Then write `task.md` again
   with the outcome and the "done when" his answers gave, once the last question is answered, and
   beside `## Outcome` a `## Why` (why, and why now) and a `## Whether` (his answer, and what spoke
   against the work), one or two lines each. Read `SKILL_DIR/prompts/writing.md` first: the `##
   Outcome` is its story of what he will see, Today and After, with a chart when the change is a
   flow or a rule with branches. Once it is written, log the end of the questions, `lem task span
   SLUG interview end`, also when they ended with your guesses in an autonomous task.
   A defect outside the request, that he names or that the scout's report shows, is no part of
   the task, and the landing's polish pass takes it: write it to `outside.md` in the task
   directory, one line each, with its place (`path` or `path:symbol`) and what is wrong. Do not
   ask him whether to file it, and do not put it into the criteria.
4. **The criteria**, when the scout's report is in and not before. Write them from his words, the
   directions, the project's profile and the report, and after a mockup round from the approved
   version and his notes on each version in `interview-notes.md` too. Give each choice still in
   force in the criterion and its example. His choices override the mockup, even those he first
   sent with "It is right". Take his other notes too (his "name the customer" gives "Refund
   30 EUR to Anna?" in the example of the confirm's criterion). Leave the preview controls and
   **Copy choices** out. The form is the one `lem criteria show --help` shows: the
   `## Acceptance criteria` heading, the line `Size: full, because ...`, and numbered criteria, each
   a business rule in plain language with one concrete example, with real names and values. Each
   criterion with branches, an if-then rule, gets its flowchart under it, and each with more than
   one condition its numbered case, in the places `prompts/writing.md`, "In the acceptance
   criteria", gives: a set holds as many charts as it has such criteria, since he reads a chart
   more surely than the rule in words (his ruling of 2026-12-11). No test lines: the lead adds
   those. After them, and after `## How it works` when there is one,
   comes `## The load`, once: his numbers in one to three lines, or `No load: REASON`; a number
   a test can check cheaply is a criterion's example too. `lem criteria approve` checks only that
   the part is there, in that place, and is not a bare `No load`, and keeps it in his approval
   (`load` in `lem criteria approved SLUG`). Keep the file as
   `criteria.md` in the task directory (over the fast track's one criterion, when the task came
   from there; its approval keeps that text), and for each criterion the facts of the report that
   shaped it, which step 6 tells him. Read the size from the scout's facts, by the bar of
   `stages/feature.md`: when the ask holds two or more outcomes, each one pull request a reviewer
   reads in one sitting, or his ask says "as a feature" or "in parts", the criteria go in a group
   for each part as that file says. He need not ask for it: the groups are Lem's proposal, and
   his criteria page opens with it. Your read that the ask is large is a decision of the shape
   that Lem took without a question (step 6, "Left out / taken as given").
5. **Show them in the conversation, and start the personas' read in the same moment**, after
   the grilling's start: `lem criteria grill SLUG start` (the grilling, below) is the first
   command once `criteria.md` is written, before the read's start and before a skip; an
   autonomous task has no grilling ("Without him"). The read runs unless each criterion names
   only the developer. Decide that first, in this order: (1) in doubt, the read runs; (2) a person
   in a criterion's example counts as named; (3) a person who is not the developer of this
   repository counts, whatever the word (a reader, a colleague, a customer who calls an API, a
   person who looks at a page). When every criterion names only the developer, start no read and
   ask nothing (his ruling of 2026-12-02): write `lem criteria skip SLUG yes`, and put the
   criteria to him with step 6. Else write the criteria as plain text, each with the scout's facts
   that shaped it beside it, the load and the directions, and say that the personas read them now
   (a chart stays in the file and goes into the criteria's ask of step 6). The criteria are not
   put to him before the read is in.
   Log its start, `lem criteria read SLUG start --by lem`; the record below is its end. The read
   is the persona panel's "Reading acceptance criteria" mode (`load-skill`). It runs on one model
   family, the session's own: the agent of the task's newest session line, which runs now (the
   Claude seats in a Claude Code session, the Codex seats in a Codex session), never the settings'
   seat, which may change while it runs. A second family would add a wait to the criteria page of
   every standard-track task that nobody has measured against what it finds. So the record's `families`
   has one entry and the panel says that one family answered. A persona agent that does not answer
   leaves a partial read, which counts by his word of 2026-11-16 ("Thats fine - just log and
   proceed"): the record says who did not answer and why. A read in which nobody answered is
   written down too, with `--answered 0`, no `--family` and each source in a `--silent`, and
   started once more, the amendment's design. After a second such read in a row the criteria go
   on unread: the owner's yes of step 6 still freezes them, and the pull request is not green,
   with "the criteria were not read" first. The landing refuses a request whose newest read had
   no answer and was the first. When the answers are in, copy the panel's
   `criteria-read.md` into the task directory as `criteria-read.md`, with each answer below it,
   its persona and its family named, in its words: a session after you writes the cards of step 6
   from that file and asks for no second read. Then write the one event the landing reads:

   ```bash
   lem criteria read SLUG done --by lem --asked N --answered N --family FAMILY --silent "PERSONA, FAMILY: WHAT STOPPED IT" --criteria N --flagged N [--flagged-on N]... [--split] [--split-on N]... --digest DIGEST
   ```

   `--asked` is the personas the panel asked and `--answered` those of whom at least one family
   answered; `--family` is given once for each family that answered; `--silent` names each source
   that gave no answer, once for each, and none when every one did. The form counts the personas
   who answered and has no field for their names: check the panel's replies for those names.
   `--flagged` counts the criteria an answer called unexpected, confusing or wrong, and
   `--flagged-on` names each by its number; `--split` says that the two families answered a
   criterion differently, a doubt too, and `--split-on` names it. `DIGEST` is the `digest` field
   of what `lem criteria digest SLUG --file FILE` prints for the criteria file the personas read.

   **The skip.** The landing takes it only with an approval of his after it and before any lead
   of the task started; the pull request's details then say "the personas did not read these
   criteria, because each names only the developer", with his approval, and it stays green. `lem
   criteria skip` refuses it once a lead started, in a task on the night's path (`skip-night`), and
   in any other autonomous task (`skip-alone`). His "No, read them" and a change of the text take
   it back (step 6).

   **The grilling.** One agent, or two each alone, reads the criteria against the code for
   obstacles: what would stop the work or come back to him after his yes. It writes no plan and
   asks him nothing: an obstacle goes on his page as a card (step 6), and he says yes, changes a
   criterion or takes a way round. `lem criteria grill SLUG start` reads `criteria.md` of the task
   directory and prints the brief, the checkout and each agent to start by its number, with its
   answer file: the experts' seats whose agent this machine has, two of two model families where
   both start, and the fallback seat, of the same lab, in the second place when only one starts.
   When it prints no agent, it wrote nothing and prints the line `said`, which your cards file
   (step 6) carries in place of the grilling. Start each agent with `ask-experts`, on that brief
   and that answer file, and start `lem criteria grill SLUG wait` with `run-in-background`. As an
   agent ends, `lem criteria grill SLUG done --seat N --file ANSWER`. When its agent reports an
   error while time is left (no tokens, no such model, its tool not on this machine), or ends with
   no answer, or `done` refuses its answer, close it with `lem criteria grill SLUG done --seat N
   --why "WHY" --stand-in`, and start the agent it prints as `stand_in`, as you started the first;
   it refuses when no fallback can stand in, and then close the agent with `--why` alone. The wait
   only reads: it ends when no agent is open, or 8 minutes after the start, twice the longest of
   12 scouts on record (1.8 to 4.0 minutes, Lem's own repository, 2026-11-27 to 2026-12-01), and
   prints what `lem criteria grilled SLUG` prints, the agents still `open` and whether the bound
   `passed`. Then, in this order: record each answer file of an open agent that is there, as for
   an agent that ended; then stop each agent still open and close it with no stand-in, `lem
   criteria grill SLUG done --seat N --why "did not end within 8 minutes"`. You close every agent,
   and a closed agent takes no other answer. The grilling runs once for a task's criteria, and
   not again after a change of his (step 6). Criteria a lead wrote and the fast track have no
   grilling.
6. **His yes.**
   - *He typed it in the conversation before the read was in*: take it, and freeze nothing until
     the read is in or skipped and each agent of the grilling is closed. After a skip, his yes
     freezes nothing until the next bullet put the criteria to him with the skip's line and he
     answered them. When the read is in and nobody is confused and the families agree, and the
     grilling's `block` is empty (each agent ended with no obstacle and no view, or no agent could
     start), say so in one line with the grilling's `checks` or `said`, put no question, and freeze
     the criteria on that yes (step 7). When a criterion is flagged, the families split, or the
     grilling's `block` holds anything (an obstacle, a guess, a failure), put them to him as the
     next bullet says: his answer there is his yes. An approval written before the read is in
     counts for nothing: the build starts only after the read's record (or its skip), and `lem
     criteria approve` refuses while an agent of the grilling is open.
   - *Otherwise*, when the read is in or skipped and each agent of the grilling is closed
     (criteria a lead wrote have none), put the criteria to him through `ask-owner`, as the
     criteria's ask, which Lem writes itself; its page takes your explainer first (`--kind
     criteria`). The explainer opens with the story of what the task builds and why, from the
     `## Outcome` and `## Why` of `task.md`, and its Today and After name each criterion as a
     step of that story ("The export gets the gift note of each order, because the shop prints
     it on the packing slip", then criteria 1 to 3 in its steps), with each criterion's chart and
     case of `criteria.md` beside its step. While the task runs with him it is one page over
     this session, and nothing goes to his Inbox until he is away from the Mac. Your part is the cards file, `--cards FILE`:
     - the code check's one line, when a grilling read this text, from its answers (his ruling
       of 2026-12-08: "I just need to know if my criterias are realistic and reachable").
       `Code check: Reachable as written` when no obstacle stops a criterion; else each
       obstacle that stops one, by its place and the criterion, as
       `Code check: One obstacle stops criterion 3: board/rows.py`, or as
       `Code check: Two obstacles stop criteria 2 and 3: board/rows.py (criterion 2); board/rows.py (criterion 3)`.
       Which obstacle stops a criterion is your judgment. When no grilling read this text (none
       ran, the criteria changed after it, or each reader failed), Lem writes
       `Code check: none of this text (WHY)` itself, and refuses a line or an obstacle card of
       yours;
     - `### Criterion N: DOUBT`, for each criterion the read flagged or split: the case, the
       doubt in one line, two rewrites with what each costs, coded `3a` and `3b`, how to take
       one (No, with its code in his note), and `Lem's read:` with your pick. Take a persona's
       rewrite that keeps the rule first, `lem criteria rewrite SLUG --number N --was TEXT
       --now TEXT --by PERSONA`; reword nothing else: what changes it is his;
     - `### Obstacle K: PLACE stops criterion N`, K from 1, one for each pair the line names and
       for no other: "the code check, before your yes", where and why it stops the work, two
       ways round with their cost, coded `O1a` and `O1b`, and `Lem's read:`. Two obstacles at
       one place that stop two criteria are two cards. An obstacle that stops no criterion has
       no card: the closed fold "What the code check found" keeps every obstacle;
     - `## Left out / taken as given`: one item to a line, each with its reason in a few words
       ("A coordinator agent: his ruling of 2026-12-05"), from the out-of-scope lines of
       `task.md` and each decision of the shape that Lem took without a question, your read of
       the size when it proposes parts ("What counts as large: Lem's judgment from the code it
       read, since no plan exists yet"). With neither, leave the section out;
     - before the cards, when `start` printed no agent, its line `said`, and the scout's facts
       where a criterion needs them.
     Each card writes its case as numbered steps with real names and values, a pro and a cost for
     each way, and `Lem's read:` with your pick and why ("3a: the session makes it again, so
     nothing waits for you"). A card has 80 words at most, the other text 150 (unmeasured
     estimates, 2026-12-06); move detail into a closed fold, and close each fold.

     **The approved mockup.** When `directions.md` names an approved version (its line `The
     approved mockup:`), it takes the sketch's place: your explainer holds no sketch, and each
     criteria's ask of the task, also after a change of his, names it with `--mockup
     mockup-N.html` (`ask-owner`, "The criteria"). The page opens your explainer, then the
     version as it opened in its round, then the questions. Say in the explainer where his
     choices differ from it and what he left free. A change goes in a note on the criteria
     with his No. A note on the version there counts as a note on the criteria too. Keep
     the file as it is.

     **The sketch.** With no approved mockup (his "No mockup", or none Lem could show), when the
     outcome is something a person sees (a page, a layout, the text a command prints), your explainer shows a sketch of it beside its criterion: made-up data
     ("Task A", "Task B"), with the words "Sketch, not the product" on it; for printed text, a
     block of made-up output. Two, each marked ("Sketch A: a list", "Sketch B: cards"), when the
     criteria leave the layout open; none when no person sees the outcome. The fast track's one
     criterion is a line, with no explainer and no sketch. His note that picks
     one is a direction: write his words with the label and what it showed (`"B": Sketch B,
     cards`). At his yes, check his note and `directions.md` for a pick that still applies. When
     the approved page showed two sketches for a layout still open and he has no pick for it,
     write a `Layout open` line into `directions.md` with that page's labels and what they showed
     (`Layout open: Sketch A, a list; Sketch B, cards; no pick of the owner's`). The lead's pick is
     then a decision by the opening rule of `stages/ladder.md`, logged with its reason. A choice
     question of a page whose result he sees carries its own sketch, marked the same, inside its
     block (step 2, and `ask-owner`, "A choice on a page"). A sketch is
     never evidence (`prompts/writing.md`, "A sketch").

   He approves, or changes a criterion, the load, a direction or the set. One rule reads his
   answer, on the page, typed here or in his Inbox (`ask-owner`): his Approve or Yes with no note
   is his yes (step 7); a note that names a criterion or the set's scope is his No, also in doubt;
   a correction or withdrawal of a mockup choice is a change of the criteria (parts 1 to 4);
   a note that only gives a direction goes into `directions.md` in his words and touches no
   criterion, and it is his yes only with his own Approve or Yes; a page he closes is neither, and
   the criteria still wait in this session. Say in one line how you read each note. A change of a
   criterion or of the set is never his yes, wherever he gives it; it changes the criteria and
   asks again. A note that takes a way round (`O1b`) is his No and a direction (first and third
   parts): write it
   into `directions.md` with the obstacle's place ("Obstacle 1, board/rows.py stops criterion 3:
   way b"), then `--unchanged`. `3b` changes criterion 3 (second and
   third parts). His note "One pull request" on criteria with part headings, with his Approve or
   Yes, is his yes and a direction: write it into `directions.md`, log it as `stages/feature.md`
   says (`lem decisions log SLUG --by owner --what "the split" ...`), and no part is made. His
   note that orders parts ("the Android list after the iOS button") changes that part's heading
   mark, `(after ios-save-button)` (`stages/feature.md`, "The criteria in groups"): it is his No
   and a change (first to third parts, `lem criteria change SLUG --file ...`), never a direction
   with `--unchanged`.
   **His note on the attached file.** A note he puts on a line of the copy of `criteria.md` that
   the Inbox's question of the criteria attaches is his note on the criteria, read by the same
   rule; its words, with the line of `criteria.md` it names, are HIS NOTE below. His "also cover
   empty rows" on criterion 2 is his change of criterion 2: the parts below, from the first. His
   "why 60?", which changes no criterion, is his No too: record it as the first part says, answer
   it in the thread, and run `--unchanged` (the third part).
   1. **His No first.** His change, typed, given on the page or put as a note on the attached
      file, is his No to the criteria he read, and it counts from the moment you take it: record
      it as the answer of the criteria's question before you write a word of the new text, `lem
      criteria change SLUG --typed --words "QUOTE"`, with the question it answers, where it
      came from, and the proof of his word that place gives (`ask-owner`). Quote one whole
      sentence he typed or wrote on the page. In the Inbox, use the reply that
      sent his pick. Quote one note or one whole sentence from his answer or
      that reply's body, or "No" for a bare No with changes in separate replies.
      If he typed several messages, read all his corrections to this question in
      order before you record his No. Do the same on `owner-word-ambiguous`.
      Quote a sentence that identifies one message with a change that stands.
      For a clear withdrawal, quote the withdrawal. Never use a sentence
      he has since corrected or unrelated words just because they are unique.
      Case, spaces and end marks alone cannot distinguish quotes.
      If his choice is unclear or no sentence identifies such a message, use
      `ask-owner` to get his whole correction, withdrawals too, in one sentence
      with distinct words. Quote that sentence.
      For parts 2 and 3, use all his messages on this question. Read the Inbox
      replies in `answer.other_notes.before` and `.after` around `answer.context`,
      or all his typed corrections or page notes. On a restart, follow
      `stages/criteria-note.md`. HIS NOTE is his whole correction in his words,
      withdrawals too. A separate reply proves no pick. Take only his corrections
      to this question into HIS NOTE, the directions and the criteria. Handle
      unrelated words separately.
      If the correction is unclear, confirm it through `ask-owner` first.
   2. **The new text, in your words.** Write each criterion his note changes again, in the form of
      step 4 (his "criterion 2 must also cover empty rows" gives "An export keeps an empty cell
      and an empty row: order 1042 with no note and a blank line exports both"). Keep the rule his
      note gives, as a rewrite of the personas' that keeps its rule is taken, and leave every
      criterion his note does not touch word for word; a load his note changes takes his numbers.
      For a mockup choice, after his No is on record and before you write the file, append
      his words once to `directions.md`, naming the choice he replaces or withdraws. Do this
      on a restart too. Carry the change into `task.md` (outcome and "done when"), the criteria
      and their examples. What he withdrew binds nobody even where the mockup shows it. What he
      did not mention stands. When spaces in a label matter, spell out their count
      in the criterion: a change of spaces alone reads as the same criterion.
      Write the whole file, `criteria.md` with that change and no test line, as
      `criteria-change.md` in the task directory.
   3. **The change**: `lem criteria change SLUG --file TASK_DIR/criteria-change.md --words "HIS
      NOTE"`.
      Its refusal that his Yes came first is the one of the first part. When it refuses that
      nothing changed, the file still says what he answered: write the change again. A No on
      record whose note changes no criterion (a direction, a question) takes no change: a
      direction goes into `directions.md` in his words, a question gets its answer before the ask
      of the next part, and `lem criteria change SLUG --unchanged` writes the hold `the criteria
      wait for the owner: the owner's note changed no criterion`, for his yes to the same text.
      His No on record refuses every yes to the question he answered until one of the two runs.
      The change also takes a skip of the read back, and `--unchanged` keeps it. After a change of
      criteria whose read was skipped, judge the new text by the rule of step 5 before the next
      part asks again: when each criterion still names only the developer, `lem criteria skip SLUG
      yes` again; else the read runs on the new text first, and the next part comes with its
      result. His "No, read them" changes no criterion and asks for the read: after the first
      part, run `lem criteria skip SLUG no`, then `--unchanged`, then the read of step 5, in this
      order; the next part comes with the personas' result.
   4. **Ask again**: the criteria's ask again, through `ask-owner`, which Lem writes from the new
      `criteria.md`, in its one place, and which withdraws the older one and closes its page. Its
      grilling's lines stay, marked as of the criteria before the change: nobody grills the new
      text. Lem puts his note, quoted, inside the question, each pair of `lem criteria change SLUG --pairs` in place, and one line on the
      read. For criteria the personas read before the change, that line says that they read the
      text before the change and not this one: they do not read it again, and the pull request's
      details say that the criteria changed after their read. For criteria whose read was
      skipped before the change, the line is the result of the read the third part ran on this
      text, with your cards as above, or the skip's line when it wrote the skip again.
      After `--unchanged` there is no pair: his note in the question, the criteria as they were,
      what his note gave (a direction in the directions, the answer to his question in the
      thread), and after his "No, read them" the personas' result of that read, with your cards.
      His answer to this ask is this step again: his yes, or another change.

7. **Freeze them**, on his yes and never on his change (step 6). His yes to the criteria's ask
   is recorded with the approval in one write, which also closes its page or withdraws its
   question in his Inbox (`ask-owner` gives the command for each way it comes). His yes typed
   with no ask put is not yet his yes: Lem refuses an approval in his name that it did not ask
   for (`owner-word-unasked`), so put the criteria's ask first (`lem ask put SLUG --criteria`,
   `ask-owner`), and his answer to it is his yes or his No. His yes typed after the ask but before
   the read was in is `lem criteria approve SLUG --file FILE --typed "SENTENCE"`, `SENTENCE` one
   whole sentence of a message he typed after the ask reached him, which closes a criteria's page
   that runs too, as his typed No of step 6 does.
   Either keeps the bytes he
   answered: the ask keeps the mark of the text it showed, and after a change the record keeps the
   `shown` that `lem criteria change` or its `--unchanged` printed. `approve` refuses `criteria.md` of other bytes with
   `changed-meanwhile`, another file with `shown-changed`, and an answer to an older ask with
   `older-text`: write the change again (step 6), and put it to him. The criteria are then kept word for word with a digest, and the plan's
   criteria have to be those, with only the test lines added: a criterion the build changes, adds or
   drops has its own record (`lem decisions criterion`), and the pull request is not green for it.
   His approval keeps the load too: an edit of `criteria.md` after it changes nothing that an
   agent reads, and a new load takes his yes again to a new file.
   Start no lead span before approval.
   Then the start of the build, `stages/start.md`: it may queue the task, and otherwise
   it writes the lead's state and hands the task to a fresh lead. Criteria approved with part
   headings and no "One pull request" of his go to "The split" of `stages/feature.md` in its
   place; in a task whose record holds `plan_only` they take `stages/start.md` all the same, and
   its lead plans the whole, which his Build splits (`stages/plan.md`, step 3). Criteria that a
   lead put to him
   (a complete request) start nothing here: after his yes that lead builds on, or splits, as
   `stages/plan.md` says. A stop between the approval and
   the hand-over loses nothing: the session opened after it reads the record. The landing refuses a task on the standard track
   whose criteria nobody read and whose read was not skipped (step 5), one whose read found a
   doubt with no yes of his after it, and one that had an interview and whose criteria carry no
   approval of his, nor one with `--alone` in an autonomous task: a clear
   read is no yes.

**Without him.** An autonomous task (`autonomous` is true in `lem task show SLUG`: the key
`--auto` or the night opened it) takes these steps with no question to him, from its first:

1. Each question of the interview takes your guess, first among its options, logged with `lem
   decisions log SLUG --by lem --what "THE QUESTION" --chose "YOUR GUESS" --why WHY`, and put no
   ask. The first two of step 2 are such questions: careful takes the read's guess, logged as
   `--what "whether the task is careful"` with `--chose "not careful"`, or with `--chose
   "careful: TOPIC"` when the read named one, and the read stays as it is; the stop takes build,
   logged as `--what "the stop after the plan" --chose "build"`, whatever step 2 would guess, also
   for a request that sets a design: it is the one guess such a task does not take, since an
   autonomous task never stops at its plan (his answer of 2026-12-11). The pull request lists both as decisions of Lem's. The third, the
   brainstorm, is not asked and logs nothing: a task without him has no brainstorm. Nor is the
   fourth, the mockup, which logs nothing either: a task without him has no mockup. Then end the
   questions as step 3 says.

   **His note on the criteria**, when a reply of his in the criteria's open question carries one
   (a task that went on without him in its middle, on the release before), is listed by `lem ask
   show SLUG`. Take each with `lem ask took SLUG --inbox REPLY`, and read the `notes` it gives by
   the rule of step 6, before step 2. The approval without him never comes before you took his
   note.
   - A note that names a criterion or the set's scope is his No: step 6's parts 1 to 3 (`--typed`
     with the question it answers, `--source inbox` and `--reply REPLY`, the new text in `criteria-change.md`,
     `lem criteria change --file`), and not its part 4. The read of step 3 then runs on the new
     text, and step 5's `--alone` approves it.
   - A note that only gives a direction goes into `directions.md` in his words, and then his pick
     decides, as `ask-owner` says for the criteria. His Yes, or his Approve with no pick of No, is
     his own yes: `lem criteria approve SLUG --shown MARK --question ID --source inbox --reply
     REPLY`, with the id and the mark that `lem ask show SLUG` gives under the ask's `criteria`
     and the id of his reply, and the end of
     step 7, with no read and no `--alone`. His No is his No with that note (the `--typed` of
     step 6's part 1), then `lem criteria change SLUG --unchanged`, then steps 3 and 5. With no
     pick and no Approve, steps 3 and 5.
   - On the fast track `lem criteria change` refuses the change: his words go into `criteria.md`
     as "The fast track" of `stages/new.md`, step 1, says, with no `--typed` and no new ask; then
     the read of step 3 on the changed criterion, and step 5's `--alone`.

   `--alone` withdraws each criteria's question that still waits, with the line "No longer asked:
   the criteria were approved without you"; his No recorded with `--typed` closed it before.
2. The criteria of step 4, and no grilling. A grilling that started before ends by its wait
   first.
3. The personas' read of step 5, which such a task never skips, also when each criterion names
   only the developer (`skip-night`, `skip-alone`).
4. Each criterion it flagged settled as "A flagged criterion without him" in `stages/ladder.md`
   says. When a pick changed the text of a criterion, the read of step 5 runs again on the
   changed text, with its record, before the approval: `--alone` approves only the criteria whose
   digest the newest read recorded. A criterion that this read flags and that the ladder has not
   settled yet takes the ladder too; one it settled keeps its pick.
5. `lem criteria approve SLUG --file FILE --alone` with the criteria as the ladder left them, and
   the end of step 7. Nothing refuses it because he wrote the request himself, said No to the
   criteria or changed them before. Criteria in groups for parts take Lem's proposal with this
   approval: log it as a decision of Lem's, `lem decisions log SLUG --by lem --what "the split"
   --chose "three parts: PART-A (independent), PART-B (after PART-A), PART-C (after PART-A)"
   --why "WHY"`, each part with its need as its heading's mark gives it, which the feature's pull
   request lists, then "The split" of `stages/feature.md`. Each part's pull request into `feature/SLUG`
   waits for his merge as any task without him does, and only he merges `feature/SLUG` into the
   base.

When he leaves a task of the day with no word, nothing is written: each question waits in its
place, and the interview's owner hold stays: the interview and his yes to the criteria wait for
him.
