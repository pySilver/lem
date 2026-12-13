# The board on your phone

Your phone opens [the board](board.md) through [Tailscale](https://tailscale.com), a private
network of your devices. Only your Tailscale login gets access. Lem needs Tailscale only for
another device.

## Set it up one time

1. Install Tailscale on the computer and on the phone.
2. Sign in to both with the same account.
3. In the Tailscale admin console, turn on MagicDNS and HTTPS.
4. Type `/lem serve tailscale` in Claude Code, or `$lem serve tailscale` in Codex. This opens the door: a second port of the board
   server, 4537 by default, that only your Tailscale login reaches.
5. On the phone, open the `tailscale` address that Lem gives.
6. In the browser's share menu, select "Add to Home Screen".
7. Open Lem from the Home Screen, and open "Waits for you".

The board sends no notifications. The [Plannotator Inbox](#answer-from-the-inbox) sends them to
your phone.
When the computer sleeps, the phone cannot open the board.

The board on the phone only shows. A row of a task that waits links to the task's thread in
[your Inbox](#answer-from-the-inbox) when the board server sent the question of the row there,
or moved its talk there [when you left the Mac](when-lem-needs-you.md#when-you-leave-the-mac).
It links there too when the task sent a page of questions of its talk. Answer each question of the
Inbox in the Inbox. Each other row of a talk has no link: its line or its criteria wait in the
session at the Mac. A task with no session has **Open a session at the
Mac**. A [line of `/lem new`](when-lem-needs-you.md#before-the-task-exists) that waits before its
task exists has a row with no link, as "Waits in session shop-notes at the Mac". Answer it in that
session at the Mac.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/screens/phone-dark.png">
  <img src="assets/screens/phone-light.png" alt="The board on a phone: the column Waits for you, with three tasks" width="390" height="844">
</picture>

*The board on a phone. The picture shows demo data.*

## Answer from the Inbox

The [Plannotator Inbox](https://plannotator.ai/inbox/) is [required](install.md#required). Each
task has a thread there with its name. Lem sends to the Inbox while it runs on this computer.
Your phone opens it through its Tailscale address. With no such address, Lem still sends, and
`lem doctor` warns that the phone cannot open the Inbox. Then only Cloudflare Access, when you set
it up for the Inbox, lets the phone open it.

- The session of a task sends there each question that is not a line or the criteria of a talk,
  as [When Lem needs you](when-lem-needs-you.md#how-a-task-asks-you) tells. At the Mac, a page of
  questions of a talk shows its thread over the session. Each question has its
  words and its options, and the guess of the task first. A question with options other than a
  bare Yes and No also gives its context, a story in steps, the pro and the cost of each option,
  and why the task guesses its option
  ([A question with options](when-lem-needs-you.md#a-question-with-options)). A question that comes with an
  [explainer page](when-lem-needs-you.md#the-explainer-page) opens with the line of that page, and
  the message attaches the page. A question has one only when it asks for your yes to a criterion,
  or when you asked for one. More questions of one moment are one message. When no session runs the task, the board server sends the question.
- The board server moves the lines and the criteria of a talk to the Inbox
  [when you leave the Mac](when-lem-needs-you.md#when-you-leave-the-mac): one message for each
  task. Nothing moves back.
- Criteria go to the Inbox only in such a move. You give your yes to the criteria in a talk. An
  autonomous task or a task of the [night](night.md) does not ask for it
  ([Your yes to the criteria](when-lem-needs-you.md#your-yes-to-the-criteria)).
- The board server sends the other things that wait for you. These are a breaker, the review's
  stop, a plan to read, a block, a fact for an investigation and a step of yours. It also sends
  the order of an [autonomous task](when-lem-needs-you.md#an-autonomous-task) that names a task
  that Lem does not have. The message of a breaker opens with the line of its explainer page, and attaches
  the page. A plan to read comes with no explainer page.
  The server sends each 10 to 20 seconds after it starts to wait. An answer
  in the session before then sends nothing to your phone. The note of a task with no session can
  go at once. A merge goes at once, with the explainer page of its pull request.
- A merge that waits for you is one question with the link to the pull request and why the merge
  is yours. When the pull request is not green, the question lists each reason. When the base
  moved after the checks, the last line of the question tells this, with what the merge agent
  says about the move. The message attaches the merge agent's review. When a reason tells you to
  read the document of an event, the message attaches that document too. It also attaches the explainer page,
  which a builder makes before the pull request opens. The page shows no code, and the question
  gives the decisions that were taken for you
  ([A merge that is yours](when-lem-needs-you.md#a-merge-that-is-yours)). Each Before and After pair of the task's pictures shows side by side in the question, and
  the other pictures show under it. For each part that cannot go, a `Missing:` line tells why,
  and the question goes all the same. Your answer approves the commit that the question names.
  [The merge rules](merge.md#merge-it) say when that approval can carry.
- Each question has one place. You can also type your answer to a question of the Inbox in the
  session of the task. Lem then takes the question out of the Inbox. Lem takes your first answer
  to a question, and a second answer changes nothing.
- For a task with no session, the board server sends its questions, and one note in place of
  its other waits. The note has a link to the page of the task on the board. There,
  **Open a session at the Mac** opens one. A note about a merge also has the review and
  the pictures.
- A reply that is only "go alone", "with me", "busy" or "back" is an answer like any other text.
  No word moves a task after its open ([An autonomous task](when-lem-needs-you.md#an-autonomous-task)).
- Two messages ask you nothing: the weekly digest, and the proposals of [the scan](scan.md).
  The digest lists what merged, and the tasks that waited on a question of yours after your yes.
  The [review](night.md#the-review) of the night and the retro asks you Keep or Drop on 5
  findings or fewer. Your Keep writes an item on the Backlog of the board.
  [What Lem tells you](when-lem-needs-you.md#what-lem-tells-you) tells more.
- The links to the board use its Tailscale address. While the door of the board is closed, a
  message has no link to the board. In its place, one line says that `/lem serve tailscale` opens
  the door.

On the board, the page of the task and its row in "Waits for you" link to its thread. When the
Inbox does not run, a task cannot ask you a question of the Inbox. The page of the task then says
why it has no link.

Your reply in the Inbox comes into a task session on Claude Code through the Plannotator plugin of
Claude Code, which `lem doctor` then requires. A task session on Codex gets your reply through its
own thread. Install the plugin and turn the Inbox on before the task sessions start. A session that started before then gets your reply only when it reads the thread
again, at its next start or wake-up.

See the [Plannotator Inbox reference](https://plannotator.ai/docs/reference/inbox/) for setup.

## Commands

Type these in Claude Code. In Codex, type `$lem` in place of `/lem`.

- `/lem serve`: starts the [board server](board.md#the-server) if necessary, and gives the
  board's address.
- `/lem serve restart`: stops the board server and starts it again at the same address. While
  the server runs a merge, Lem refuses it and names the merge. Run it again when the merge ends.
- `/lem serve tailscale`, `/lem serve tailscale off`: opens or closes the door.
- `/lem serve join HOST[:PORT]`, `/lem serve leave HOST`: adds or removes a second computer
  ([Two computers](two-computers.md#two-computers-one-address)).

After a remote login with no session of Claude Code or Codex, run Lem's command to start the
server:

```bash
lem serve ensure
```
