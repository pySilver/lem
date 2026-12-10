# Two computers

A task runs on the computer of the session that opened it. To work on another Mac, open it as a
remote window of agterm.

## A task on the other computer

An example with a MacBook and a Mac mini:

1. The Mac mini has its own agterm, Lem, Plannotator and clone of the repository, as
   [Install](install.md) tells. The MacBook connects to it by ssh, with its Tailscale name
   `mac-mini`.
2. On the MacBook, type `agtermctl window remote open mac-mini`. A window of the Mac mini opens in
   your agterm.
3. In a session of that window, type `/lem the footer says Terms`.
4. The task, its worktree and its checks are on the Mac mini. A question of a
   [talk](when-lem-needs-you.md#how-a-task-asks-you) shows in the session of the task, in that
   window. While that window shows the session, the questions of the talk stay there, also when
   the Mac mini is idle. Each other question goes to the Inbox of the Mac mini.
5. The board of the Mac mini shows the task. The board of the MacBook shows it too after you type
   `/lem serve join mac-mini` on the MacBook one time.

[Two computers, one address](#two-computers-one-address) gives the steps of the join.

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
show the age of that answer, for example "last answer 2m 05s ago".

A computer that does not answer shows one line over its rows, for example "mac-mini does not
answer · last answer 34h 00m ago". Its rows show only the name and the path of each repository,
dimmed, with no counts. A computer that did not answer since the board server started shows
"mac-mini has not answered yet", and no rows. `/lem serve leave HOST` removes the computer.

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
