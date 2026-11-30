---
worth: no
where: tools/board-kit/controllers/search.js:onFocus
added: 2026-11-29
---
# The search pulls the focus back with no check for another dialog over it

`onFocus` of the search moves the focus back to the search field whenever it leaves the open
search, with no check for another dialog over it. The New task overlay's own `onFocus` skips a
target inside an `[aria-modal="true"]` part, which the search is, so the two do not fight: with the
search open, a click on "+" opens the overlay and the focus stays in the search field. A third
dialog that moved the focus as both do, with no such check, could make the two pull the focus back
and forth.
Decided against: no dialog of the board meets it today.
