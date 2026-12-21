# `drop`, `hold-merge`, and his words that correct a task

Read when the owner corrects a task: `/lem drop [task]`, `/lem hold-merge [task]`, or a sentence
that plainly says the same or makes the task careful or takes the standard track ("make it
careful", "be careful with this one", "take the standard track", "drop the footer task", "I review
this one", "let me merge this one"); and when his words would send a task on without him, or bring
it back ("A word to go alone"). Lem's first line for a request ends with "Wrong read? Say so here.",
so that his next message, in his own words, can correct its read. Each correction is said back to
him in one line. A sentence that says who wrote the request ("I wrote that ticket") is "Who wrote
it", below.

**Which task.** The one he names. With none named, in a task's session, that session's task. In
another session, the one question of `commands.md`, "When his words could mean two things", with the
task this conversation is about as the guess when exactly one fits: "Drop gift-note-in-export?
(y/n)". Nothing runs before his answer. When more than one could be meant, ask once in the
terminal, in one line, with the open tasks named. Never guess between two tasks.

**Where it runs.** What is a file (the brief's line, the record, a state) is written at once, in
whichever session he typed it. A step of the task's work (its landing again, its interview) runs in
the task's own session: typed elsewhere, `lem session open SLUG --why owner` opens it, or prints
the one that runs, and its session takes the step at his word.

**A task in `landing`.** Before his word for the standard track does anything to it, `lem land checks SLUG
--stop`: it stops the task's checks when they run, and does nothing when they do not. A drop stops
them itself.

## His careful word

Careful at any time before the merge, whatever its lead called it: his "make it careful", his
"careful" to the fast track's one line (`stages/start.md`, step 4), or his answer to the
interview's careful question (`stages/interview.md`, step 2). Log his words with
`lem decisions log SLUG --by owner --what "whether the task is careful" --chose
"careful until its merge" --why "HIS WORDS, AS HE TYPED THEM" --typed "SENTENCE"`, `SENTENCE` one
whole sentence of his words, as he typed them in this session: the proof of his word (`SKILL.md`,
"His word carries its proof"). This sets `owner_careful`
on the task's record, which the lead reads with `lem task show SLUG`. The change gets the
project's full review set, and its notes say whether it holds a migration (`stages/land.md`).
The word does not make the merge his: whoever merges in the project merges it, as any task,
except that a careful task on the fast track is not green, and so his. Tell him so in one line,
`SLUG: careful until its merge, by your word. It gets the full review; /lem hold-merge makes its
merge yours.` (`hold-merge`, below); the pull request says that he made it careful.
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

His "not careful" sets no mark, and nothing clears one he set before. In the shape it takes the
read's careful topics off (`stages/interview.md`, step 2); after it, the plan's call and the
review's call stand as they are.

## hold-merge

The owner merges this task himself, after the merge agent's read, at any time before its merge,
whatever `branch.land` says: `/lem hold-merge`, or his "I review this one". `/lem i-review`, its
old name, still works in this release, the same way: take it as `hold-merge`, and say in the same
line that its name is `/lem hold-merge` now. "Careful with this one" is his careful word, the
other mark: the full review, not his merge. With no task
named and no task of this session, ask for its name in one line. Log his words once with `lem
decisions log SLUG --by owner --what "who merges the task" --chose "the owner" --why "HIS WORDS,
AS HE TYPED THEM" --typed "SENTENCE"`, the sentence of his word as above, and only when it succeeded say its `say` line, not your own: it says that the
merge is his, or that a merge call is already on its way. When you cannot tell whether it was
written, read `lem decisions list SLUG` before you run it again: each new log of the word holds
an approval he gave since. The word sets `owner_review`, which the merge rule reads when it
decides, so the server never merges the task. Unlike his careful word it starts nothing: no new
landing, no other review, no careful. Nothing clears it.

## A word to go alone

A task runs with him or autonomously, and only its open decides it (`SKILL.md`, "What holds in
every stage"). His "go alone", "with me", "busy" or "back" on a task that runs, typed in any
session or replied in its thread of his Inbox, runs no command and moves no task. Typed in the
session of a task that runs with him, it is no answer to a question that waits there: say in one
line "SLUG runs with you: a task is autonomous only from its open, with /lem new WORDS --auto.",
and the task and its question stay as they are, the question still waiting in its one place.
Typed in an autonomous task's session, say "SLUG runs without you to its pull request, whose
merge is yours: /lem drop SLUG and a new /lem new WORDS run it with you." Replied in its thread of
his Inbox, it is a reply like any other (`ask-owner`).

## His word for the standard track

His "take the standard track", his "standard", or his "n" to the fast track's one line
(`stages/start.md`, step 4): a task on the fast track takes the standard track with an interview,
until its pull request exists. Say so back in one line, "SLUG takes the standard track: an
interview here first.", and log it, `lem decisions log SLUG --by owner --what "the track" --chose
"standard track" --why "HIS WORDS, AS HE TYPED THEM" --typed "SENTENCE"`, the sentence of his word
as above. It is:
the interview (`stages/interview.md`), the personas' read, and his approval, which replaces the
fast track's. A builder that runs then finishes, and its commits stay on the branch for the lead;
wait for its stop (its reply wakes you), since its last state would stand over yours. Then move
it back to its shape and read it again for the standard track, with the type, its reason and each
careful topic of the read before (`lem task show SLUG`); the read keeps who wrote the request:

```bash
lem task move SLUG shaping
lem task read SLUG --type TYPE --why "WHY" --track full --then interview --wait interview
```

Write the lead's brief (`stages/lead-brief.md`) over the fast track's, and take
`stages/interview.md` in the task's session. When its builder ran, the interview reads the
builder's `report.md` as the scout's report. It asks no mockup question, since the task came from
the fast track (`stages/interview.md`, step 2). A task that is `queued` stays queued, and takes no
move and no wait: the correction changes only the path its wait ends in. Read it again with
`--track full --then interview` in place of `--track small --then fast`, with the same `--after`
and `--order` as before (`lem task show SLUG`), and write the lead's brief
(`stages/lead-brief.md`) over the fast track's; the interview starts when the wait ends
(`prompts/session.md`, "What comes next"). A
move from the fast track to the standard track is his or its builder's; a change of the type is his
only. Once its pull request exists (the task is `open` or ended), say in one line that the track no
longer changes, and that a new request does it.

## Who wrote it

A read says once who wrote the request, and each read after keeps it. When he says he wrote a
request that its read gave to someone else, read it again with `--owner-wrote`; when he says
someone else wrote it, with `--someone-else`. Give the type, its reason, the track, each careful
topic and the path of the read before (`lem task show SLUG`), and the same `--after` and
`--order`. `lem task read` refuses a task past its shape: once it builds, the correction changes
no approval, and the pull request's details say who approved the criteria. Write the brief's `request by:`
line again to match.

## drop

A task that is not wanted, at any point before its landing, and one of his three answers to a
breaker, beside his help and his start again (`stages/again.md`). An `open` task drops too: the line that tells him it is dropped names its pull request,
which stays open on GitHub for him to close. Drop it with his reason in one line:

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
his call. Close the plan talk's pair and the brainstorm's companion (`SLUG · brainstorm`), each
when one is open (`open-task-session`). Remove its worktree the way the project does. A branch with commits of its own stays, because
those commits are on no other branch, and `lem land clean` names how to delete it; a branch with
none, which the base holds whole, goes (`lem land clean` does both and says which). Before the
branch can go, `lem land clean` reads each backlog item the branch adds whose text origin's base
does not hold, lists them under `unlanded` in its result and names them in its `say`, with the
ref that keeps them and how the owner keeps one; with no base to read, it names none and says
why. The line that tells him the task is dropped names each such item, so that an item the task
filed does not go with it unseen. Its task
directory stays, `handoff.md` and each breaker's document (`breaker-N.md`) with it, so that `/lem resume SLUG` opens a new task
from them and from the branch (`stages/park.md`); say so in the line that tells him it is dropped. A task queued after this one does not
start: it stays `queued` for his word (step 7 of "The request", `stages/request.md`), but an
autonomous one, whose session decides with no word of his, as that step says. The same line
that tells him this one is dropped names each such task as one that waits for his word, "start
SLUG now" or `/lem drop SLUG`: in `lem waiting`, take each `after_dropped` entry whose `after`
list contains the slug of the task just dropped. Last, the task's session closes: typed there, as its
last act (`prompts/session.md`, "The end"); typed elsewhere, `lem session close SLUG --why owner`.
That close reaches only a session in the window where it runs: a session in another window of
this Mac stays open, with `kept` and no close on record, so the line that tells him the task is
dropped names that session, for him to close there. A session where the shape ran on his `here` stays open: its close lets the task go.
