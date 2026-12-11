---
worth: no
where: skills/lem/assets/board.css:.brand
added: 2026-12-11
---
# On a phone the beacon dot of the sidebar's brand stands on a row of its own

On a phone 390 px wide, open the board and open the sidebar's drawer. The phone rule of `.brand`
in `skills/lem/assets/board.css` gives it two columns, `32px minmax(0, 1fr)`, while the brand holds
three parts in `src/lem/board/templates/sidebar.html`: the mark, the name block and the beacon dot
(`<i class="beacon">`). The dot wraps to a row of its own under the mark, at the drawer's left edge,
and adds that row's height to the drawer's head. The phone rule just above it hides `#beacon`, an id
that no template gives, so it hides nothing. Seen in the phone pictures of the task
board-small-visual-fixes, and there before it.

Decided against: the dot still shows the board's state, and the drawer's head is one row taller.
