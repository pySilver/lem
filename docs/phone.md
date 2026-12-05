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

The board sends no notifications. The phone gets them from [your Inbox](#answer-from-the-inbox).
When the computer sleeps, the phone cannot open the board.

The board on the phone only shows. Each row that waits links to the task's thread in
[your Inbox](#answer-from-the-inbox), and you answer there. A task with no session has
**Open a session at the Mac**.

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

- The session of a task sends its own questions there, as
  [When Lem needs you](when-lem-needs-you.md#how-a-task-asks-you) tells. Each question has its
  words and its options, and the guess of the task first. More questions of one moment are one
  message. When no session runs the task, the board server sends the question.
- Criteria that wait for your yes go as one question with Yes and No, under the full text of
  `criteria.md`. The Inbox shows the text as Markdown, with its headings, lists and charts.
  Above the criteria, the question shows the result of the personas' read. After a change, it
  also shows your note and each changed criterion before and after. The question also shows the result of the [check against the code](flow.md#the-standard-track):
  one line for each agent, then the agents' own words, also as Markdown. The message attaches
  `criteria.md`. Put a note on a line of this file to change a criterion or to ask about it.
  [One rule](when-lem-needs-you.md#your-yes-to-the-criteria) reads your answer.
- The board server sends the other things that wait for you: a breaker, a plan to read, a block,
  your order, a step of yours. It sends each 10 to 20 seconds after it starts to wait. An answer
  in the session before then sends nothing to your phone. The note of a task with no session can
  go at once. A merge can go at once, or it waits for its explainer page, 20 minutes at most.
- A merge that waits for you is one question with the link to the pull request and why the merge
  is yours. The message attaches the merge agent's review. It also attaches the explainer page,
  which the session of the task makes. The page has a short summary, the reason, a tour of the
  files, a map of the risk and where to look.
  [`branch.explainer`](settings.md#configlemsettingstoml) stops the page. Each Before and After pair of the task's pictures shows side by side in the question, and
  the other pictures show under it. For each part that cannot go, a `Missing:` line tells why,
  and the question goes all the same. Your answer approves the commit that the question names.
  [The merge rules](merge.md#merge-it) say when that approval can carry.
- The first answer counts: in the Inbox, on the page or in the session. Lem then closes the
  question in the other places.
- A task with no session gets a note with a link to its page on the board, and no question.
  There, **Open a session at the Mac** opens one. A note about a merge also has the review and
  the pictures.
- A reply that is only "go alone", "go alone, plan only", "with me", "busy" or "back" is a
  word, not an answer. It works in the thread of a task also when no question waits there
  ([When you go away](when-lem-needs-you.md#when-you-go-away)).
- Two messages ask you nothing: the weekly digest, and the proposals of the night and the retro.
  The digest lists what merged, and the tasks that waited on a question of yours after your yes.
  [What Lem tells you](when-lem-needs-you.md#what-lem-tells-you) tells more.
- The links to the board use its Tailscale address. While the door of the board is closed, a
  message has no link to the board. In its place, one line says that `/lem serve tailscale` opens
  the door.

On the board, the page of the task and its row in "Waits for you" link to its thread. When the
Inbox does not run, a task cannot ask you, and the page of the task says why it has no link.

Your reply in the Inbox comes into the task's session through the Plannotator plugin of Claude
Code, which `lem doctor` requires. Install the plugin and turn the Inbox on before the task
sessions start. A session that started before then gets your reply only when it reads the thread
again, at its next start or wake-up.

See the [Plannotator Inbox reference](https://plannotator.ai/docs/reference/inbox/) for setup.

## Two computers, one address

1. On each computer, type `/lem serve tailscale` one time.
2. On the computer whose address you open, type `/lem serve join HOST[:PORT]`.

`HOST` is the Tailscale name of the other computer. Lem uses this computer's door port if you
omit `:PORT`.

- If both doors use the same port, type `/lem serve join mac-mini`.
- If the other door uses a different port, add that port. For port 4538, type
  `/lem serve join mac-mini:4538`.

That address then lists the repositories of both computers. The board never waits for the other
computer, and shows its last answer. After 10 seconds, the rows of that computer
show the age of that answer, for example "last answer 2m 05s ago". A computer that does not answer shows "Not reachable".
`/lem serve leave HOST` removes it.

Your "busy" and your "back" ([When you go away](when-lem-needs-you.md#when-you-go-away)) go to
each joined computer, in the two directions. The tasks there go alone, or ask you again, as on the
computer where you said the word. A computer that sleeps gets the newer word when it answers again.

The browser tab, the sidebar header and the switcher show the computer and the repository. Each
repository has its own `/HOST/REPOSITORY/` address, even when two repositories have the same name.

### Open a session of the other computer

On the computer with your agterm, open the board at its local address, `http://127.0.0.1:4536/`.
The Tailscale address shows no button there. A task of the other computer then
has **Open the session**. A click shows its session and its companions in your
agterm.

This needs:

1. ssh from this computer to the other computer, with a key. Lem uses the Tailscale name. For
   another name or user, write a `Host` alias of the Tailscale name in `~/.ssh/config`.
2. On the other computer, agterm in Live sessions mode. In agterm's Settings, General, set
   Restore sessions to Live sessions, and restart agterm.
3. On the other computer, agterm's command line tool, `agtermctl`.
4. On this computer, agterm 0.42.0 or newer.

`lem doctor` shows one row for each joined computer. When a click fails, the page tells why and
what to do.

Your agterm can show a session of the other computer. Then a question page of that session
opens over it in your agterm, through the Tailscale address of the other computer. It does not
take the focus.

## Commands

Type these in Claude Code:

- `/lem serve`: starts the [board server](board.md#the-server) if necessary, and gives the
  board's address.
- `/lem serve restart`: stops the board server and starts it again at the same address.
- `/lem serve tailscale`, `/lem serve tailscale off`: opens or closes the door.
- `/lem serve join HOST[:PORT]`, `/lem serve leave HOST`: adds or removes a second computer.

After a remote login with no Claude Code, run Lem's command to start the server:

```bash
lem serve ensure
```
