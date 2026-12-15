# The mockup round before the questions on the thing

Read when his answer to "A mockup first?" is a kind, "clickable" or "a quick look", at the entry
of the questions on the thing (`stages/interview.md`, step 2), while `directions.md` holds no line
`The approved mockup:`; and by a session after you that finds that answer in `lem decisions list
SLUG`. Only a task that runs with him, on the standard track with an interview, reaches it.

A version is `mockup-N.html`, a page of the outcome with made-up data, which he tries and notes.
His notes give the next version, and the round ends at his "it is right" or his "cancel the task",
with no limit on its rounds: he ends them. You make each version yourself and read no code for it:
what the product shows today comes from `scout.md`. The task stays `shaping` with the interview's
hold, and the interview's span stays open, so the round's minutes count as the interview's: write
no state, hold or span for it.

1. **Where it stands.** Read `lem ask show SLUG` and the task directory first:
   - `directions.md` holds the line `The approved mockup:`, or `lem decisions list SLUG` holds
     the decision "the mockup round" with "no mockup" (step 2): the round ended. Go on at the
     questions on the thing (`stages/interview.md`, step 2);
   - `lem ask show` lists a reply to a version's ask, or a version's ask that still waits: take
     each reply as `ask-owner` says, and act on his answer at step 4; with none, wait for his
     answer;
   - `lem ask show` lists the highest version's ask with his `answer`, and `interview-notes.md`
     holds none of its `note` (a session before you stopped after the take): act on that answer
     at step 4, its `note` his notes;
   - a version, the highest N, whose notes `interview-notes.md` holds: he answered "Change it".
     Step 2, for version N + 1;
   - a version with no notes there and no ask: it was never put. Step 3;
   - no version: step 2, for version 1.
2. **Make the version.** `load-skill` of plannotator-visual-explainer, its part "Mockups": a
   screen in HTML and CSS, never a description of one. Write it as `mockup-N.html` at the top of
   the task directory, N from 1, the next number the folder does not hold: the task's folder under
   `.lem/state/`, which git ignores, never the worktree.
   - Make it from his ask, `scout.md`, the brainstorm's pick in `directions.md` and `brainstorm.md`
     when one ran, his other directions, and for each version after the first his notes on each
     version before it in `interview-notes.md`, each taken. The first version waits for
     `scout.md`, whose nearest code gives what the product shows today: a scout took 26.7 s and
     116.5 s (2026-11-16, `stages/interview.md`, step 1).
   - Made-up data with real-looking names and values ("Order 1042", "Anna", "30 EUR"), never a
     real person's data, a key or a token.
   - The words "Mockup, not the product" on the page, where he sees them as it opens.
   - Clickable: each click of the outcome's flow changes what he sees, as the built thing would,
     and nothing past that flow works. A quick look: one static page, nothing to click.
   - One file, with its styles, scripts and pictures inside it and no file or address beside it:
     the Inbox attaches the file alone. At most 2,097,152 bytes, the size a review opens
     (Plannotator 0.29.29, 2026-12-11, `ask-owner`, "The explainer").

   When made-up data cannot show the outcome after all (the brainstorm's pick needs a real
   repository's state, or no person sees it), make none: say why in one line, "No mockup: the
   outcome needs a real repository's state", log it, `lem decisions log SLUG --by lem --what "the
   mockup round" --chose "no mockup" --why "WHY"`, and go on at the questions on the thing as
   after his "No mockup", with the sketch on the criteria page. A version is never evidence of the
   change: never in `media/`, a report, the pull request or its explainer page.
3. **Put it to him.** Write the ask as `mockup-N-ask.md` in the task directory and put it through
   `ask-owner` with the version, which gives the command, its refusals and its one place: a talk's
   page, the task's thread in his Inbox with the version attached, shown over this session and on
   his phone. The put of version N + 1 waits for his words on version N: it is refused while that
   one still waits (`mockup-waits`), and while a reply of his after its answer is unread
   (`mockup-reply-unread`). Run its fix: take the reply, write his words into `interview-notes.md`,
   make them part of version N + 1, and put again. It is one block, its options exactly these three labels, with no explainer: the
   version is its picture. Lem's guess is "It is right" when the version shows each step of his ask
   and takes each note of his; its `Why:` names them:

   ```
   # Is the mockup of refund-confirm right?

   :::question
   Is the mockup right? mockup-2.html

   Click it, and note on it; your notes with no pick are "Change it".

   1. You click "Refund 30 EUR" on order 1042.
   2. The confirm asks "Refund 30 EUR to Anna?".

   - [ ] It is right — pro: the questions start, and the criteria follow this version; cost: a later change of the look changes a criterion
   - [ ] Change it — pro: your notes make the next version; cost: one more round before the questions
   - [ ] Cancel the task — pro: nothing is built; cost: the task ends, as your drop

   Recommended: It is right

   Why: step 2 takes your note "name the customer"
   :::
   ```

   While it waits, the questions on the thing wait too.
4. **His answer**, on the page, in his Inbox or typed here, as `ask-owner` takes it: his pick,
   or your read of his words, one line with his words and the option they plainly pick. His notes
   are the `note` of his answer in `took` (`recorded`), each of his words on the version once, in
   their order: write them as below, once.
   - **"Change it"**, also his notes with no pick: write each note into `interview-notes.md` as it
     comes, in his words, one line each, with the version and the part it sits on
     (`mockup-1.html, on "Refund 30 EUR?": "name the customer"`). Then step 2, for the next
     version. Each version stays in the task's folder; at the cleanup only the approved one stays.
   - **"It is right"**: write the line ``- The approved mockup: `mockup-N.html` (his "it is
     right")`` into `directions.md`, and the line `mockup: mockup-N.html` into `brief.md`, each a
     name relative to the task's folder, so that a resume and a split carry it. His notes beside it
     go into `interview-notes.md` as above, for the criteria, and make no new version. Then the
     questions on the thing (`stages/interview.md`, step 2), which ask only what the approved
     version and his notes do not answer.
   - **"Cancel the task"**: his drop (`stages/correct.md`, "drop"), `lem task move SLUG dropped
     --line "cancel the task, his answer on mockup-N.html"`, his notes in it when he gave any.
     Nothing is built.
   - **His words after the answer**, typed here (the take says "answered before") or in a reply
     listed for that version (`took.notes`): his notes on the next version, written as for "Change
     it"; after "It is right" they are for the criteria. His plain "Cancel the task" among them is
     his drop, as above.
