# Go alone, and the count of waits

careful: yes, because the change reaches four of the owner's topics: "A decision that is the owner's is taken without him, or one taken for him is missing from the pull request he reads" (tasks 1, 2 and 3 take his open questions with their recommended options), "The landing lets through a change that should not land: one a person should merge" and "A pull request says green when it should not" (tasks 1 and 2 change who may approve the criteria and whose merge it is), and "A task's record is lost or wrong" (tasks 1 and 6 add keys to the task's record and to an ask's questions).

Step 6 of `docs/plans/2026-12-03-lem-on-plannotator.md`. The task's directions and the owner's
answers are in its interview; the criteria below are his approval 1, word for word.

## Acceptance criteria

Size: full, because it adds five words of the owner that reach every stage of a task, the merge rule, the board servers of joined machines and the weekly digest.

1. "go alone" sends one task of the owner's on without him, from the moment he says it, at any stage. He says it in the task's session, as a reply in the task's thread of his Inbox (also when no question of the task waits there), or as `/lem go-alone SLUG` in any session of the repository; said on a feature, it reaches each of its parts that has not landed. Each question of the task that waits for him then is withdrawn in his Inbox with the line "No longer asked: you said go alone", takes its recommended option, and is logged as a decision of Lem's; each later question of the task does the same and is never sent. A question with no recommended option (one that asks for his words) takes Lem's own guess, logged the same way. The messages of a breaker, a merge that calls him and a plan to read still reach him.
   1. Task export-notes-in-order waits on question 2 of its interview: "Keep an empty cell for a missing note?", recommended "Yes".
   2. The owner replies "go alone" in its thread from his phone.
   3. Question 2 leaves his Inbox, Lem logs "Keep an empty cell for a missing note?: Yes, by Lem", and the interview ends with Lem's guesses for what it had not asked.
2. A task that goes alone before his yes takes the night's path to its criteria: the personas read them, also when each criterion names only the developer, the ladder settles each criterion they flag, and Lem approves them without him. Nothing refuses this because he wrote the request himself, on the standard track or the fast track, or because he said No to the criteria or changed them before. Its pull request is not green, with the reason "approved while the task ran without the owner".
3. A task that went alone at any time is never merged by the merge agent: the merge is his, also when its pull request is green (he said "go alone" after his own yes to the criteria, or on the fast track). The merge agent writes its review and calls him, and the pull request lists, under the decisions taken without him, each option Lem took for him, also one taken after the pull request opened. Said after the merge agent's merge went to GitHub, "go alone" changes nothing, and Lem says so in one line.
   1. The owner approves the criteria of gift-note-in-export, then says "go alone" in its build.
   2. Its lead meets one question for him and takes its recommended option.
   3. The checks and the review pass, and the merge agent finds the change right.
   4. The merge agent calls him; the pull request names the one option Lem took.
4. A step that destroys something while the build runs still waits for him in a task that went alone: the circuit breaker stops the task as it does today.
5. "go alone, plan only" works as "go alone" up to the committed plan; then the lead stops, and one message reaches the task's thread in his Inbox, which waits for his "build" or "drop". The message opens with each option Lem took for him, then the criteria, the other decisions and the plan. Said after the plan was committed, or on the fast track, which has no plan, it works as "go alone", and Lem says so in one line in the task's session.
6. "with me", in the task's session, as a reply in its thread, or as `/lem with-me SLUG`, ends "go alone" for that task, also while he is busy: from then on its questions come to him again. The options Lem took before stay, the pull request lists them, and the merge stays his.
   1. The owner says "go alone" on export-notes-in-order at 08:00, and Lem takes two options for him.
   2. At 10:00 he types "with me" in its session.
   3. At 10:30 its lead has a question for him: it reaches his Inbox and waits for his answer.
   4. Its pull request lists the two options of the morning, and the merge agent calls him.
7. "busy", typed as `/lem busy` in any Lem session or replied as "busy" in any task's thread of his Inbox, makes every task on this machine go alone as criteria 1 to 5 say, in every repository of the machine's board, and a task he opens while busy starts alone. A ticket or an item somebody else wrote still waits for his yes to its criteria while he is busy, until his "go alone" on that task. The board shows "You are busy since 08:00" on each machine that has it.
8. "back", typed as `/lem back` or replied as "back" in any task's thread, ends "busy": each task that went alone only because he was busy asks him again from then on, and a task he sent alone by its own "go alone" stays alone until his "with me" on it. The options taken while he was busy stay, and those merges stay his.
   1. At 08:00 he types `/lem busy`; export-notes-in-order is in its interview, and gift-note-in-export builds.
   2. At 08:05 he says "go alone" on gift-note-in-export.
   3. At 12:00 he types `/lem back`.
   4. export-notes-in-order asks him its next question; gift-note-in-export goes on without him.
9. "busy" and "back" said on one machine reach each machine joined to its board in either direction (`lem serve join` on either side): its tasks go alone, or come back to him, as on the machine where he said it. A joined machine that does not answer at that moment takes the newest of the two words when it answers again.
   1. The MacBook and the Mac mini are joined; the mini is asleep.
   2. He types `/lem busy` on the MacBook at 08:00.
   3. The mini wakes at 09:00: from then its tasks go alone, and its board shows "You are busy since 08:00".
10. The weekly digest in his Inbox has one line on the tasks that waited on a question of his after his own yes to their criteria: how many, the length of each wait, the task with the longest, and how many waited past 30 minutes, the wait of the parked pick by time. A wait runs from the moment the question reached his Inbox to his answer as the Inbox dates it, or to its withdrawal, and counts in the week it ended; a wait still open at the digest counts in the week it ends. The criteria's own question is no such wait. A week with no such wait says "No task waited on a question of yours after your yes." A week with a wait and no merge sends the digest with that line alone.
    1. In one week three tasks wait on a question after his yes: 12 minutes, 50 minutes and 6 hours.
    2. The digest of the next Monday says: "3 tasks waited on a question of yours after your yes: 12 min, 50 min, 6 h; the longest in gift-note-in-export; 2 past 30 minutes."
11. The rulings and the docs say what the code does: the bullet "A task runs with him or alone" names "with me", "busy" and "back"; the bullet "Lem knows no machines" says that "busy" and "back" reach the joined machines; the bullet "One Lem for one repository" says that "busy" holds in every repository of the machine; the bullet on the personas' read names a task that goes alone beside the night's; the bullet "After he changes the criteria, he approves the changed criteria again" says that his "go alone" lets them go without that yes; the line of `skills/lem/SKILL.md` that lets an agent merge a task that ran without him is gone; and the docs page on when Lem needs him names the five words.

## How it works

```mermaid
stateDiagram-v2
  state "Asks the owner" as W
  state "Goes alone" as A
  state "Goes alone until the plan" as P
  [*] --> W
  W --> A: "go alone, or busy"
  W --> P: "go alone, plan only"
  P --> W: "the plan message waits for build or drop"
  A --> W: "with me, or back after busy"
  A --> [*]: "pull request, his merge"
```

Whether a task goes alone now is one rule, read from two words: the task's own word ("go
alone", "go alone, plan only" or "with me", kept in its record with its moment) and the
machine's word ("busy" or "back", kept in one file of Lem's home folder with its moment).
"busy" only adds: a task's own "go alone" or "go alone, plan only" stands, with its stop at
the plan, until his "with me" on it, busy or not; a "with me" gives way to a "busy" said after
it; with no word on the task, "busy" decides. Under "busy", a request somebody else wrote goes
alone in all but one thing: its criteria wait for his yes until his own "go alone" on that task
(criterion 7). The rule's answer has two parts, whether the task goes alone and whether its
criteria still wait for his yes, so its other questions take their picks while the criteria's
ask stays in his Inbox.

```mermaid
flowchart TD
  A["A step asks: does this task go alone now"] --> B{"A word of his on the task"}
  B -->|"none"| C{"Is he busy"}
  B -->|"go alone, or plan only"| E["It goes alone, with its own stop at the plan"]
  B -->|"with me"| D{"Is busy newer than the with me"}
  D -->|"no"| F
  D -->|"yes"| C
  C -->|"no"| F["It asks him"]
  C -->|"yes"| G{"Did somebody else write the request"}
  G -->|"no"| H["It goes alone"]
  G -->|"yes"| I["It goes alone, and its criteria wait for his yes"]
```

One run of the words, on the machine of criterion 8:

1. 08:00 `/lem busy`: the home file says busy since 08:00. Each task not ended in each
   repository of the board gets the owner's merge mark (`owner_review`), with a decision "who
   merges the task: the owner", by the owner, why "busy since 08:00".
2. 08:05 "go alone" on gift-note-in-export: its record says `mode` alone since 08:05, and it
   has the mark already.
3. 09:10 export-notes-in-order's session puts its next question: `lem ask put` finds the task
   alone (busy, no word of its own), sends nothing, logs the recommended option as a decision by
   Lem, and gives the pick back to the session.
4. 12:00 `/lem back`: the home file says back since 12:00. export-notes-in-order asks him again;
   gift-note-in-export's own word of 08:05 still stands, so it goes on alone. Both marks stay.

## Tasks

1. **The two states, their words and the owner's merge.** Criteria 1, 3, 5, 6, 7, 8 (their
   state and their commands; the Inbox and the joined machines are tasks 3 and 4).
   - The task's word: `lem task alone SLUG [--plan-only]` and `lem task with-me SLUG`. They write
     `mode` (`alone` or `with-owner`) and `mode_since` (the moment of the word) and, for
     `--plan-only`, `plan_only`, in the existing keys of `records/task.py`, so Lem 0.4.23 reads the
     record. `--plan-only` on a task with a committed plan or on the fast track works as "go
     alone" and its `say` names that. A plan is committed when `plan` is on record or when the
     task's branch holds the file at the path `lem task plan-file SLUG` gives, read through the
     git port as `stages/plan.md` step 2 reads it on a restart (the commit exists, the record
     not yet). On a feature (`part_of` names it), the word
     reaches each part that has not landed.
   - "go alone" writes the owner's merge mark through the existing decision of `/lem i-review`
     (`model/decisions/marks.py`: `--by owner --what "who merges the task" --chose "the owner"`,
     with the why "go alone"), so every reader of `owner_review` (`model/landing/merge.py`
     `authority` and `who`, the pull request's line, the Inbox's merge message) gives the merge
     to him. The word writes that decision only when `owner_review` is empty, so no word and no
     "busy" moves the moment of a mark already there (`marks.marked` writes the newest moment
     for `/lem i-review`, which a merge approval of his checks). "with me" clears no mark.
   - A merge call on record (the landing's `intent`, or `accepted` from GitHub's queue, the facts
     `marks.said` reads) refuses the whole word before any write: no `mode`, no mark, no
     withdrawal, no decision, and the refusal's `why` is the line of criterion 3, in the words of
     `ON_ITS_WAY`. The word's use case reads it under the task's record lock, in the write that
     would change the record, so the order with the merge's own write is the lock's.
   - "go alone" first takes his replies in the task's threads, as `lem ask took --inbox` does
     (`app/asks/took_inbox.py`), so an answer he sent before the word is his answer, as the rule
     of `app/asks/close.py` already asks of a session ("closes no ask before it read his
     replies"). Then, in one write of the task's record, it marks each question that still waits
     withdrawn with "No longer asked: you said go alone" and its withdrawal due (`owed.settled`,
     as `close.py` does), and logs each one's recommended option as a decision `--by lem`, whose
     `why` names the ask and the question ("the task goes alone: ask ID, question N"). A stop
     after that write loses nothing: the due withdrawal runs at the next look, and the session
     reads each pick by its ask and question in `lem decisions` and `lem ask show`. A question
     with no recommended option is withdrawn in the same write and listed in the result for the
     session's own guess; the criteria's own ask is withdrawn and logs no decision (its path is
     task 2).
   - A send in flight when the word lands: the ask is on record before its send and gets its
     receipt after it (`app/asks/send.py`), so a withdrawal written between the two has no
     message key to name (`owed.supersedes_of` gives none). The receipt's write
     (`model/asks/kept.py` `received`) of an ask with no question that waits puts the withdrawal
     due with the keys it now has, in that same write, and the next look runs it. This holds for
     every withdrawal, `lem ask close` too. It prevents a question he can answer after Lem took
     its pick; the input is a word from his phone during the second of a send by the session or
     the server's send of an ask with no receipt (`carried.py` `unsent`); rare but real with a
     server that sends for sessions that stopped; without it the message stays open in his
     Inbox for good.
   - The machine's word: `lem owner busy` and `lem owner back` (the noun `owner` comes back;
     `64da7c8be` removed its old verbs). They write a new file of Lem's home folder,
     `busy.json` (the word, its moment, the machine that heard it first), never `owner.json`,
     which Lem 0.4.7 left on some machines. `lem owner busy` writes the file first, then the
     merge mark of the bullet above on every task not ended in each repository the machine's
     board shows, with the why "busy since HH:MM". A task opened while busy goes alone by the
     rule of "How it works", and `lem task open` writes the mark into its first record when the
     file says busy. Each act that takes the task alone (task 1's withdrawal, task 2's `lem ask
     put` and `lem criteria approve --alone`) writes the mark in its own record write when it is
     not there, so a stop of `lem owner busy` between the file and the last task, or a `back`
     before any look, leaves no task that acted alone without the mark (decision 4).
   - "busy" ends the questions that wait as the task's word does: for each task that goes alone
     by it, `lem owner busy` (and a joined machine's take of the word, task 4) runs the take of
     his replies and the withdrawal with the picks of the bullets above, with "No longer asked:
     you are busy", and wakes the task's live session with `lem: SLUG owner`. The criteria's ask
     of a request somebody else wrote stays, by the second part of the rule.
   - One rule of "How it works" in `model/` (a pure function of the task, its request's writer
     and the busy word), and `lem task show` gives its answer as `alone` with its cause (`word`,
     `busy`, `night`), `plan_only`, and `criteria_his`, true while the criteria of a request
     somebody else wrote wait for his yes under "busy". The wake `lem: SLUG owner` goes to the task's live session
     after a word said outside it.
   - Files: `records/task.py` (docstring only), a new `records/busy.py` and its store, `app/tasks/`
     (the word's use case), `app/owner/` (busy), `cli/task/`, a new `cli/owner/`,
     `model/task/` or `model/owner/` (the rule), `cli` tree (`tests/.../tree.json`), tests.
2. **Lem takes the options of a task that goes alone.** Criteria 1, 2, 3, 4, 7.
   - `lem ask put` in a task that goes alone sends nothing and records no ask: it logs each
     question's recommended option as a decision `--by lem` (what: the question's prompt; chose:
     the option; why: "the task goes alone"), and its result gives the picks to the session. A
     question with no recommended option is refused with the fix "log your own guess with `lem
     decisions log SLUG --by lem`". An ask of the criteria is no such question (task 1's last
     bullet). The server's own messages (a breaker, a merge, a plan to read, a block) do not go
     through `lem ask put`, and stay as they are.
   - `lem criteria approve --alone` (`model/criteria/approvers.py`, `approve.py`): in a task that
     goes alone, no refusal for his own request (`with-owner`, `his-request`), on either track,
     and none for his No on record (`no_on_record`) or a change before. A request somebody else
     wrote is approved alone only by the task's own word (criterion 7). An approval of his or of
     a read on record still refuses: nothing waits then.
   - His answer stays as he gave it: `approve.approved` writes the wait's Yes
     (`yes.answered_yes`) for his own approval only, never for `alone`. An approval `alone` ends
     the wait by its number (`recorded`, `ended_by`), and his No stays on the wait's question as
     he gave it. A night's task holds no wait of his (`answered_yes` returns it as it is), so
     this changes nothing for it.
   - In a task that goes alone by his word or by busy, `--alone` refuses when no read of the
     personas ended after the newest change of the criteria (`PersonaRead.changes` against
     `Criteria.changed`, the order `propose_criteria.py` reads), on either track. It prevents
     criteria approved for him that no persona read (criterion 2); the input is a session that
     calls `--alone` before the read, as the fast track's route does today; realistic, since that
     route has no read (question 6); without it nothing catches it, as the landing's `unread`
     rule passes the fast track. A night's task keeps its own path.
   - The fast track: before its approval, `--small` (`approvers.by_lem`) refuses in a task that
     goes alone, with the fix of the read and `--alone`, so the word reaches the one route that
     approves in his name. Said after `--small`, the word finds an approval on record and only
     the merge mark follows: that is criterion 3's green fast track. A clean read of a complete
     request (`--read`, `stages/plan.md` step 1) stays: the criteria wait for no yes of his
     there, alone or not, and the read ran.
   - The personas' read is never skipped in a task that goes alone (`model/criteria/skip.py`
     `refused`, beside the night's refusal); a skip on record before the word is taken back by
     the word, so the read runs.
   - The waits of the shape go on without him in a task that goes alone
     (`model/owner/turns.py` `goes_on`), so the board and the Inbox do not show them as his.
   - The pull request: the not green reason of `model/landing/green_owner.py` says "approved
     while the task ran without the owner" for a task that went alone; the fast track's line
     (`app/landing/pr_fast.py` `approved_by`) stops saying that someone else wrote a request he
     wrote, and stops saying the personas did not read it when a read is on record. A decision by
     Lem written while a pull request is on record is a line the text wants
     (`app/landing/merge_notes.py` `wanted` and `body_of`), and the command that wrote it (the
     word, `lem ask put`, `lem decisions log --by lem`) runs the edit of `merge_text.py` right
     after its write, not at the next edit of the landing: the text waits on record
     (`text_waits`) before the forge's call, and a failed edit stays due as that module says. So
     the pick is on GitHub within the command that took it, before a merge he makes there.
   - The breaker stays as it is (criterion 4): its test proves that a task that goes alone and
     trips it holds `held` and its Inbox message goes out.
3. **His words from the Inbox.** Criteria 1, 5, 6, 7, 8.
   - A task's threads are found by the task's name, not only by its asks' receipts: every
     message of Lem's to a task goes to the thread named by its slug (`model/asks/made.py`,
     `thread=slug`; `addons/inbox/payload.py`, `thread=wait.task`), and the Inbox's list of the
     project's threads gives each one's `thread_name`, `last_person_message_id` and `unread`
     (`plannotator inbox --help`, read_thread with no id). One function joins the threads of
     that list whose name is the slug with those of the receipts, and both the server's look
     and the session's take (`app/asks/inbox_thread.py` `threads_of`) use it, so a reply under a
     plan message the server forgot is still found. The server's look makes that one list call
     at each look also when its Inbox is idle (`workspace.py` `looked` returns before it today),
     and reads a thread only when its `last_person_message_id` is one it has not taken.
   - The board server's look at the Inbox reads the owner's messages in each task's thread of
     each repository it shows, also with no question waiting, and takes a message whose whole
     text is one of the five words (any case, no full stop): "go alone", "go alone, plan only",
     "with me", "busy", "back". It runs task 1's use case for each message, and wakes the task's
     live session with `lem: SLUG owner`.
   - A word's moment is when he said it: for a reply, the Inbox's `created_at` of his message
     (`ThreadMessage` gains it from read_thread's `format: "full"`, which gives it, `plannotator
     inbox --help`); for a typed word, Lem's clock. So a phone word read late keeps its place
     before a later typed one. A word whose moment is not newer than the task's `mode_since` (or
     the busy file's moment) changes nothing, and the merge mark is written only when the task
     has none (task 1). So a second run of the same reply, by the server and the session at once
     or after a stop before its id was kept, writes nothing, and never moves `owner_review` under
     a merge approval of his (`merge_approval_keys.heard`). The id the look keeps only saves the
     read.
   - `lem ask show` and `lem ask took` read such a reply as his word and not as an answer to a
     question: `took` runs nothing twice when the server took it first, and the reverse.
   - Files: `addons/inbox/` (the look and its store), `app/asks/replies.py`, `took_inbox.py`,
     `ports/plannotator_threads.py` and its adapter, tests.
4. **"busy" on the joined machines and on the board.** Criteria 7, 8, 9.
   - The joined machines: each look of a joined machine (`addons/peers/watch.py`,
     `registry.py`) reads that machine's busy word and sends its own, through a new route of
     the server (`addons/peers/routes.py`), and each side keeps the newer of the two. The look
     runs from the machine that joined the other, so a word said on either side reaches the
     other at the next look, and a machine that slept takes the newer word when it answers.
   - The board: one line "You are busy since 08:00" on each machine whose file says busy, in the
     board's head, the same place the removed line "You are away since ..." of `64da7c8be` held.
     A browser case of the board shows it.
5. **The stop after the plan.** Criterion 5.
   - The lead reads `plan_only` and `alone` from `lem task show SLUG` beside the brief's `stop
     after the plan` (step 3 of `skills/lem/stages/plan.md`), so a word said after the brief was
     written stops the lead at the committed plan.
   - The server's plan message (`addons/inbox/body.py`, kind `plan`) in a task that went alone
     opens with each decision by Lem, then the approved criteria, then the other decisions, with
     the plan attached, and keeps its choices "Build" and "Drop".
6. **The count of the waits past his yes.** Criterion 10.
   - A question of an ask keeps the moment it was withdrawn (a new key `withdrawn` beside `state`
     in `records/asks.py`, read as absent from a record of Lem 0.4.23), and his answer from the
     Inbox keeps the Inbox's own `created_at` of his message in a new key `sent_at` beside `at`,
     which stays the moment Lem wrote the answer.
   - The Inbox's times, each from its own message: the start is `Receipt.at`, and a receipt of
     a send the Inbox returned from before (`replayed`, `app/asks/send.py` `receipt_of`) takes
     the `created_at` of that message from its thread, one read on that path only, never Lem's
     clock of the retry. The end of an answer is the `created_at` of the reply its question
     names (`ThreadQuestion.sent_reply_id`), so two answers read by one take each keep their
     own reply's time; a typed take with `--reply ID` (`took_typed.py`) takes that reply's
     `created_at`; an answer typed in the session has no Inbox time and keeps Lem's.
   - The waits it counts are the questions of a task's asks (`Task.asks`), the cards whose
     recommended option the parked pick by time took (`records/decisions.py` `Taken`: "the
     recommended option of a card"), since the count says when that pick is worth its return. A
     breaker, a plan to read and a merge call are messages of the server with no option to take
     (criterion 4 keeps the breaker his), so they are no such wait.
   - A wait counts when the ask was written after an approval of the owner's own (`by ==
     "owner"`) and is no criteria ask. That fact is taken when it is true: `lem ask put` writes
     it on the ask (a new key `after_yes`, read as false from a record of Lem 0.4.23), so the
     retention that clears an old task's criteria (`store/retention/rules.py` `cleared`, which
     keeps its asks) takes nothing from the count. It runs from the receipt (`Receipt.at`) to
     his answer or the withdrawal. It counts in the digest whose window (`addons/inbox/week.py`) holds the moment
     Lem learned its end (`Answer.at`, or `withdrawn`), so a reply he sent before the Monday
     cutoff and Lem took after that digest counts in the next one, with its length from the
     Inbox's times. No wait is counted twice, and none is lost between two windows.
   - The digest (`addons/inbox/digest.py`, `digest_message.py`) carries the line in the form of
     the criterion's case, or "No task waited on a question of yours after your yes.", and sends
     a week with a wait and no merge with that line alone.
7. **The skill's texts, the rulings and the docs.** Criteria 1, 2, 5, 6, 7, 8, 11.
   - `skills/lem/SKILL.md`: the rows `go-alone`, `with-me`, `busy`, `back` of the table, and the
     merge line of "What holds in every stage" (a task that ran without him is his to merge).
   - `skills/lem/stages/correct.md`: the four words, where each runs and what its `say` is.
   - `skills/lem/stages/interview.md` ("Without him"), `plan.md` (steps 1 and 3), `build.md` and
     `skills/lem/prompts/session.md`: "go alone" in the middle of a talk (the open questions take
     their recommended options, the interview ends with Lem's guesses), the night's path for a
     task that goes alone, the stop after the plan, and "with me".
   - `skills/lem/stages/new.md`, "The fast track", step 1: a task that goes alone (`alone` in
     `lem task show SLUG`) takes the personas' read of its one criterion, as
     `stages/interview.md` step 5 runs it, and `lem criteria approve SLUG --file FILE --alone`,
     never `--small`.
   - `docs/rulings/rulings.md`: the five bullets criterion 11 names.
   - `docs/when-lem-needs-you.md` (it says Lem never takes an option for him), `docs/pull-request.md`
     (the line on criteria approved without him) and `docs/night.md` where it says only a night
     goes alone.

## Decisions of the plan

1. **The merge is his by the existing mark, not by a new rule.** "go alone" and "busy" write the
   `owner_review` mark through `/lem i-review`'s decision. It rests on `model/decisions/marks.py`
   (nothing clears a mark, which is criteria 6 and 8: "the merge stays his") and on every merge
   reader already asking for it; `marks.said` already has criterion 3's line.
2. **"busy" only adds to a task's word.** A task's "go alone" (or "plan only") stands under any
   "busy" until his "with me" on it (criterion 8: it "stays alone until his "with me""), so a
   later "busy" never takes back a ticket's own permission or its stop at the plan. Between a
   "with me" and "busy" the newer wins: criterion 6 says "with me" wins while he is busy, and a
   "with me" of yesterday must not keep a task out of a later "busy", which criterion 7 sends
   every task into. The moments are on record (`mode_since`, the file's moment).
3. **"busy" lives in a new file of Lem's home folder.** Criterion 7 makes it hold in every
   repository of the machine. `owner.json` is not reused: Lem 0.4.7 left it on machines, and
   its old form would read as a word.
4. **The mark is written where the task goes alone, in the same record write**: by the task's
   word, by `lem owner busy` on every task not ended (and by a joined machine's take of "busy",
   task 4), by `lem task open` while busy, and by each act that takes an option for him when the
   mark is not there yet. No look of the server writes it, so the order of `back`, an act and a
   look cannot leave a task that went alone with a merge the agent may take (criterion 3).
5. **In a task that goes alone, `lem ask put` records no ask.** A question never sent has no
   wait, so the count of task 6 does not see it; its pick is a decision on record, which the pull
   request lists.
6. **The plan's message is the server's plan message**, which goes out for every plan he reads,
   not a second message of the lead's.
7. **The joined machines meet in the look that already runs** from the machine that joined, so
   no new link and no side that must know the other.

## What it will not verify

- A real reply of the owner's from his phone, and a real joined Mac mini: the cases use the
  Inbox's and the peer's stand-ins (`tests/fakes/`), as the tests of the Inbox and the peers do.
- A real week of waits: the digest's cases set the clock.
