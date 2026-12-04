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
8. Tap "Turn on", and allow notifications.

The phone then gets a notification when something starts to wait for you. When the computer
sleeps, the phone cannot open the board.

The board on the phone only shows. Each row that waits links to the task's thread in
[your Inbox](#answer-from-the-inbox), and you answer there. The row of a question says what
waits for your answer: a part of the work, or the whole task. A task with no session has
**Open a session at the Mac**.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/screens/phone-dark.png">
  <img src="assets/screens/phone-light.png" alt="The board on a phone: the column Waits for you, with three tasks" width="390" height="844">
</picture>

*The board on a phone. The picture shows demo data.*

### The key and the devices

You supply no key for the notifications. The board server makes its key, `push-key.pem` in
`~/.config/lem/`, the first time that the board opens in a browser that can show notifications.
The server signs each notification with this key. When a device turns on the notifications, the server adds the device
to `push.json` in the same folder.

## Answer from the Inbox

The [Plannotator Inbox](https://plannotator.ai/inbox/) is [required](install.md#required). If it runs on this computer
and has a Tailscale address, Lem sends what waits for you to it. Each task has a thread there
with its name. A question there has the same answers as in
the task's session.

- Lem sends a question or a card 10 to 20 seconds after it starts to wait. An answer in the
  session before then sends nothing to your phone. A merge, and the note of a task with no
  session, can go at once.
- A card (a question page of the task) that asks one thing goes as that question, with the words
  of its page. A card after your yes to the criteria goes with the parts of its page that
  [When Lem needs you](when-lem-needs-you.md#a-question-after-your-yes) lists. The task's session reads your reply, closes the card, and acts on your pick. A card
  with more questions or with values to set goes as a note. Answer it in the task's session.
- Criteria that wait for your yes go with the full text of `criteria.md` above the question, and a
  link to the task's Criteria tab. The Inbox shows the text as Markdown, with its headings, lists
  and charts.
  The question also shows the result of the [check against the code](flow.md#the-standard-track).
  It has one line for each agent, then the agents' own words, also as Markdown.
  The message attaches `criteria.md`. Put a note on a line of this file to change a criterion or
  to ask about it. The task's session reads the note as your note on the criteria, and never as
  your yes, also when your reply says "Yes". Then it asks you again. A note on the file of an
  older question changes nothing: the session only answers it.
- A merge that waits for you goes with the first lines of the merge agent's review and the link to
  the pull request. Your answer approves the commit that the question names.
  [The merge rules](merge.md#merge-it) say when that approval can carry.
- The first answer counts: in the Inbox or in the session. Lem then closes the question in the
  other place.
- A task with no session gets a note with a link to its page on the board, and no question.
  There, **Open a session at the Mac** opens one.
- The links to the board use its Tailscale address. While the door of the board is closed, a
  message has no link to the board. In its place, one line says that `/lem serve tailscale` opens
  the door.

On the board, the page of the task and its row in "Waits for you" link to its thread. When the
Inbox does not run, or has no Tailscale address, Lem sends nothing there. The page of the task
then says why it has no link.

Your reply in the Inbox comes into the task's session through the Plannotator plugin of Claude
Code. Install the plugin and turn the Inbox on before the task sessions start. A session that
started before then gets no reply from the Inbox: answer its questions in the session at the Mac.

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
