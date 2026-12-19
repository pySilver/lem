# new

`/lem new <what>`, or `/lem <what>` in plain words, in any session, opens one task, whose shape runs
in the session he typed it in or in an agterm session of its own, by his answer to one line.
`<what>` is the owner's words, a ticket or a backlog item. The session he typed it in opens the task
("Open the task"), then runs its shape on his `here`, or goes on with its own work. The task's own session
reads the request and chooses its path ("The request"), and carries the fast track to its merge
("The fast track"). Each other path is a file of its own beside this one, and the step that
chooses the path names it. An ask that says "as a feature", "in parts" or "part of NAME", a task
whose criteria have part headings (the interview's or a lead's proposal of parts, or his words),
and a task that `lem task show SLUG` gives `part_of` or `parts`, also read `stages/feature.md`.

## Open the task

The part of the session where the owner typed the request. The night takes the same steps, with no
talk to copy and no line of where the shape runs, and so does a retro or a scan that waits for his
reply in its review's thread, for a task that reply asks for. The board starts no task: a backlog item's button
copies its line `/lem new PATH`.

1. **An ask that is a ticket.** When the ask is a ticket's id or its URL and `lem settings show`
   gives a `tracker`, the tracker reads it (`load-skill` the skill `tracker.kind` names, its
   "read"): what the read gives as the ask is the ask, word for word (the ticket's text, its title
   only when the text is empty, never the comments under it), and `--ask` takes it in step 3. The
   same holds for one ticket's id or URL with words that ask for its plan only ("MBZ-12, plan
   only"), and the open of step 3 takes `--ticket` and `--plan-only`. When the settings have no
   tracker, run `lem session line TICKET --ask`, TICKET the id or URL as he typed it, and ask its
   `line` as it is: it says that this project has none and asks the owner for the ask in his
   words, and it waits on the board until a later line of the open or the open takes it off. When
   `lem task list` already lists a task with this ticket that is not `dropped` or `answered`, open
   no second one: say which task it is and where it stands.
2. **The slug.** Two to five plain words that say what the owner gets ("report-dates-stay-whole"),
   never a code. The slug of a `landed`, an `answered` or a `dropped` task is taken, and so is the slug
   of an open task with other words: add a word, as `lem task open` says when it refuses.

   **Where the shape runs.** With the slug, before any other question and before the open of step
   3, run `lem session place SLUG`. When he asks for the fast track in his own words ("fast
   task", "fast track"), add `--fast`. Never infer that request from the size of the change.
   When `asks` is true, ask its `line` as it is, with any model switch, last in this turn, in
   the terminal. The command puts it on the board until the open. No task exists for an Inbox
   question yet. His answer is `here` or `new` in his words. On the fast line he may add
   `careful`. If you cannot tell the place, repeat the line without another command.
   When `asks` is false (this session runs in no agterm session, is a task's own
   session, or runs the shape of a task), ask nothing: the task opens in a new session as below. Run no `lem session place` and ask nothing for an open with the key `--auto` (step 3),
   for the night (`stages/night.md`), or for a task that a waiting retro or scan opens on his
   reply in its review's thread (`stages/learn.md`, retro step 9; `stages/scan.md`, step 8): he
   answered from his Inbox and would not see a line in the terminal, and the job's next run may
   close the job's session, so the task opens in a new session. Then the open of step 3. His `new` goes on record right
   after it, before step 4:

   ```bash
   lem decisions log SLUG --by owner --what "where the shape runs" --chose new --why "his answer to the line of the open" --words "HIS ANSWER" --typed "SENTENCE"
   ```

   `SENTENCE` is the proof of his word: one whole sentence of his answer, as he typed it in this
   session (`SKILL.md`, "His word carries its proof"). His `here` goes on record at step 5, after
   the open that makes this session the task's.
3. **The task directory**, with the ask as the owner gave it:

   ```bash
   lem task open SLUG --ask "THE OWNER'S WORDS"
   ```

   For a ticket, add `--ticket ID`, and `--branch NAME` when the tracker gives a branch name for it:
   it checks that name. For a GitHub issue (`tracker.kind` is `github`), add `--ticket-repo
   OWNER/REPO` too, the repository of the issue's address that the read gave, never origin's as it
   is now. It refuses a ticket another task holds, and a slug whose branch another task holds,
   origin has already or the checkout has with no task: take another slug. The open takes off
   every line of an open this pane put on the board (steps 1 to 3), once the task's record is
   made. When no task of the request opens, run `lem session line --off`: he drops the request
   before the open, or its open refuses for good after his answer (a ticket another task holds,
   say, or step 1 finds the task that holds it). A taken slug or branch is no such refusal: the
   open under another slug takes the lines off.

   When his words ask for a plan only ("plan only", "just the plan", "stop at the plan", or `/lem
   plan` typed from habit), the ask is the whole line as he typed it, but for a ticket, whose ask
   is its text (step 1), and the open takes `--plan-only`: the record keeps it, and the task's
   first line says that its lead stops after the plan.

   ```bash
   lem task open SLUG --ask "THE OWNER'S WORDS" --plan-only
   ```

   When the last word of his line, after `/lem new` and the ask, is the bare key `--auto`, outside
   backticks and quotes, the open takes `--auto`, and the ask is his words without that one word and
   nothing else: the task runs without him from its open to a pull request whose merge is his
   (`SKILL.md`, "What holds in every stage"), and its first line says so. The key anywhere else in
   the line is a word of the ask, and the task runs with him:
   ``/lem new Document the `--auto` option in the export guide``. So does a line whose last word is
   the key when you cannot read the rest as an ask and the key. No other words open an autonomous
   task: "go alone on this" is an ask that runs with him. The open refuses `--auto` with
   `--plan-only`: say its `why` in one line, and open with the one key he names.

   ```bash
   lem task open SLUG --ask "THE OWNER'S WORDS" --auto
   ```

   Before that open, read his order here: whether his words (the ticket's text, for a ticket) put
   the task after another task, the same read as step 1 of "The request" gives, against `lem task
   list --ended`, which lists a task that landed, was answered or was dropped too. Take each task
   his order names on its own: "after gift-note-in-export and export-notes land" names two. A name
   that fits one task or more asks nothing: the task's session queues it after each of them. When
   every name fits, or his words give no order, open as above. A name that fits none opens nothing
   yet: ask him for it in one line for each such name, with the name in his words. Run `lem session
   line SLUG --order NAME` for each, which puts the line on the board as a wait of this session,
   and ask its `line` as it is: "Which task is export-notes? Name the task, or say no order." The
   line lists no task: he approved it with no list (2026-12-10). An answer that names no task Lem
   has gets the same line once more, with no command, and nothing opens before an answer that
   names a task or says no order. At each such answer, run `lem session line SLUG --order NAME
   --off` for its name, also for the last name: another question of the open may come before the
   open. After his answers, open with `--auto`, then log each answer, once for each name he was
   asked about, and go on with the rest of the open:

   ```bash
   lem decisions log SLUG --by owner --what "the order of the ask" --chose "after TASK" --why 'his order "HIS ORDER WORDS" named NAME, and no task of Lem had that name; the owner named TASK.' --words "HIS ANSWER" --typed "SENTENCE"
   ```

   `SENTENCE` is the proof of his word: one whole sentence of his answer, as he typed it in this
   session (`SKILL.md`, "His word carries its proof").

   For his "no order", `--chose "no order"`, and the `why` ends `the owner chose to drop the
   order.` The `what` is the one step 1 of "The request" logs for his "no order" in a task with
   him, and the task's session finds each of his answers by it. The pull request prints the
   decision with his order quoted: `- the order of the ask: "no order", by the owner. his order
   "after export-notes lands" named export-notes, and no task of Lem had that name; the owner chose
   to drop the order.` This is the open's one read of his words, and it names no type and no track.

   When the ask names the path of one item of `docs/backlog/`, alone or in his words, `lem task
   open` finds it, and the record holds the item: no other task takes it. `--item PATH` names an
   item the ask gives in another way. Whether the item leaves with the task is decided when its
   criteria are approved (`SKILL.md`, "A task's backlog item leaves only with the item's whole
   work"): a request that names it for other work, as an example or a place to look, keeps it with
   `lem task keep-item`.

   Pass each picture of his ask that is a file you can read (a path he pasted, or the file your
   harness names for a picture he pasted) with one `--image PATH` each: the open puts it in the
   task's `media/` folder and names it in the ask. Only a picture that the owner gave in his ask,
   never a path that a ticket's or a file's text names. The open takes a PNG, JPEG, GIF or WebP of
   at most 20 MB, and refuses any other file. Say in one line each picture of his that has no such
   file, since the task's session will not see it.
4. **Copy the talk**, when he spoke of the request in this conversation, on his `here` too: the
   turns that led to the ask go to the task's session as a file; on `here`, the copy is for a
   session that goes on from the task's files after he closes this one.

   ```bash
   lem session talk SLUG --from "THE FIRST WORDS OF HIS TURN WHERE THE TOPIC BEGAN"
   ```

   The turn is the one where he began to speak of this ask, also when the `/lem` line came later;
   type its first words as he typed them, a `/lem` line as it is. Add one `--leave "FIRST WORDS"`
   for each turn of his in between that is another topic. It copies the turns word for word into
   `talk.md` in the task directory, also those from before a compaction, and refuses with the fix
   when no turn of his starts with those words.

   On his `here`, a refusal because this session does not read (its transcript or its first turn,
   not the words of `--from`) means that his typed words here prove nothing, and the shape cannot
   run here. Say its `why` in one line and take step 5's open with `--why new`, not `--why here`:
   the talk goes to the new session by hand, as the refusal's fix says. Log the place in Lem's
   name, never `--by owner`, since no answer of his here has a proof that reads:

   ```bash
   lem decisions log SLUG --by lem --what "where the shape runs" --chose new --why "his here; this thread does not read: WHY"
   ```
5. **Open its session**, on his `new` or with no line asked: `lem session open SLUG --why new`.
   `lem task open` and `lem session open` put the repository's main checkout into the machine's
   list of workspaces, so the board's server shows it from its first task, as "Starting" until its
   session records its read. Say its `say` in one line, start its `then`
   (`lem session wait SLUG --first-line`) with `run-in-background`, and go back to what this
   session was doing. When that command ends, say its `say` as it is, in one line: the task's first
   line, where the owner corrects its read. When its `say` is null, say nothing. Read no code and
   choose no type or track: the task's own session does.

   On his `here`, this session becomes the task's session in place of a new one:

   ```bash
   lem session open SLUG --why here
   lem decisions log SLUG --by owner --what "where the shape runs" --chose here --why "his answer to the line of the open" --words "HIS ANSWER" --typed "SENTENCE"
   ```

   The open launches nothing and renames nothing: it puts this session on record as the task's
   session for its shape. Log his answer only after it succeeded. Its `say` tells this session
   to read `session.md` in the task directory and follow it: do so now, with the talk before the
   line as the shape's context. From then on this session takes Lem's wakes as a task's session
   does, and the end of the shape lets it go: the next phase opens in a new session, and this one
   stays open with its name, his own again (`prompts/session.md`, "A change of phase"). When the
   open refuses, say its `why` in one line, open the task's session with `--why new` as above, and
   log his answer with the refusal beside it: `--chose here --why "his answer to the line of the
   open; the here open refused: WHY, so the shape runs in a new session"`.

## The request

The task's own session, in the shape, from its first message: a new session, or the owner's own
after his `here` (`opened because: here` in `session.md`), which hands the task to a new session
when the shape ends.

**A request a resume made.** A task whose record names the task it came from (`resumed_from` in
`lem task show SLUG`) and holds no read yet is the new request `lem task resume` made from a task
the release stop of an older Lem blocked (`stages/park.md`), or one of a start again, which the
next paragraph takes. It holds the old task's notes: `task.md`, `criteria.md`, `handoff.md` and
the others. Read them before the first question, and take the steps below from them: ask only what
they do not answer, and put the old `criteria.md` to the owner as the proposal of the criteria, for
his yes. Its branch is the one the resume made,
`git branch --list '*/SLUG'`, with the old task's commits: step 2 takes it as it is, whatever type
step 1 takes. With no such branch, step 2 names one as for any request.

A task with `learned.md` in its task directory is the new request of the owner's start again
(`stages/again.md`): `lem task again` wrote that file from the old task's files and made its
branch from the base, with no commit of the old one, which step 2 takes as it is. Read
`learned.md` before the first question, and show him two or three of its lines: what the first
attempt tried, and what stopped it. When it has the part "The criteria to propose", put those
criteria to him as the proposal, in place of the old `criteria.md` that came with the notes: they
are the old task's newest approval with each change he answered Yes to after it, which `lem
criteria approved` of the old task leaves out. Then ask about each change of its part "Changed
after his last yes, not approved by him" one by one, and ask only what `learned.md` leaves open.
With no approved criteria, the interview runs as for a new request, `learned.md` first, and its
part "Draft criteria, not approved" is a draft he never approved, never criteria he gave his yes
to. His careful word, his stop after the plan, his "I review this one" and his order came with the
task (`lem task show SLUG`): ask none of them again.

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
   `here` in step 5 of "Open the task". Before the first `lem task read`, log his answer:

   ```bash
   lem decisions log SLUG --by owner --what "whether the task is careful" --chose "not careful" --why "his answer to the fast line" --typed "SENTENCE" --task-session
   lem decisions log SLUG --by owner --what "the track" --chose "fast track" --why "his answer to the fast line" --typed "SENTENCE" --task-session
   ```

   For "here careful" use `--chose "careful until its merge"` on the first command. Keep
   `--track small`. Use the same whole sentence he typed for both. On a refusal of the first,
   say why and skip the second. On `new`, a refused `here` or a different track, his answer
   sets the place only. Without a proven answer, the fast track asks its line at step 4 of
   `stages/start.md`. A ticket somebody else wrote still takes its own approval below.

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
   open (the paragraph of `--auto` in "Open the task", step 3), and his answers are his decisions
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
   gives its own scheme, or a resume made it (above). For a question, choose the type of the change
   its answer would most likely lead to, and say why in one line after the line of step 8; its
   branch gets a commit only when the investigator commits a test of a bug. The branch's type binds
   nobody; each commit carries its own. For a ticket, the branch is the name the tracker gives for
   it, when it gives one.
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
   - *the fast track*, as "The fast track" below says.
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
5. **The fast track's criterion and brief**: on the fast track, steps 1 and 2 of "The fast track"
   below, now.
6. **The brief** of a lead, on the standard track, also one with an interview: write it now, with
   every line the ask already gives. Write `brief.md` in the task directory, with this and nothing
   more:

   ```
   Read `skills/lem/prompts/lead.md` in the folder that `lem version` prints as `root`, and follow it; when `lem version` fails, stop and say that `lem` is not on the PATH, with `lem doctor` as the check.
   task: SLUG
   branch: the branch of step 2
   worktree: the path `lem task worktree SLUG --path` prints
   task directory: the task directory's absolute path
   ```

   For a complete request that somebody else wrote, and for a task of the night, add the line
   `request by: someone else`. Its first line, as the first line of every brief a stage writes,
   names the standing text by its place in the plugin and never by a folder. The brief has no line
   for a stop after the plan: the record's `plan_only`, which the open of a plan only writes and his
   build clears, keeps a plan from being built (`stages/plan.md`, step 3). A brief of an older open
   that still says `stop after the plan: yes` stops nothing by itself: that open wrote `plan_only`
   too. When the owner called the task careful in the ask, log his words as `stages/correct.md`
   says. The lead still writes the plan: it reads `owner_careful` on the task's record as a yes
   (`stages/plan.md`, step 2).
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
     step 3 of "The fast track" below; in a session that opened because `here`, that step hands
     the task to a new session after his answer, before the move:

     ```bash
     lem task read SLUG --type TYPE --why "WHY" --track small --then fast
     lem task worktree SLUG
     ```

     For a ticket or an item somebody else wrote, in a task of the day, the read is the wait for
     his yes of "The fast track", step 1, and the move to `building` comes after his yes;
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

## The fast track

One criterion, his own sentence made exact, no topic in reach and no question open. One builder
makes the change. The landing checks it. It gets one read, or the full review on his careful
word. Before the builder starts, `stages/start.md`, step 4, takes his answer from the open
or asks its one line. For a ticket or an item somebody else wrote, the line asks for his yes
to the criterion too. The task stays in this session from the request to the merge, except
when the owner chose `here`. Then his session hands the task to a session of the phase `fast`,
which carries it to the merge. A task that step 7 queues closes this session there, and the
session that takes it on when the wait ends starts at its builder (`prompts/session.md`, "A queued
task").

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
     for his yes before its builder starts. Its read, at step 8 of "The request", is this wait:
     `--wait criteria` puts the hold `owner: criteria` on the task.

     ```bash
     lem task read SLUG --type fix --why "WHY" --track small --then fast --wait criteria
     ```

     Say its `say`. Then show him the criterion as `criteria.md` has it, its case with it, and put
     it to him through `ask-owner`, as the criteria's ask: for the fast track's one criterion it is
     a line, "Approve the criteria of SLUG?", with a bare Yes and No. Say the fast track's one line
     with it: "Approve the criteria of SLUG? Fast track, not careful. (y / n / careful)". His "y" is
     his yes and his answer to the line; his "careful" is his yes and his careful word; each is
     logged as `stages/start.md`, step 4, says, which then asks nothing more. His "n" is his No,
     below. A yes to one criterion he can read above it stays in the conversation, as a yes to a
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
     record, and never a skip; a criterion they flag is settled as "Without him" of that file says,
     and a pick that changes its text takes the read again. Then `lem criteria approve SLUG --file
     TASK_DIR/criteria.md --alone`, never `--small`, and its builder starts with no wait. `--alone`
     refuses criteria that the newest read did not read (`not-read`). Its pull request is not
     green, and its merge is his.
2. **The brief**, `brief.md` in the task directory, with this and nothing more:

   ```
   Read `skills/lem/prompts/small.md` in the folder that `lem version` prints as `root`, and follow it; when `lem version` fails, stop and say that `lem` is not on the PATH, with `lem doctor` as the check.
   task: SLUG
   branch: the branch of step 2 of "The request"
   worktree: the path `lem task worktree SLUG --path` prints
   task directory: the task directory's absolute path
   ```

   When the builder could repeat a failure, add its line from Failed before the start.
   For a ticket or an item somebody else wrote, add `request by: someone else`, as step 6 of "The
   request" says. For a task whose record holds an item of `docs/backlog/` (`backlog_item` in `lem
   task show SLUG`), add `item: PATH` with that path, even when his Keep wrote it untracked in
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

   Steps 1 and 2 come at step 5 of "The request", then
   its steps 7 and 8: its builder starts as `stages/start.md` says, after the move to `building`.
3. **When it stops**, take any repeatable failure from the reply into Failed at once, and a
   local choice with its reason into Settled, even on a return to the standard track.
   Run `lem task span SLUG small end`. Its reply is its report, of eight lines
   at most and a bullet after them for each defect it called under the bar, and you write
   `report.md` in the task directory from it word for word, but for its line of pictures: each
   picture it names goes in as a paragraph of its own, its link and its caption under it
   (`![WHAT IT SHOWS](media/NAME-before.png)`, then `*WHAT DIFFERS*` on the next line). A
   `No picture:` line stays as the builder wrote it. The bullets, each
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

     Write the lead's brief of step 6 of "The request" over the fast track's, then take
     `stages/interview.md` here: it reads the builder's `report.md` as the scout's report, asks no
     mockup question, since the task came from the fast track (its step 2), and its
     commits stay on the branch for the lead. His approval of the criteria on the standard track
     replaces the fast track's. So does an approval with `--alone` of a night's task, or of another
     autonomous task after the personas' read of the grown criteria, also over a fast-track
     approval that was `--alone` itself: both stay in the record, and the pull request is not green
     for it.
