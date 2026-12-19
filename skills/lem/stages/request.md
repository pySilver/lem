# The request

The task's own session, in the shape, from its first message: a new session, or the owner's own
after his `here` (`opened because: here` in `session.md`), which hands the task to a new session
when the shape ends. An ask that says "as a feature", "in parts" or "part of NAME", a task
whose criteria have part headings (the interview's or a lead's proposal of parts, or his words),
and a task that `lem task show SLUG` gives `part_of` or `parts`, also read `stages/feature.md`.

A task whose record names the task it came from (`resumed_from` in `lem task show SLUG`) and holds
no read yet, or that has `learned.md` in its task directory, is a request a resume or a start
again made: read `stages/resumed-request.md` before the first question.

1. **The type and the track of the request**, from the ask's words alone, before anything reads
   the code. The type is a Conventional Commits type and the branch's type; the track is the fast
   track or the standard track, and step 4 takes it. The words after each type are hints for your
   judgment, not a list to match:
   - *fix*: something is wrong today ("broken", "shows 0", "since yesterday", "fails again");
   - *feat*: something that is not there ("add", "allow", "let me", "support");
   - *refactor*: the code changes and the behavior does not ("rename", "move", "split", "clean
     up");
   - *perf*: the same result, faster or with less ("slow", "faster", "takes minutes");
   - *test*: tests and nothing else ("cover", "a test for");
   - *docs*: a document and nothing else ("document", "explain in the README"). A typo in the
     README is docs: the type is what the ask is about;
   - *chore*: work no user of the product sees that is no refactor ("upgrade", "bump", "the CI");
   - *question*: the answer is a report, not a change ("why", "find out", "check if", "how
     often"). It commits nothing.

   The *fast track* is for one plain change: the ask yields one acceptance criterion in his own
   sentence, is in reach of no topic below, and leaves no question open, whatever its type. A fix
   whose one rule is plain from the ask's words ("the button says Save, not Submit") takes the fast
   track at once. A symptom whose cause the ask does not show is investigated first (step 4), even
   when the fix may turn out to be one line. Every other ask takes the *standard track*, whatever
   its type and however few lines it may change. Read `plan_only` in `lem task show SLUG` beside
   the ask's words: when it is true, he asked for a plan to read (in his words, or beside a ticket
   whose text is the ask), and the task takes the standard track whatever the ask's text says, with
   its interview, its criteria, the personas' read and his yes; the lead stops at the committed plan
   by that record, and the line of step 8 says so ("Standard track, because you asked for its plan:
   ..."). A plan's criteria always say `Size: full`, and `lem criteria` and `lem land` refuse a plan
   that says `Size: small`.

   In the same look, read the ask's words against each topic of `flow.topics` in `lem settings
   show`. No code matches a topic and no file name settles one: the question is whether the change
   the ask wants could reach that thing. When it could, the read of step 8 takes
   `--careful "WHAT IT COULD REACH"`, once for each topic
   (`--careful "this changes how a customer is charged"`), and the line of step 8 names it first.
   When the investigator's report or the scout's comes in, read its facts against the topics again:
   a topic it finds in reach that the ask's words did not show is told to the owner in one line,
   the same way (the scout lists the topics in reach, with the file and symbol that show each).

   In the same look, read whether his words put the whole task after another task: "after X", "when
   X lands", "once X is merged", with capital letters and a colon or without, whether or not the
   task needs anything of X. That is his order, and step 7 queues the task by it. X is a task that
   `lem task list --ended` lists, named by its slug or in his own words ("when the gift note task
   lands"). Words with "after" that order no tasks are no order: "after a refund the invoice shows
   0" is a symptom; and an ask that only names a task ("the card of gift-note-in-export cuts its
   title") is about that task, not after it. A task that landed or was answered has met his order
   already: the order adds no wait, and step 7 still reads the need. A task that was dropped never
   brings its result: step 7 queues the task after it all the same, and it stays `queued` for his
   word. When his words name no task you can tell (a slug with a typo, words that fit no task or
   more than one), never start the task against the order: the order is a read for the one
   question below.

   **His answer to the fast line of the open.** Count it only for his own plain change on
   the fast track, with no topic in reach, in the very session that took the task on his
   `here` in `stages/new.md`, step 5. Before the first `lem task read`, log his answer:

   ```bash
   lem decisions log SLUG --by owner --what "whether the task is careful" --chose "not careful" --why "his answer to the fast line" --typed "SENTENCE" --task-session
   lem decisions log SLUG --by owner --what "the track" --chose "fast track" --why "his answer to the fast line" --typed "SENTENCE" --task-session
   ```

   For "here careful" use `--chose "careful until its merge"` on the first command. Keep
   `--track small`. Use the same whole sentence he typed for both. On a refusal of the first,
   say why and skip the second. On `new`, a refused `here` or a different track, his answer
   sets the place only. Without a proven answer, the fast track asks its line at step 4 of
   `stages/start.md`. A ticket somebody else wrote still takes its own approval, in `stages/fast.md`,
   step 1.

   **One question when the read is not clear.** When the words and what you looked at do not settle
   the track, the type, whether it is careful or the order, ask once, in one line with your guess
   first, before the read of step 8: "I read this as a fix for the fast track: one rule in
   `shop/dates.py`. Fast track? (y/n)", or "Is the 0 wrong today, a fix, or do you want a new rule
   for refunds, a feat?" (his example of 2026-11-16: "From such input its kinda hard to deduct if we
   want to investigate the bug or its a feature request."). Before you ask it, put your guess and
   the question on record, `lem task read SLUG --type TYPE --why "WHY" --track TRACK --wait
   request --question "THE QUESTION, YOUR GUESS FIRST"`, with no `--order` and no `--after`: it
   prints no `say`, the task stays `shaping`, and the hold's line, `the request waits for the owner: `
   and the question, is its row in "Waits for you". While the task runs with him, ask it in the
   session in the same words: it waits here alone until Lem's board server moves it to his Inbox
   (`prompts/session.md`, "While the owner is needed"). A session that takes the task up reads that
   line and its place (`hold_line` and `hold_place` of `lem task show SLUG`): for `session` it asks
   the question again in the session, and for `inbox` it says in one line that the question waits
   in his Inbox and asks nothing. His answer is the read of step 8, with no `--wait`.

   A question on the order names each answer: each open task that fits his words, and "no order":
   "Queue this after gift-note-in-export, after gift-note-on-invoice, or no order?". When one task
   fits, or none, it names your guess, another task and "no order": "Queue this after
   gift-note-in-export, after another task (name it), or no order?". When another read is unclear
   too, the one line holds that guess beside it, and the order keeps its answers: "Fast track, and
   queued after gift-note-in-export, after another task (name it), or no order?". His yes queues the
   task after the task you guessed, and a task he names queues it after that one. His "no order"
   drops the order: log it, `lem decisions log SLUG --by owner --what "the order of the ask"
   --chose "no order" --why "his answer" --words "HIS WORDS" --typed "SENTENCE"`, a whole sentence
   of his answer as he typed it, and step 7 still reads the need. An
   answer that still names no task you can tell holds the task for him, as below. One question at
   most; his answer settles it, and you go on. A clear read asks nothing here: on the standard
   track the interview opens with the group of settings (`stages/interview.md`, step 2).
   The fast track asks only for an answer it lacks (`stages/start.md`, step 4).

   In an autonomous task (`autonomous` in `lem task show SLUG`), a night's too, ask nothing: take
   the standard track, and careful in doubt, and log each other guess with `lem decisions log SLUG
   --by lem`. Its order asks nothing either, and the read takes each task his order names on its
   own. A name that fits one task or more gives `--after` once for each of them; log what you took,
   `lem decisions log SLUG --by lem`, with his words. A name that fits none was asked of him at the
   open (the paragraph of `--auto` in `stages/new.md`, step 3), and his answers are his decisions
   "the order of the ask" in `lem decisions list SLUG`, one for each name he was asked about, the
   name in its `why`: a name he answered with a task gives `--after` that task, with no `--fits`; a
   name he answered with "no order" is dropped alone, and gives nothing. The read keeps `--order
   "HIS WORDS"` while any `--after` is left; with none left it takes no `--order`, no order holds
   the task, and step 7 still reads the need. A name that fits none with no answer of his on record
   (a task opened before the open asked) is read with `--order` and no `--after`, below, also when
   another name fits: the hold `owner: order` has its place in his Inbox, the board's server sends
   him its question, and the task builds nothing before his answer. Ask nothing yourself: say in
   one line that the question waits in his Inbox. His reply to the server's message is his answer:
   read it in the task's thread, as `inbox-reply` says for his order (`lem ask show` lists no such
   reply), and log it for each name it answers in the form the open logs, with `--words "HIS
   REPLY"`. Then read the request again as above, with `--after` for each task that fits and the one
   he named. A name his reply leaves open keeps the hold: say in the thread which name still waits.
   A task of the night keeps its own path: when none fits, the read takes no order, and you log what
   you took with his words; `--order` with no `--after`, below, is for a task that runs with him or
   one the key `--auto` opened, and `lem task read` refuses it for a night's task, and
   `--wait request` for every autonomous task (`autonomous`).

   For the order, when exactly one open task fits his words, take that one: step 7 queues the task
   after it, with `--fits` on its read, and you log the read, `lem decisions log SLUG --by lem`,
   with the task you took and his words. When none fits, or more than one, read the request with
   his words and no task to queue behind, and no path yet:

   ```bash
   lem task read SLUG --type TYPE --why "WHY" --track full --order "HIS WORDS" --question "THE QUESTION, YOUR GUESS FIRST"
   ```

   `--order` takes the words of his that give the order, on one line, and `--question` the one
   question on the order that you ask him in the session, in the same words. With no `--after`, it
   puts the hold `owner: order` on the task, and the task into the list of what waits for him (`lem
   waiting`). A read that names no path prints no `say`: the task gets its first line when he
   answers, and its row in "Waits for you" tells him that it waits. Start nothing: the task waits
   for his answer to the one question (`prompts/session.md`, "What comes next"). His answer is the
   read again, with the path: with `--after` and the task he names it is the queue of step 7, and
   for "no order" it is the read of step 8 with no `--order`. `lem task show SLUG` gives the type
   as `type`. When he changes the type later, read the request again with his type; `lem task read`
   refuses a task past its shape, and its refusal names the way on.
2. **The branch** is `<type>/<slug>` with the type of step 1, unless the project's `AGENTS.md`
   gives its own scheme, or a resume made it (`stages/resumed-request.md`). For a question, choose
   the type of the change its answer would most likely lead to, and say why in one line after the
   line of step 8; its branch gets a commit only when the investigator commits a test of a bug. The
   branch's type binds nobody; each commit carries its own. For a ticket, the branch is the name the
   tracker gives for it, when it gives one.
3. **`task.md`** in the task directory:
   - the ask, verbatim; for a ticket, its id, its link, its title and its description as written;
   - the type, with its reason (step 1);
   - the outcome in one or two sentences, as the person it is for would see it, under `## Outcome`;
     for the standard track from a complete request (step 4), the story of `prompts/writing.md`
     instead (read it then);
   - done when: the evidence that shows the outcome, each line something a command or a look at
     the product can show;
   - out of scope, when the ask has an obvious neighbor this task leaves alone.

   Write it from the ask, `talk.md` when it is there, the project's profile and the rulings. Do
   not read the code for it: a "done when" line that needs the code is the lead's to sharpen in its
   plan. Log a line you put out of scope by yourself with `lem decisions log SLUG --by lem --what
   "out of scope: THE LINE" --chose "left out of this task" --why "WHY"`.
4. **Which path.** Choose one:
   - *the investigation first*, for a fix whose cause the ask does not show and for a question: at
     step 8, read `stages/investigate.md` and follow it. For a fix, its report then takes one of
     the paths below; a question ends with its answer.
   - *the fast track*, as `stages/fast.md` says.
   - *the standard track from a complete request*: the whole context and a defined outcome are
     written already: a ticket whose description says what is wanted and how to tell that it is
     done, a backlog item whose options are settled, an investigation's report that settles what is
     wanted. No interview: the lead writes the criteria from the code and has the personas read
     them (`stages/plan.md`, step 1). He can say "interview me", and then it takes the standard
     track with an interview. A ticket, an item or a report that asks for one plain change takes
     the fast track all the same. A ticket or a backlog item that somebody other than the developer
     at the terminal wrote (its creator as the tracker gives it, or the author of the item's file in
     `git log`; in doubt it is somebody else's), and every item of the night, is a complete request
     too and gets no interview, and its criteria wait for his yes: its read takes `--someone-else`,
     its brief carries the line `request by: someone else`, and its lead stops for him after the
     personas' read, also when nobody was confused (`stages/plan.md`, step 1). Lem is no filter of
     the tickets that come in: nothing scans one for an attack.
   - *the standard track with an interview*, for every other ask: the interview, then the criteria
     he approves, here in this session: at step 8, read `stages/interview.md` and follow it.

   Steps 5 to 7 write what the line of step 8 reads, and step 8 records the read of the request,
   which says that line; a task that waits by step 7 gets its read there.
5. **The fast track's criterion and brief**: on the fast track, steps 1 and 2 of `stages/fast.md`,
   now.
6. **The brief** of a lead, on the standard track, also one with an interview: write it now, with
   every line the ask already gives. Read `stages/lead-brief.md` and follow it.
7. **Does it wait for another task?** In two cases, and in no other:
   - *his order*, as step 1 read it, while the task he named has not landed or been answered;
   - *a need*: the later ask needs what the earlier one changes, while the earlier one has not
     ended (not landed, answered or dropped): it names the earlier one's result, or it makes no
     sense before that result exists.

   His order queues the task here, on every track. A need is asked here before the fast track's
   builder, an investigator or the lead of a complete request. On the standard track with an
   interview, the interview and his yes come first, for a task of the day, and `stages/start.md`
   asks the need after them (step 1). The scout and the criteria then read a base without the
   earlier task's result: a criterion that the result makes false is a change of the criteria, and
   the pull request is not green for it.

   Then queue the later one: the read of step 8 with `--after SLUG` of the earlier one, which moves
   it to `queued`. For his order, add `--order "HIS WORDS"`, the words of his that give the order
   as he typed them, on one line (a line break becomes a space). For a need, put what the task
   needs from the earlier one in one line of `handoff.md`. The read carries the type of step 1,
   each `--careful` topic of step 1, and the path that step 8 takes when the wait ends:
   `--then interview`, `--then fast` or `--then lead`, or `--then investigation` for an
   investigation that comes first (step 4). It is the first read that names the task's path, also
   after the hold of step 1: say its `say` as step 8 says.

   ```bash
   lem task read SLUG --type feat --why "WHY" --track full --then interview --order "After gift-note-in-export" --after gift-note-in-export
   ```

   Write `handoff.md` (`prompts/session.md`, "A change of phase"), and close this session, `lem
   session close SLUG --why handoff --when-unselected` with `run-in-background`. When that task is
   `landed` or `answered` and no checks or test runs wait on this machine, the board's server opens
   the task's session, or wakes it when it still runs, and the session goes on where it stopped
   (`prompts/session.md`, "What comes next").

   When that task is dropped and this task runs with the owner, it stays `queued`, no session opens
   for it, and the owner says whether it starts without that result or is dropped too. Its row of
   "Waits for you" names his two words, "start SLUG now" and `/lem drop SLUG`, which he types in
   any Lem session of this repository; `lem task may-start SLUG` refuses it, and names his word. On
   his word (his "start it", too, where the talk is about this task), run
   `lem task start SLUG --words "HIS WORDS"`, with his words as he typed them: it records them and
   takes the task out of the queue, and the task goes on as `stages/start.md`, "His word to build",
   says. On his `/lem drop SLUG`, drop it (`stages/correct.md`, "drop"). A dropped task is no task
   to queue behind again: what a task started past it still needs is planned inside it.

   In an autonomous task (`autonomous` in `lem task show SLUG`), a night's too, a dropped task asks
   him nothing and gives him no row: once no task it waits for still runs and no checks or test
   runs wait on this machine, the board's server opens or wakes its session, and `lem task
   may-start SLUG` refuses it with `after-dropped-decide`. Decide from the project's settings and
   notes, and log the decision first, `lem decisions log SLUG --by lem`. Then, when its work goes
   on without that result, read the request again with no `--after` for it: a feature keeps its
   parts, and a dropped part holds it no more. When it does not, drop it (`stages/correct.md`,
   "drop").

   Apart from that decision on a dropped task, only his word removes his order before that task
   lands or is answered: his "start SLUG now" (`stages/start.md`, "His word to build"). Two asks
   that only name the same thing (the same screen, the same file, the same function) each start on
   their own. Do not read the code to find an overlap the asks do not show; the landing settles
   that one, as a conflict at its rebase (`stages/land-repair.md`, step 2).
8. **The read of the request, and the line.** The read names the task's path (`--then`) and
   carries the type of step 1, its reason, the track, and each `--careful` topic of step 1 when a
   topic is in reach. After the hold of an order that named no task (step 1), it is the read after
   his answer that names the path. The path's first step records it, before anyone starts:
   - with an interview, here, then `stages/interview.md`; `--wait interview` puts the hold `owner:
     interview` on the task:

     ```bash
     lem task read SLUG --type feat --why "WHY" --track full --then interview --wait interview
     ```

   - an investigation: step 1 of `stages/investigate.md`, after the worktree, then its step 2;
   - the fast track: its read and its worktree on the branch TYPE/SLUG, each one command, then
     `stages/start.md`, step 4, which checks for his answer before it asks, moves the task
     to `building` after his answer (its step 3) and starts its builder, and
     step 3 of `stages/fast.md`; in a session that opened because `here`, that step hands
     the task to a new session after his answer, before the move:

     ```bash
     lem task read SLUG --type TYPE --why "WHY" --track small --then fast
     lem task worktree SLUG
     ```

     For a ticket or an item somebody else wrote, in a task of the day, the read is the wait for
     his yes of `stages/fast.md`, step 1, and the move to `building` comes after his yes;
   - the standard track from a complete request: the read with `--track full --then lead`, then
     steps 1 to 3 of `stages/start.md`. This session is the lead: then follow `brief.md`; nothing
     is handed over. A session that opened because `here` is the owner's own, and is no lead: after
     the move of step 3 it hands the task to a lead in a new session, as `prompts/session.md` says
     under "A change of phase", with `lem session next SLUG`, from `shape`;
   - a task that waits: the queue of step 7. When its wait ends, its session takes the path of its
     `then` here (`prompts/session.md`, "What comes next"), and prints no `say` for it again.

   That `lem task read` prints `say`, the task's first line to the owner, which Lem composes from
   the record and the task's files: the type, the criterion of `criteria.md` or else the outcome of
   `task.md` (else the ask) in his words, the branch of the brief or of the worktree, the track with
   its steps, what he must do, and the careful topic first. **Say the `say` as it is, as your
   first words to him in this session** (after the one question of step 1, when the read needed
   it), and no more. No scout, investigator or builder starts before it is said. His words that correct
   it ("make it careful", "take the standard track") are `stages/correct.md`, said back in one
   line. A read that prints no `say` for a task of the day, other than the hold of his
   order, names no path: look at its options again. A decision you took for him at step 3 is a
   second line, in your words. Nothing repeats the first line later: the next thing he hears is a
   question of the interview, the criteria, or the pull request; the board shows it on the task's
   Overview until its next move. A task of the night gets no `say` and tells nobody: the night's
   report names it.
