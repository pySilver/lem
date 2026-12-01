---
worth: later
where: tools/board-kit/controllers/stream.js
added: 2026-12-01
---
# A refresh that came just before a post can stop that post

Turbo takes the stream's refresh 150 ms after it comes (`pageRefreshDebouncePeriod`). The stream
controller holds a refresh that comes while a form is being posted (`onRender` reads `posts`).
A refresh that came before the post began is not held: its timer already runs. When the owner
clicks "Start a task" on a backlog item inside those 150 ms, the refresh visit starts while the
post is on its way, and Turbo's visit stops the post. The task's session can open while the tab
stays on the backlog.

The stream sends a refresh only when the page changed outside every pushed part
(`src/lem/board/pages/parts.py`), so the road needs such a change in the 150 ms before a click.
The review of pull request 142 found it by reading (GPT 6.2 Sol, 2026-12-01); nobody has
reproduced it. That pull request removed the common case of the same end: the status bar's own
push, which made the controller forget the post at each push.

A repair holds a refresh whose timer runs when a post begins, as `onRender` holds one that comes
later. Its sibling is "A visit inside Turbo's refresh debounce leaves the next refresh visit
unmarked", in the same 150 ms.
