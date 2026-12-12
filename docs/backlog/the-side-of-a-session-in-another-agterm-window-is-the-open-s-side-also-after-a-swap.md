---
worth: no
where: src/lem/app/sessions/seen.py:side_of
added: 2026-12-13
---
# The side of a session in another agterm window is the open's side, also after a swap

The session of `export-notes-in-order` runs in a second agterm window, and agterm moved its agent's terminal from the left pane to the right one (a swap). `seen.side_of` asks `AgtermLooks.slot` for the pane that holds the open's stable token, and `slot` reads `agtermctl tree` of the command's window only, so it gives None and `side_of` takes the left side that the open names. The board's read of the unread wake (`limit_unread.waiting`) and the server's wake line (`limit_step.side_of`) then go to the mailbox of the left pane, a shell, and not to the pane where Claude Code runs.

Decided against: it needs a session in a second window and a swap of its panes there, and no run shows that today.
