# learn and retro

What Lem remembers of a repository is there for one thing: the next task costs the owner less
attention than the last one did, because a correction is not needed twice, a question is not
asked twice and a wrong read is not made twice. Whatever serves that is worth a line, a failure or
a thing that worked; what an agent can read off the code or the records at the moment it needs it
is not. A line is a claim that can be wrong from its first day or go stale as the code moves,
and it is read and trusted like the others all the same: so the record of what happened stays the
judge of every line ("The components of agent memory", Anthropic, 2026-11-06).

A correction holds when it changes the text an agent reads at the moment it does the step. A note
read at session start does not: one note was opened before the step it governs in 2 of 42
sessions, and the owner gave that correction again to eight sessions in two minutes (mybaze,
2026-11-12).

## learn, in the session

When the owner corrects you, disagrees with an approach, or tells you something for the second
time ("again", "I told you", "we discussed"), do this in the same reply, before going on. The
owner may correct a task's session, its lead or, in a plan talk's pair, its defender; whoever was
corrected does it:

1. **Say the lesson in one sentence** an agent could follow next time.
2. **Find the file that owns the step**, the first that fits:
   - a step of a skill (a page it builds, a message it sends, a command it runs). A skill the
     repository holds itself: that skill's file, a project file like any other. Lem, or another
     skill installed from outside the repository: one line in the project's lessons file (`lem path
     lessons`) that opens with the stage's or the skill's name (`new: ...`), which Lem reads before
     each subcommand. Never the installed skill's own file, a link to a clone or a plugin's copy:
     every repository that uses it shares it, an edit there is live in all at once with no review,
     and the plugin's next update drops it. Your report says that the line is a lesson about Lem
     itself, so the owner can bring it to whoever maintains Lem;
   - how code is written here: the rule file of `.claude/rules` whose scope covers it
     (`lem path rules`);
   - what a person of the project wants or notices: that persona's file
     (`lem path personas`);
   - what a review should catch or stop raising: the lens, the review profile or the
     rejected-findings list (`lem path review`). That folder is the review tool's own:
     Lem never moves, links or reshapes it, and a lesson still writes a line into a file there;
   - a decision about the product that outlives the task: a ruling, one bullet of the rulings
     list (`lem path rulings`), written as "A ruling" below says;
   - a command shape a pattern can match: a hook or a commit check of the repository that refuses
     it and names the replacement;
   - none of these: one line in the project's lessons file (`lem path lessons`), which the
     plan and build stages read.
3. **When the owner asked for the change, make it** and say, for each file you changed, its path,
   what changed and why, in one to three lines a file. When you found the lesson yourself, show
   the edit with the same three things and make it on the owner's "apply". No file a lesson
   changes goes unnamed, whichever folder holds it.
4. A lead commits a project file on the task's branch with the work. In a session of no task,
   the edit of a project file is a task of its own (`/lem new`), which lands through the checks
   like any change. Every file a lesson changes is
   in this repository, the review tool's folder included: never a file in the home directory,
   and no session commits in another repository: a retro once committed a stage's edit on the
   base branch of the clone the skill was linked from, unreviewed, and its next push published it
   (2026-11-17).

A lesson about one project never goes into a skill, and the lessons file never holds what a style
guide file, a persona or a lens could hold: it is the last target, and it stays short enough to be
read whole. Every session reads it before each subcommand, so each line of it is paid for at every
step and a wrong one is carried into every task: when it grows, move a line's detail down into the
file that owns its step, or into a ruling, and leave the one sentence that points there.

## A ruling

A project's rulings are one list, the file `lem path rulings` prints, and a ruling is one
bullet of it under the `##` heading of its group: the rule in one sentence in bold, then the day
the owner ruled it in parentheses. The owner approves "a refund never makes an invoice negative"
on 2026-11-22, and the list gets, under `## Invoices`:

```markdown
- **A refund never makes an invoice negative.** (2026-11-22)
```

- **Only on his approval.** A bullet is written only when the owner approved that ruling: in a
  session on his "apply" (step 3), or in a task he started from a backlog item that proposes it
  (a retro's proposal reaches him only so).
- **Its group.** Put it under a heading the list has when one fits. When none does, add the
  group's `##` heading at the list's end, the bullet under it. A list that does not
  exist yet is made with its `#` title, `# The owner's rulings`, and the group's heading.
- **One ruling in force for each question.** A ruling that replaces one of the list takes its
  bullet's place, and one that changes a part of another changes that bullet's words: the list
  never holds two rulings that disagree. A bullet leaves the list only on the owner's word.
- **Its words.** Where the sentence alone could mislead, at most three lines after it say how far
  it reaches, his words in quotes only where they are the rule or its limit. No history in a
  bullet: git keeps the old words.

## retro

`/lem retro` changes no file that git tracks, whether a scheduled job started it or he typed it.
What it finds is a proposal, a fresh reviewer reads each proposal before he does, and
what passes waits as an open finding for his Keep or Drop in the review of the repository, which
the retro sends to his Inbox. Only his Keep writes an item in `docs/backlog/`. A run that sent him
a review waits for his reply in the review's thread and acts on it (step 9); any other run ends.

1. **Since when.** `lem proposals list` gives, as `newest.retro.at`, the time of the
   newest run of the retro: this one reads what came after it, and with null (the first retro)
   all that the state folder keeps. The night's and the scan's proposals with no verdict yet
   (`undecided`, of the kind `night` or `scan`) and every one already `refuted`, `passed` or
   `dropped` are what it does not propose again: a cause the scan across repositories filed gets
   no second proposal here. A `passed` one whose `review` is `kept` and whose `there` is false is
   the exception. Propose the same change if you find it again, whether the cleanup after the
   merge of a task from it removed the item, the owner deleted it, or a branch removed it once git
   tracked it. When the read refuses, say
   its line, which names the file and the fix, and stop with no close, so that the session waits
   for the owner. The list first takes the owner's notes on the told files that the review's
   thread did not carry back from his Inbox into their items (his notes in the review's thread
   come with his answers, which step 7 reads), and a note on a refuted proposal with no item into
   `refuted-notes.json` of the state folder: each `passed` and `refuted` proposal gives his notes
   on it as `notes`, which this run reads as his word on that proposal (a note starts no task and
   drops no item), and `notes_read.problems` says what did not read, a line for the closing
   report.
2. **What it reads**, since then: each task's decisions (`lem decisions list SLUG`: who took each, a
   pick past the personas, a breaker and the owner's help on it), the "not verified" and "outside
   defects" lines of each `report.md`, and each task's record (`.lem/state/tasks/SLUG/task.json`):
   `landing.proposed` (the latest proposal's `at`, `green`, `reasons`) and, in `journal`, each
   `proposed` entry (`at`, `tip`, `green`, `reasons`), `review-round` (`review.counts`,
   `review.answered`), `not-green` (`tip`, `reasons`) and `careful-missed` (`round`, `why`), each
   dated by its `at`. Read the owner's corrections from the project's correction queue when it keeps
   one (below). Read his words from each channel, queue or not: `lem corrections said --since FROM`,
   FROM being `newest.retro.at` less one hour, with no `--since` for the first retro (the hour is a
   guess: a run's `at` is the time of its write, after this read). Each channel its `problems` names
   goes into `read` (step 4) with its problem, and, since no later retro reads that window, is a
   proposal of its own: area `retro`, move "read the owner's CHANNEL words since FROM, which the
   retro could not read", `source` the problem line, `where` the lessons file. Read this
   repository's task transcripts, the `transcript` of each line of
   `.lem/state/tasks/SLUG/sessions.jsonl`, each modified since FROM: narrow searches only, for the
   words of a correction, a step's name or a task's slug, never a whole read, and a hit counts only
   when its record's `timestamp` is since FROM. A line whose `pane`, its agterm session, is the
   `session` of an open with `why: here` in the task's `session-acts.jsonl` is the owner's own
   transcript, with his work before and after the shape: a hit there counts only within the shape,
   from that open's `at` to the close of the same session on record, or to now while there is none.
   When nothing of an ended task happened for `state.keep_days` days and no live step needs it,
   `lem prune` deletes it whole, its `sessions.jsonl` with it, and its lines in `settled.jsonl`
   and `merge-line.jsonl`: the retro finds nothing of it. Count, for each task whose
   `shape.track` is `full`, the decisions its agents took and the plan did not: the items under
   each heading of its `reports/*.md` (the builders', writer's and tester's) that names such
   decisions, a combined heading too. The count is the agents' own word, and a floor: a report
   written over lost its first items. A task whose journal an earlier release of Lem folded into
   one summary entry kept no `reports/`: it counts "reports gone"; another with no `reports/`, "no
   build".
3. **What it looks for**: what came back, and each finding is one proposal, whose `source` names
   each task and channel it came back in.
   - a correction the owner gave more than once: the record it had did not reach the step;
     propose its move with step 2 above, the file that owns the step and the change;
   - a decision the owner overturned: the rule that would have decided it right, as a ruling or a
     rule line;
   - a task the owner made careful after its lead called it plain, a `careful-missed` entry, or a
     defect a review found in a plain task. First find which it was. A topic named it, and the
     lead read the plan wrong: the lesson is about that judgment, perhaps sharper words for the
     topic. No topic named it: propose one sentence for `flow.topics`; the settings change
     only in a task the owner starts from its item;
   - a review finding that repeats across items: a rule line or a check, so the builder meets it
     before the review does;
   - a check or a step of this skill that cost time and changed nothing: propose to remove it,
     with the turns that show the cost;
   - a lesson the days no longer bear out. Read each line of the project's lessons file, and each
     lesson an earlier retro recorded (`lem corrections lessons`, with the file it went to),
     against the records since it was written: the thing it names is gone, the tasks went the
     other way and nobody objected, or the owner said the opposite later. Propose its removal or
     its new words, with the task that shows it. A lesson is never removed because it is old. A
     lesson recorded `proposed` is in no file yet, so it is never one to remove: when the owner
     gave it again, it is a lesson that came back;
   - a choice that climbed past the personas and held: the same question decided by the dialectic
     or the experts in two tasks or more, or one such pick that the owner kept when he read its
     pull request. The next task pays for that climb again unless the first level finds the
     answer, so propose it as a ruling with both tasks. A
     pick of the experts is no ruling of his until he starts the task of its item;
   - a lesson the records show once, a correction or a finding: propose it too, the file that owns
     its step and the sentence.

   Where the project has naps (`stages/nap.md`), the retro also reads their waking notes,
   `naps/*/waking.md` in the folder `lem path state` prints, of each nap whose folder's name
   starts with a time after `newest.retro.at`. A waking note is one agent's impression
   after a dream, a candidate and never a lesson: a thing a note names becomes a proposal
   only when the tasks' records above show it too, and that proposal names the note in its
   `source`, by the folder's name. The dream beside it is not read for lessons.
4. **Add the run** to the day's file, also when it proposes nothing, on stdin as a quoted heredoc:

   ```bash
   lem proposals add --kind retro --file - <<'JSON'
   {"read": "the tasks gift-note and refund-total and their transcripts since 2026-11-23T05:55:00Z, the channels typed, notes, inbox and page, 3 correction groups, the waking note of the nap 2026-11-23-1410", "proposals": [
     {"area": "lessons", "move": "A builder runs the migrations before the tests", "body": "the file, the change, and the case in the owner's words", "source": "the tasks gift-note and refund-total; the channels typed and notes; correction group 1a2b3c4d", "where": ".claude/rules/testing.md"}
   ]}
   JSON
   ```

   `read` says what this run read, also in a run of no proposal (`"proposals": []`): the tasks, the
   transcripts and the channels. It ends with step 2's count: `builder decisions the plan did not
   take: N in M tasks (SLUG N, SLUG reports gone, ...)`. Each proposal has exactly these five keys:
   `area` (lower-case words joined by hyphens), `move` in one line, `body` (the file, the change and
   the case), `source` (the records it rests on, each by its name: a task, a report, an event, a
   nap's folder, a correction group) and `where` (the file it would change, `PATH` or
   `PATH:SYMBOL`). The command writes `retros/YYYY-MM-DD.json` in the state folder, or adds after
   the runs already there, and its result's `names` gives each proposal's name (`retro of 2026-11-24
   #3`).
5. **The correction queue's records**, when the project keeps a queue: record each group as "The
   correction queue" below says, a lesson with the name of its proposal.
6. **The reviewer**, when `lem proposals list` now gives an `undecided` proposal of any
   day: `spawn-builder` with the brief

   ```
   Read `skills/lem/prompts/proposals.md` in the folder that `lem version` prints as `root`, and follow it; when `lem version` fails, stop and say that `lem` is not on the PATH, with `lem doctor` as the check.
   checkout: the main checkout's absolute path
   ```

   It judges each proposal with no verdict, the night's and a scan's too, against the bar of rule 6
   of the builder's standing rules, refutes the weak ones with their reasons, each kept with its
   proposal and given no item, and passes the rest with a harm from 1 to 5 and a line of why, as
   open findings of the review, with no item. It reads each open finding again on
   the code and closes the fixed ones, all through `lem proposals verdict`. Wait for its reply, its
   report. With no `undecided` proposal, no reviewer starts, and an open finding the code fixed
   waits for the next reviewer that starts.
7. **The owner's Inbox**, after the reviewer's reply or when no reviewer started: the review of the
   repository has one thread in his Inbox, and a run sends at most one fresh message there. Run
   `lem proposals review`. While his Inbox runs, it first reads his answers to the review's
   questions, so its choice leaves out each finding he kept or dropped: its result's `picks` give
   each Keep or Drop it saved (the `finding`, `keep` or `drop`, the `review`'s number, a Keep's
   `item_path`, his `note`), and `not_taken` each answer it saved as not taken, with `why`, his
   words in it. Its result's `due` says what the review owes his Inbox, and the run acts on it
   with one `lem proposals tell` a message:
   - `nothing`: no message goes. Run no tell.
   - `review`: the 5 most harmful open findings of the night and the retro, or fewer, are not the
     ones the review he has asks. Its `findings` give each chosen one with its name, harm, why, move, body, source and
     `where`, and `came_back`, the line that names the earlier item when a finding came back,
     else null. The page gives that line too. Make the explainer page of those findings with `load-skill` of
     plannotator-visual-explainer: one page that names each finding by its name (`retro of
     2026-12-14 #3`), and no other finding. Write it as `review/page-N.html` in the folder `lem
     path state` prints, N being the `number` of the result's `entry`, and leave it there: a
     message that goes again reads its page from that path. Then run `lem proposals tell
     --explainer PATH`. The new review replaces the old one in the thread, asks Keep or Drop on
     each chosen finding, and carries the page, the told files and the retro's count.
   - `count`: the choice is the same, and a retro run's count of builder decisions waits. Run
     `lem proposals tell` with no page: the count goes alone, with no question.
   - `withdraw`: no finding is open, and the review he has still asks. Run `lem proposals tell`
     with no page: it withdraws the review's open questions, with the count inside when one
     waits.
   - `pending`: a message of an earlier call was written and did not go. Run `lem proposals
     tell` with no page: it goes again as it is, under the same key, and its result says
     `again: true`. But when it is a review that asks a finding no longer open, and a message of
     the review went before it, the tell first reads the review thread: a message of it there
     means the Inbox took it, so the tell records it sent and sends nothing, and its result says
     `again: true`; with none, the tell sets it aside and refuses with `review-set-aside`.

   Run `lem proposals review` again only after a tell with `again: true`, or after a tell refused
   with `review-set-aside` (no chosen finding is open any more, the `pending` review asks one no
   longer open, or the findings still open are those the review he has asks, after which it
   prints `count` or `nothing`), and act on what it prints. A
   fresh review, count or withdrawal that goes ends this step. So a `pending` review of yesterday
   goes first, and today's own message goes after it in the same run; but when a fix or a pick
   closes a finding while the page is made, the finding that would take its place waits for the
   next retro.

   A tell refused with `review-left-out` names the findings no longer open: make the page again
   for the rest alone, and run the tell again. A tell refused with `review-explainer-names` names
   what the page lacks or names too much, and one refused with `review-explainer-gone` a page
   that does not read: make it again as the refusal says. A tell refused with
   `told-unsent` says that the Inbox did not take the message: it stays `pending`, and the next
   retro sends it again. Say that line in the closing report, and go on. Any other refusal names
   its fix: take it once, and when it refuses again, say its line in the closing report and go
   on.

   Each message carries the told files of the runs not told yet, each the run's record for
   agents, and links each in its text. The result's `went` gives the kind of message, `asked` the
   findings it asks, `sent` each told file with the thread's link, and `held` each record that a
   proposal with no verdict still holds back. After a message went, the tell reads his answers
   once more, which closes the review that message replaced or withdrew: its `picks` and
   `not_taken` give what that read saved, as `lem proposals review` gives them. A scan's records
   are not among them: `lem scan tell` sends them in the scan's own review, filed under Lem's
   home folder (`stages/scan.md`).
8. **The closing report**: what the run read, each proposal's name and move, from the reviewer's
   report each refuted one with its reason, each pass with its harm and why, and each finding it
   closed as fixed; each answer of his that a command of step 7 saved, by its finding, as kept
   with the item's path, dropped, or not taken with its `why`; and each message that `lem
   proposals tell` sent, with what it asked or carried (the findings by name, the count, the
   withdrawal, the told files), or why none went. When step 9 waits, its last line says that the
   session waits for his reply in the review's thread.
9. **The end**, after the reviewer's reply and step 7, by the messages of step 7's tells.
   - **A review that asks**: a tell of this run went as `review` (its `went`, also with `again:
     true`), and no later tell of the run went as `withdraw`. A `pending` review of yesterday
     that went again still asks when today's tell goes as `count` or `nothing`. Run no `lem
     session close-job`, and end the turn: his reply in the review's thread comes back to this
     session (`inbox-reply`). On 2026-12-18 a retro closed its session right after its review,
     and his answer, with "Start Lem task on one that prevented nightly release", needed a second
     session that he started. On his reply:
     1. Run `lem proposals review`. It saves his picks, and its `answers` give each saved answer
        of the review he answered, whoever saved it: the board's server may have saved them
        first, and then its `picks` are empty.
     2. Reply in the review's thread (`inbox-reply`), from `answers`: each Keep with its item's
        path, each Drop, and each answer not taken with its `why`. A refusal of the command:
        say its line there and here.
     3. Do what his other words in that reply ask. A task he asks for opens as `stages/new.md`,
        "Open the task", says for an open from a review's thread: in a new session, with no line
        of the open, and `--item` with the item's path when his words name a finding he kept.
        Then reply in the thread with the task's name, its first line, and that its shape waits
        for him in its own session.
     4. Whatever its `due` says, `review`, `count` or `withdraw` too, run no tell: the next retro
        sends what the review owes his Inbox.

     Say in one line here what his reply did. The session stays open and closes nothing itself:
     he closes it, or the job's next run does when the job's script closes the session of the run
     before. A second reply of his in the thread is taken the same way.
   - **Every other run**: `run-in-background` with `lem session close-job`. It closes the session
     once the owner is not looking at it. A refusal says that the session is the owner's (no job
     started its agent for this run) or a task's: say its line, and the session stays open. Two
     answers mean nothing to close, and the run ends: exit 0 with `"closed": false`, "the session
     ID is no longer in agterm's tree", and the refusal "no session to close", for a run with no
     agterm session (a `claude -p` from a plain shell).

## The correction queue

A corrected session does not always record it, and a correction given again is what a retro is
for. So a project may keep a queue: a small decision model judges only the words
the owner typed, never a scheduled prompt or Lem's first message, and queues those an agent should
learn from. The machine's own file turns it on, for every repository on that
machine (`collect` under `[corrections]` of `~/.config/lem/machine.toml`), and `stages/init.md`
says how the owner agrees to it. `lem settings show` says whether it is on, as
`corrections.collect`. When it is off, skip this section.

```bash
lem corrections list      # unreviewed groups, most sessions first
lem corrections show ID   # one group in full
lem corrections lessons   # what earlier retros recorded
```

1. **Failures first.** `list` gives `failures`: messages the hook could not judge (no key, a
   failed request). Say the count and the newest error.
2. **A group** is every unreviewed entry with the same words of the owner, so one sentence sent to
   eight sessions is one item with its count. The small model is a loose filter on purpose: about
   three of four of its flags were not lessons in the sample its threshold comes from
   (`addons/corrections/question.py` in Lem's source gives the numbers). You decide each group, from
   the owner's words and the agent message they answer:
   - **not a lesson**: the reply moved the work on and teaches nothing for later. Record it.
   - **a lesson, the first time**: say it in one sentence an agent could follow next time. When a
     file already says it, there is no proposal. Otherwise it is a proposal of the retro for the
     file that owns the step, as step 2 of "learn" says, with the lessons file as the last choice;
     a ruling too ("A ruling").
   - **a lesson that came back**: the same lesson in two or more sessions or on two or more days,
     in this run's groups or in `lessons`, or one that a file already held when the owner had to
     say it again. Name the record that did not hold and why it did not reach the step: never
     read, read and buried, or contradicted by the text the step itself loads. Draft the move as a
     proposal of the retro.
3. **Record every group**, after the retro added its run (step 4 of "retro"), so that each
   proposal has its name:

   ```bash
   lem corrections record ID --decision lesson --verdict proposed \
       --target PATH --lesson "the sentence (retro of 2026-11-24 #3)"
   ```

   `--verdict` is `proposed` for a lesson that went into a proposal, with `--target` the file the
   proposal would change and the proposal's name at the end of `--lesson`; `unasked` for a group
   with no proposal (not a lesson, or a lesson a file already held, with that file as `--target`);
   `missed` when the owner said that a "not a lesson" entry was one. `accepted`, `changed` and
   `rejected` are his answer to a move a session put to him, which a retro never does.
4. **End with the counts**: groups read, lessons and how many of them came back, proposals made
   and for which files, and the filter's precision in this run: lessons over flagged entries.

His notes on a document, Inbox replies and page answers never reach the queue: the retro reads
them with `lem corrections said` (step 2 of "retro").
