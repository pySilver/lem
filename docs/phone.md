# The board on your phone

Your phone opens [the board](board.md) through [Tailscale](https://tailscale.com), a private
network of your devices. Only your Tailscale login gets access. Lem needs Tailscale only for
another device.

## Set it up one time

1. Install Tailscale on the computer and on the phone.
2. Sign in to both with the same account.
3. In the Tailscale admin console, turn on MagicDNS and HTTPS.
4. Type `/lem serve tailscale` in Claude Code. This opens the door: a second port of the board
   server, 4537 by default, that only your Tailscale login reaches.
5. On the phone, open the `tailscale` address that Lem gives.
6. In the browser's share menu, select "Add to Home Screen".
7. Open Lem from the Home Screen, and open "Waits for you".

The board sends no notifications. The [Plannotator Inbox](#answer-from-the-inbox) sends them to
your phone.
When the computer sleeps, the phone cannot open the board.

The board on the phone only shows. A row that waits links to the task's thread in
[your Inbox](#answer-from-the-inbox) when the board server sent the question of the row there.
Answer each question of the Inbox in the Inbox. The row of the interview or of the criteria has
no link, and a row of a talk has no link. A question of a talk waits only in the session at the
Mac ([How a task asks you](when-lem-needs-you.md#how-a-task-asks-you)). A task with no session
has **Open a session at the Mac**.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/screens/phone-dark.png">
  <img src="assets/screens/phone-light.png" alt="The board on a phone: the column Waits for you, with three tasks" width="390" height="844">
</picture>

*The board on a phone. The picture shows demo data.*

## Answer from the Inbox

The [Plannotator Inbox](https://plannotator.ai/inbox/) is [required](install.md#required). Each
task has a thread there with its name. Lem sends to the Inbox while it runs on this computer.
Your phone opens it through its Tailscale address. With no such address, Lem still sends, and
`lem doctor` warns that the phone cannot open the Inbox.

- The session of a task sends there each question that is not of a talk, as
  [When Lem needs you](when-lem-needs-you.md#how-a-task-asks-you) tells. Each question has its
  words and its options, and the guess of the task first. A question that is more than a line
  opens with the line of its [explainer page](when-lem-needs-you.md#the-explainer-page), and the
  message attaches the page. More questions of one moment are one message. When no session runs the task, the board server sends the question. A question of a
  talk never goes to the Inbox.
- Criteria that wait for your yes go to the Inbox only when you said
  ["busy"](when-lem-needs-you.md#when-you-go-away) and another person wrote the request. They go as one question with Yes and No, over the full text of
  `criteria.md`. The Inbox shows the text as Markdown, with its headings, lists and charts.
  The first line inside the question tells why the request is not yours, on the standard
  track and on the fast track. Another person wrote it, or the night started the task. That line also
  names the source of the request, the backlog item or the ticket, when the task has one.
  Under the question are the result of the personas' read, the criteria and one card for each
  flag. After a change, the question also shows your note, and each changed criterion shows its
  text before. The result of the [check against the code](flow.md#the-standard-track) is in a
  closed fold at the end. It has one line for each agent, then the agents' own words. The message attaches
  the explainer page and `criteria.md`. Put a note on a line of this file to change a criterion or to ask about it.
  [One rule](when-lem-needs-you.md#your-yes-to-the-criteria) reads your answer.
- The board server sends the other things that wait for you. These are a breaker, the review's
  stop, a plan to read, a block, a fact for an investigation and a step of yours. It also sends your order when the task did not
  run with you. The message of a breaker or a plan to read opens with the line of its explainer
  page, and attaches the page. The server sends each 10 to 20 seconds after it starts to wait. An answer
  in the session before then sends nothing to your phone. The note of a task with no session can
  go at once. A merge goes at once, with the explainer page of its pull request.
- A merge that waits for you is one question with the link to the pull request and why the merge
  is yours. When the pull request is not green, the question lists each reason. When the base
  moved after the checks, the last line of the question tells this, with what the merge agent
  says about the move. The message attaches the merge agent's review. When a reason tells you to
  read the document of an event, the message attaches that document too. It also attaches the explainer page,
  which a builder makes before the pull request opens. The page has a short summary, the reason, a
  tour of the files, a map of the risk and where to look. Each Before and After pair of the task's pictures shows side by side in the question, and
  the other pictures show under it. For each part that cannot go, a `Missing:` line tells why,
  and the question goes all the same. Your answer approves the commit that the question names.
  [The merge rules](merge.md#merge-it) say when that approval can carry.
- Each question has one place. You can also type your answer to a question of the Inbox in the
  session of the task. Lem then takes the question out of the Inbox.
- For a task with no session, the board server sends its questions, and one note in place of
  its other waits. The note has a link to the page of the task on the board. There,
  **Open a session at the Mac** opens one. A note about a merge also has the review and
  the pictures.
- A reply that is only "go alone", "go alone, plan only", "with me", "busy" or "back" is a
  word, not an answer. It works in the thread of a task also when no question waits there
  ([When you go away](when-lem-needs-you.md#when-you-go-away)).
- Three messages ask you nothing: the weekly digest, the proposals of the night and the retro,
  and the proposals of [the scan](scan.md).
  The digest lists what merged, and the tasks that waited on a question of yours after your yes.
  [What Lem tells you](when-lem-needs-you.md#what-lem-tells-you) tells more.
- The links to the board use its Tailscale address. While the door of the board is closed, a
  message has no link to the board. In its place, one line says that `/lem serve tailscale` opens
  the door.

On the board, the page of the task and its row in "Waits for you" link to its thread. When the
Inbox does not run, a task cannot ask you a question of the Inbox. The page of the task then says
why it has no link.

Your reply in the Inbox comes into the task's session through the Plannotator plugin of Claude
Code, which `lem doctor` requires. Install the plugin and turn the Inbox on before the task
sessions start. A session that started before then gets your reply only when it reads the thread
again, at its next start or wake-up.

See the [Plannotator Inbox reference](https://plannotator.ai/docs/reference/inbox/) for setup.

## Commands

Type these in Claude Code:

- `/lem serve`: starts the [board server](board.md#the-server) if necessary, and gives the
  board's address.
- `/lem serve restart`: stops the board server and starts it again at the same address.
- `/lem serve tailscale`, `/lem serve tailscale off`: opens or closes the door.
- `/lem serve join HOST[:PORT]`, `/lem serve leave HOST`: adds or removes a second computer
  ([Two computers](two-computers.md#two-computers-one-address)).

After a remote login with no Claude Code, run Lem's command to start the server:

```bash
lem serve ensure
```
