# While you are away

## Away

Type `/lem im-away`, or say "I'm away". It holds in every repository on this computer, until you
type `/lem im-back`. Lem never guesses whether you are there: only these two commands change it.

While you are away:

- an interview goes on without a wait. Lem takes its own guess for each question and writes it
  down;
- the ladder settles each criterion that a persona doubted, and Lem approves the criteria for you;
- a new request asks you nothing, and takes the safer read.

The pull request of such a task is not green. A build, a breaker and the merge agent work as when
you are there. A task of `/lem night` always runs without you, to its pull request.

## Answer from the Inbox

The [Plannotator Inbox](https://plannotator.ai/inbox/) is optional. If it runs on this computer
and has a Tailscale address, Lem sends what waits for you to it. This occurs also when you are
not away. Each task has a thread there with its name. A question there has the same answers as in
the task's session.

- Lem sends a question or a card 10 to 20 seconds after it starts to wait. An answer in the
  session before then sends nothing to your phone. A merge, and the note of a task with no
  session, can go at once.
- A card (a question page of the task) that asks one thing goes as that question, with the words
  of its page. A card after your yes to the criteria goes with the parts of its page that
  [When Lem needs you](when-lem-needs-you.md#a-question-after-your-yes) lists. The task's session reads your reply, closes the card, and acts on your pick. A card
  with more questions or with values to set goes as a note. Answer it in the task's session.
- Criteria that wait for your yes go with their text from `criteria.md` above the question, and a
  link to the task's Criteria tab. A text of more than 60 lines shows its first 60 lines, and the
  Criteria tab shows the whole text.
- A merge that waits for you goes with the first lines of the merge agent's review and the link to
  the pull request. Your answer approves the commit that the question names.
  [The merge rules](merge.md#merge-it) say when that approval can carry.
- The first answer counts: in the Inbox or in the session. Lem then closes the question in the
  other place.
- A task with no session gets a note with a link to its page on the board, and no question.
  There, **Open a session at the Mac** opens one.

On the board, the page of the task and its row in "Waits for you" link to its thread. When the
Inbox does not run, or has no Tailscale address, Lem sends nothing there. The page of the task
then says why it has no link.

Your reply in the Inbox comes into the task's session through the Plannotator plugin of Claude
Code. Install the plugin and turn the Inbox on before the task sessions start. A session that
started before then gets no reply from the Inbox: answer its questions in the session at the Mac.

See the [Plannotator Inbox reference](https://plannotator.ai/docs/reference/inbox/) for setup.

## The night and the retro

`/lem night` takes up to four items of `docs/backlog/`, or N with `/lem night N`, the smallest
first. It builds each item without you, one after another, to its pull request. Lem approves the
criteria for you, so each of these pull requests is not green. A night opens nothing while two or
more pull requests of earlier nights wait for your merge. It leaves out an item that can affect
what must never go wrong.

`/lem retro` reads the tasks since the last retro, and your corrections. It changes no file. It
writes each thing that it finds as a **proposal**: a change that it suggests, such as a lesson, a
ruling or a topic. When your `AGENTS.md` asks for it, a night also writes proposals.

After each retro, a reviewer agent reads the new proposals. It writes one item for each area of the
proposals that pass. Each refuted proposal becomes an item with `worth: no` and its reason.
These items wait in the board's [**Backlog**](board.md#the-reviewers-items). Git holds
`docs/backlog/`, and ignores `.lem/state/backlog/`, the folder of these items.

- The **Backlog** key and the totals of each folder leave out the items with `worth: no`. The
  **Decided against** chip counts them.
- While a task builds an item, the item shows the task's name, and leaves the backlog when the
  task merges. When you drop the task, the item is "undecided" again.
- To drop a reviewer's item, tell a session, or run `lem proposals drop <item>`, which the board
  shows to copy. The item goes at once, and no later reviewer passes that proposal again. While a
  task builds the item, Lem refuses the drop and names the task.

Both run when you type them. [cronn](https://cronn.umputun.dev) can also start them on a schedule:
the night at night, and the retro each morning. `/lem init` adds such a job only on your yes.
