# new

`/lem new <what>`, or `/lem <what>` in plain words, in any session, opens one task, whose shape runs
in the session he typed it in or in an agterm session of its own, by his answer to one line.
`<what>` is the owner's words, a ticket or a backlog item. The session he typed it in opens the task
("Open the task"), then runs its shape on his `here`, or goes on with its own work. The task's own session
reads the request and chooses its path (`stages/request.md`), and carries the fast track to its
merge (`stages/fast.md`). Each other path is a file of its own beside this one, and the step that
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
   the task after another task, the same read as step 1 of "The request" (`stages/request.md`)
   gives, against `lem task list --ended`, which lists a task that landed, was answered or was
   dropped too. Words with "after" that order no tasks are no order: "after a refund the invoice
   shows 0" is a symptom; and an ask that only names a task ("the card of gift-note-in-export cuts
   its title") is about that task, not after it. Take each task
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
   order.` The `what` is the one step 1 of "The request" (`stages/request.md`) logs for his "no
   order" in a task with him, and the task's session finds each of his answers by it. The pull
   request prints the decision with his order quoted: `- the order of the ask: "no order", by the owner. his order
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

The request is `stages/request.md`, beside this file, with its steps under the same numbers: read
it there.

## The fast track

The fast track is `stages/fast.md`, beside this file, with its steps under the same numbers: read
it there.
