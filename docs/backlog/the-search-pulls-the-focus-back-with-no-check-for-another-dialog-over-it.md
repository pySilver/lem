---
worth: no
where: tools/board-kit/controllers/search.js:onFocus
added: 2026-11-29
---
# The search pulls the focus back with no check for another dialog over it

`onFocus` of the search moves the focus back to the search field whenever it leaves the open
search, with no check for another dialog over it. A dialog that moved the focus as the search
does, with no such check, could make the two pull the focus back and forth.
Decided against: no dialog of the board meets it today.
