# `again`

Read when the owner starts a task over: his "start it again", "start again", "start over" or
"start it over" about a task, `/lem again [task]`, or his pick of Start again on a breaker's
question in his Inbox. Which task: as `stages/correct.md` says under "Which task". A start again
ends the task as a drop does and opens a new one, `SLUG-2`, with the same ask, from the base, with
`learned.md`, a short file of what the first attempt tried, what stopped it and what still holds.
The old branch's tip stays under the tag `lem/again/SLUG` on this Mac, and Lem pushes nothing for
it; the old worktree and branch go, and an open pull request closes with a line that names the new
task. Until its pull request is merged he may start a task again in any status.

## His word

`lem task again SLUG` is a command in the owner's name: a session runs it, never an agent it
starts, and with his proof only the task's session, since it takes the proof of his word
(`SKILL.md`, "His word carries its proof").
His word counts only after Lem put the start again to him:

- **A breaker waits** (`breaker N waits for the owner`): the breaker put it to him. His sentence
  typed here after the stop is the proof, `lem task again SLUG --typed "SENTENCE"`. His pick of
  Start again on the breaker's question in his Inbox is `lem task again SLUG --reply ID`, and no
  `lem decisions log`, which refuses that pick as it refuses Help. Only the option he picked
  counts: his own words beside the options pick nothing.
- **No breaker waits**: put it to him first, `lem task again SLUG --ask`. It says what the start
  again does to this task (its branch under the tag, its worktree gone, its pull request closed),
  and it puts the question in its one place: a line here while the task is in a talk he is in,
  else a question in the task's thread of his Inbox with the one choice Start again, where his
  words typed here answer too. Say its `say`, and wait. His answer after it is the proof: `--typed`
  with the sentence he typed here, or `--reply` with the id of his pick in the Inbox, which `lem ask
  show SLUG` lists under `again`. His "start it again" before the ask proves nothing, so the ask
  costs him one answer, and that answer proves it.

A typed proof is one of the start again's own sentences, one whole sentence as he typed it: "start
again", "start it again", "start over" or "start it over", or "yes" after the start again's own
ask, in any case. A sentence with a `?` among the marks at its end, a "no", and a longer sentence
("Yes, start it again from main.") are refused, and nothing changes: ask him in one line for the short sentence.

Typed in another session, with the task named, that session runs only the ask. With a breaker that
waits, say in one line that he answers Start again on the breaker's question, in his Inbox or
typed in the task's session; with none, run `lem task again SLUG --ask` there and say its `say`.
Outside a talk he is in, its question goes as the task's own session while an agent runs in it,
else as no session, never as the session that asks. The task's session takes his answer, and the
session that asked takes no step on it. In a talk, the question is a line here.

Before the run with his proof, no agent of this session works in the task's worktree: wait for
each builder, tester or writer that runs to stop (its reply wakes you). The command stops the
task's checks itself.

## Its refusals

A refusal changes nothing: the task, its record, its branch and its worktree stay as they were.
Say its `why` in one line, with its `fix`.

- **The task ended** (merged, answered or dropped): its line names `/lem new`. Say it as it is: a
  new request starts the work again.
- **Changes in the worktree**: the refusal lists each file with a change that no commit holds, and
  each file git does not track (`notes.txt`). He commits or removes them, and then says it again.
  The refusal spent his word: it wrote a new ask of the start again (`again.json` in the task
  directory), so his word before it proves nothing. Put it to him once more where his word came
  from: typed here, the refusal's line is the question, and he answers here; from his Inbox, say
  the line in one line here and in the thread, and run `lem task again SLUG --ask` for his next
  pick there.
- **Merged meanwhile** (`merged`): the task is merged, not started again. Say so in one line and
  run its `fix`, `lem land merged SLUG`, which lands it.
- **Under way** (`again-under-way`, from `--ask`): his word is in `again.json` already. Run its
  `fix`, `lem task again SLUG`, which finishes the start again.
- **A newer ask replaced it** (`again-older-ask`, from `--reply`): his pick answers an older
  question of the start again. Say its line here and in the task's thread, as its `fix` says.
  When its line names a newer question in his Inbox, wait for his answer to that one. When it
  names a later ask in this session (a talk's line, or a refusal that spent his word), he
  answers that ask here, or says the start again here once more.
- **The rest** (a feature whose parts have not ended, named one by one; a branch that is the base
  or protected; a worktree in use; a probe of the task that stands; a tag of that name at another
  commit; a branch of the new task's name, here or on origin, that is not Lem's): say its line and
  its `fix`. When the fix is yours, take it and put the start again to
  him once more as above.

A run cut off before its end (a fault, a closed session) keeps his word in its own record of the
start again: run the same command again. It takes his word from there, does only what is not
done, and asks him nothing.

## After it

It prints the new slug, the tag, the pull request it closed, and its `next`, `lem session open NEW
--why owner`. Say its `say` in one line: where the work goes on, the tag that keeps the old
commits, and the pull request it closed or left open, as in "gift-note-export goes on as
gift-note-export-2, from main with what it learned; its 6 commits stay under the tag
lem/again/gift-note-export, and pull request 412 is closed." A task with no branch yet gets no
tag, and the line says so. Close the plan talk's pair and the brainstorm's companion
(`SLUG · brainstorm`), each when one is open (`open-task-session`), as the drop does. Then run its
`next`, which opens the new task's session: its interview reads `learned.md` first
(`stages/resumed-request.md`, "A request a resume made"). Last, this session closes itself, `lem
session close SLUG --why owner --when-unselected` with `run-in-background`; a session that opened
because `here` stays open, as the owner's own.
