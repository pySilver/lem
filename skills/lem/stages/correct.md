# `be-careful`, `standard-track`, `drop`, `i-review`, `go-alone`, `with-me`, `busy`, `back`

Read when the owner corrects a task: `/lem be-careful [task]`, `/lem standard-track [task]`,
`/lem drop [task]`, `/lem i-review [task]`, `/lem go-alone [task]`, `/lem with-me [task]`, or a
sentence that plainly says the same ("be careful with this one", "drop the footer task", "I review
this one", "let me merge this one", "go alone", "with me"); and when he says where he is, for
every task of the machine: `/lem busy`, `/lem back`, or his plain "busy" or "back". Lem's
first line for a
request ends with these words, so that his next message can correct its read. A sentence that
says who wrote the request ("I wrote that ticket") is "Who wrote it", below.

**Which task.** The one he names. With none named, in a task's session, that session's task. In
another session, the one question of `SKILL.md`, "When his words could mean two things", with the
task this conversation is about as the guess when exactly one fits: "Drop gift-note-in-export?
(y/n)". Nothing runs before his answer. When more than one could be meant, ask once in the
terminal, in one line, with the open tasks named. Never guess between two tasks.

**Where it runs.** What is a file (the brief's line, the record, a state) is written at once, in
whichever session he typed it. A step of the task's work (its landing again, its interview) runs in
the task's own session: typed elsewhere, `lem session open SLUG --why owner` opens it, or prints
the one that runs, and its session takes the step at his word.

**A task in `landing`.** Before `standard-track` does anything to it, `lem land checks SLUG
--stop`: it stops the task's checks when they run, and does nothing when they do not. A drop stops
them itself.

## be-careful

Careful at any time before the merge, whatever its lead called it. Log his words with
`lem decisions log SLUG --by owner --what "whether the task is careful" --chose
"careful until its merge" --why "HIS WORDS, AS HE TYPED THEM"`. This sets `owner_careful`
on the task's record, which the lead reads with `lem task show SLUG`. The change gets the
project's full review set, and its notes say whether it holds a migration (`stages/land.md`).
The word does not make the merge his: whoever merges in the project merges it, as any task,
except that a careful task on the fast track is not green, and so his. Tell him so in one line:
the task gets the full review, and "I review this one" makes its merge his (`i-review`, below).
What follows depends on where the task is:

- it still builds, or it is `ready`: it finishes and goes to the landing like any other; nothing
  is built again for the word;
- it is `landing`: the review of step 5 of `stages/land.md` takes the full set when it runs, and
  a review that already ran is under that floor, so `lem land read` asks for it again, unless two
  rounds ran already;
- it is `open`: `lem land start SLUG` takes it into the landing again, and steps 2 to 6 of
  `stages/land.md` run on it: the checks, the review with the full set, and `lem land propose`,
  which updates its pull request. It then says careful.

Then ask what his word was about, when it is not plain. A topic the settings already name, which
the lead read wrong, is a lesson about that judgment (`stages/learn.md`). Something no topic names
may be a rule for later tasks or a wish for this one task: only he knows, and only his yes puts a
topic into the settings.

## i-review

The owner merges this task himself, after the merge agent's read, at any time before its merge,
whatever `branch.land` says. "Careful with this one" is `be-careful`, the other mark: the full
review, not his merge. With no task
named and no task of this session, ask for its name in one line. Log his words once with `lem
decisions log SLUG --by owner --what "who merges the task" --chose "the owner" --why "HIS WORDS,
AS HE TYPED THEM"`, and only when it succeeded say its `say` line, not your own: it says that the
merge is his, or that a merge call is already on its way. When you cannot tell whether it was
written, read `lem decisions list SLUG` before you run it again: each new log of the word holds
an approval he gave since. The word sets `owner_review`, which the merge rule reads when it
decides, so the server never merges the task. Unlike `be-careful` it starts nothing: no new
landing, no other review, no careful. Nothing clears it.

## go-alone, with-me

His word on one task, at any stage of it, and on a feature each of its parts that has not landed.
He says it in one of three places, and each runs the same command:

- **Typed in the task's session**: "go alone", "go alone, plan only" or "with me", or the
  subcommand with no task named. Run the command below there.
- **In any session of the repository**: `/lem go-alone SLUG`, `/lem go-alone SLUG` with "plan
  only" in his words, or `/lem with-me SLUG`. Run the command in that session: it wakes the task's
  live session with `lem: SLUG owner`, and that session reads `lem task show SLUG` and goes on.
- **A reply in the task's thread of his Inbox** whose whole text is the word, in any case, with or
  without one full stop, also when no question of the task waits there. Lem's board server takes
  it at its next look and wakes the task's live session; a session that reads the thread first
  takes it at `lem ask show` or `lem ask took --inbox`, which list it under `words` with its
  line. Either way it ran once: run nothing for it again, and take it for no answer.

The commands, `lem task alone SLUG` ("go alone"), `lem task alone SLUG --plan-only` ("go alone,
plan only") and `lem task with-me SLUG` ("with me"), each print a `say` line: say that line, not
your own. It is one of these:

- "SLUG goes alone: Lem takes the recommended option of each question for the owner, and the
  merge is his." "go alone, plan only" on a task with no stop after its plan whose plan is
  committed, or on the fast track, which has no plan, works as "go alone", and the line adds
  that. When the word ended a stop that his "go alone, plan only" set, the line adds "Its stop
  after the plan, which go alone, plan only set, is gone: it runs to a pull request." When a stop
  stays on the task, the open's or his "go alone, plan only" said again, the line adds "It still
  stops after its plan for the owner's read: "build it" builds it."
- "SLUG asks the owner again: the options Lem took stay, and the merge stays his."
- "SLUG has a newer word of the owner's on record, and this one changes nothing."
- A refusal, before any write: the task ended (`ended`), or its merge went its way
  (`merge-on-its-way`, `merged`). Say its `why` in one line: the word changes nothing.

A later "go alone" ends the stop after the plan that his "go alone, plan only" set: the task runs
to a pull request, and a lead that waits at its committed plan builds it with no "build it"
(`stages/plan.md`, step 3). When no session carries a task that waits at its plan, the word opens
one, as his build does, and its lead builds. A "go alone" that changes nothing on record does the
same for a task that went alone and waits at its plan with no stop: its line is "SLUG has this
word of the owner's or a newer one on record, and its plan waits with no stop after it: Lem woke
its session to build it." When Lem can neither wake nor open a session of such a task, the word
still stands, and its line adds "Lem could not wake or open a session of SLUG (WHY): FIX." FIX is
the refusal's fix, or "the owner's same word again wakes or opens one" when agterm's command
fails. No duty of Lem opens that session. A stop the open set ("plan only", `/lem plan`) stays:
he did not rule on it, and only his build ends it. "go alone, plan only" said again, "with me" and
"busy" end no stop.

"go alone" first takes his answers in the task's Inbox threads, so that an answer he gave before
the word stays his. A question he answered in his own words, which Lem cannot read as an option,
stays open and takes no pick: the result's `unread` gives each with the line of `lem ask took`
that takes his words, and you run it. Then it withdraws each question of the task that waits for
him, in his Inbox with the line "No longer asked: you said go alone", ends a page of a talk that
is open over the task's session (`lem ask page` ends `stopped`), logs each one's recommended
option as a decision of Lem's,
and writes his merge mark ("who merges the task: the owner", why "go alone") when the task has
none. A question with no recommended option, one that asks for his words, is withdrawn too and
waits for your own guess: the result's `picks` give it with no `chose`, and `lem task show SLUG`
lists it under `guesses_due` by its key `ASK/N` until you log the guess, `lem decisions log SLUG
--by lem --what "THE QUESTION" --chose "YOUR GUESS" --why "the task goes alone: ask ASK, question
N"`. From then on the task goes alone (`alone` in `lem task show SLUG`): `lem ask put` sends him
nothing and takes the recommended options itself (`ask-owner`), the interview and the criteria
take "Without him" of `stages/interview.md`, and a lead that reads `plan_only` stops at its
committed plan (`stages/plan.md`, step 3). The criteria's ask, which has no recommended option,
is withdrawn with no pick: its criteria take the personas' read and `lem criteria approve --alone`,
which logs the decision of Lem's "the criteria as written, approved without the owner". A breaker
still stops the task, and a block and a plan he reads still wait for him, in his Inbox.

His note on the criteria, sent in his Inbox before the word, is, like his own words on a
question, an answer the word neither takes nor withdraws: only you can tell whether it changes a
criterion. The criteria's question stays open with it, and the result's `criteria` line names
each reply that carries it: "the owner's note on the criteria waits for the session: lem ask took
SLUG --inbox REPLY gives his words". Run each `lem ask took` it names: its `notes` hold his words, which "Without him" of
`stages/interview.md`, step 1, reads before the criteria are approved. A session that `lem: SLUG
owner` woke has no such result: it runs `lem ask show SLUG`, which lists each such reply while
the question waits, takes each the same way, and only then goes on.

"with me" ends his "go alone" on that task, also while he is busy: its next question goes to him
again, in its one place (`ask-owner`): in the session while its shape waits for him, else in his
Inbox. What Lem took before stays, and so does his merge mark and a stop after the plan that his
"go alone, plan only" set. A newer "busy" sends the task alone again.

## busy, back

His word on every task of this machine, in every repository the machine's board shows, and of
each machine joined to that board (`lem serve join`, on either side). He types `/lem busy` or `/lem
back` in any session, or replies "busy" or "back" in any task's thread of his Inbox, which Lem's
board server takes as it takes "go alone". The commands are `lem owner busy` and `lem owner back`.
Say the `say` line each prints:

- "The owner is busy since TIME: every task of this machine goes alone.", TIME in UTC as
  `2026-12-05T08:00Z`.
- "The owner is busy since TIME: every task of this machine goes alone but SLUG (WHY), ...; Lem
  tries each again when the Inbox answers.", when the sweep could not take a task's question. A
  repository that is no workspace of Lem's is named as "the repository CHECKOUT (WHY)", and with
  only such a repository named the line ends after it.
- "The owner is back: each task that went alone only because he was busy asks him again."
- "The owner's busy of TIME is older than his back of TIME, and changes nothing.", or the
  reverse.

"busy" writes his merge mark on every task that has not ended, then the word in `busy.json` of
Lem's home folder, then for each task that goes alone by it withdraws each question that waits,
in his Inbox with the line "No longer asked: you are busy", ends a page of a talk that is open
over its session, takes its recommended option, and wakes its live session with `lem: SLUG
owner`. A task opened while he is busy starts alone. A ticket or an item
somebody else wrote goes alone too, but its criteria wait for his yes (`criteria_his` in `lem
task show SLUG`) until his own "go alone" on that task: a page of them that is open stays open,
and criteria put to him while he is busy go to his Inbox. Each joined machine takes the word at the
next look between the two, and a machine that sleeps takes the newer word when it answers again.
The board says "You are busy since 08:00." on each machine that has the word, in its own local
time. A task whose question the sweep could not take (the Inbox does not run, or gives no answer
to the read of his replies) stays behind: the line names it with why, and its row stays in "Waits
for you". While he is busy, the board's server sweeps it again at each look of its Inbox poll
that finds the Inbox running, and the first sweep the Inbox answers sends it alone and takes the
row away. After "back" no sweep runs, and its question stays his.

A criteria's question that carries his note, sent before the word, stays open under "busy" as
under "go alone": each task's result in `lem owner busy` gives the same `criteria` line, and the
task's session takes his note as the part on "go alone" says, by that line in the session that
typed the word, or by `lem ask show SLUG` in one that `lem: SLUG owner` woke.

"back" ends only what "busy" did: a task that went alone only by "busy" asks him from its next
question, and a task with his own "go alone" stays alone until his "with me" on it. The options
taken while he was busy stay, and those merges stay his. It wakes no session: the next question
of each task reads the rule.

## standard-track

A task on the fast track takes the standard track with an interview, until its pull request exists:
the interview (`stages/interview.md`), the personas' read, and his approval, which replaces the
fast track's. A builder that runs then finishes, and its commits stay on the branch for the lead;
wait for its stop (its reply wakes you), since its last state would stand over yours. Then move
it back to its shape and read it again for the standard track, with the type, its reason and each
careful topic of the read before (`lem task show SLUG`); the read keeps who wrote the request:

```bash
lem task move SLUG shaping
lem task read SLUG --type TYPE --why "WHY" --track full --then interview --wait interview
```

Write the lead's brief of step 6 of "The request" (`stages/new.md`) over the fast track's, and take
`stages/interview.md` in the task's session. When its builder ran, the interview reads the
builder's `report.md` as the scout's report. A task that is `queued` stays queued, and takes no
move and no wait: the correction changes only the path its wait ends in. Read it again with
`--track full --then interview` in place of `--track small --then fast`, with the same `--after`
and `--order` as before (`lem task show SLUG`), and write the lead's brief of step 6 of "The
request" over the fast track's; the interview starts when the wait ends (`prompts/session.md`,
"What comes next"). A
move from the fast track to the standard track is his or its builder's; a change of the type is his
only. Once its pull request exists (the task is `open` or ended), say in one line that the track no
longer changes, and that a new request does it.

## Who wrote it

A read says once who wrote the request, and each read after keeps it. When he says he wrote a
request that its read gave to someone else, read it again with `--owner-wrote`; when he says
someone else wrote it, with `--someone-else`. Give the type, its reason, the track, each careful
topic and the path of the read before (`lem task show SLUG`), and the same `--after` and
`--order`. `lem task read` refuses a task past its shape: once it builds, the correction changes
no approval, and the pull request says who approved the criteria. Write the brief's `request by:`
line again to match.

## drop

A task that is not wanted, at any point before its landing, and one of his three answers to a
breaker. A task the release stop blocked (its first `lem` command printed the message that it began
two releases back) drops at any status, `open` too: the line that tells him it is dropped names its
pull request, which stays open on GitHub for him to close. Drop it with his reason in one line:

```bash
lem task move SLUG dropped --line "HIS REASON"
```

It stops the task's checks when they run, and takes the landing's step lock, so a step of the
landing that runs ends first; then it reads the record again. When GitHub merged the pull request
meanwhile, it refuses with `merged`: the task is merged, not dropped, so tell him so in one line
and take the step `lem land next SLUG` names, which lands it. For a task that came from a ticket,
the tracker says so on the ticket next (`load-skill` the skill `tracker.kind` names, its "drop"),
before anything else of the drop, so that a worktree the cleanup refuses does not stop the
comment. It comments, removes an assignee it added at the start, and changes no status.
Tell the owner which status the ticket has now (an issue stays open), since where it goes now is
his call. Close the plan talk's pair when one
is open (`open-task-session`). Remove its worktree the way the project does. A branch with commits of its own stays, because
those commits are on no other branch, and `lem land clean` names how to delete it; a branch with
none, which the base holds whole, goes (`lem land clean` does both and says which). Before the
branch can go, `lem land clean` reads each backlog item the branch adds whose text origin's base
does not hold, lists them under `unlanded` in its result and names them in its `say`, with the
ref that keeps them and how the owner keeps one; with no base to read, it names none and says
why. The line that tells him the task is dropped names each such item, so that an item the task
filed does not go with it unseen. Its task
directory stays, `handoff.md` and each breaker's document (`breaker-N.md`) with it, so that `/lem resume SLUG` opens a new task
from them and from the branch (`stages/park.md`), and for a task the release stop blocked a new
request from its notes and its branch; say so in the line that tells him it is dropped. A task queued after this one does not
start: it stays `queued` for his word (step 7 of "The request", `stages/new.md`). The same line
that tells him this one is dropped names each such task as one that waits for his word, "start
SLUG now" or `/lem drop SLUG`: in `lem waiting`, take each `after_dropped` entry whose `after`
list contains the slug of the task just dropped. Last, the task's session closes: typed there, as its
last act (`prompts/session.md`, "The end"); typed elsewhere, `lem session close SLUG --why owner`.
