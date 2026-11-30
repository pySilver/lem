---
worth: no
where: tools/board-kit/refresh.js
added: 2026-11-30
---
# A visit inside Turbo's refresh debounce leaves the next refresh visit unmarked

Turbo takes the stream's refresh 150 ms after it comes (`pageRefreshDebouncePeriod`).
`refresh.js` sets `asked` when Turbo renders the refresh, and its adapter's `visitStarted` clears
it at the next visit. A visit that starts and ends inside those 150 ms, such as a click on a card,
clears `asked`, so the refresh visit that Turbo starts after the debounce is not marked as a
refresh. A click on a card while that visit loads then does not cancel it (`lem:cancel-refresh`
finds no marked visit), and the visit's render may put the old address's panel back. The builder
of task board-card-opens-at-once found it by reading; the base commit has it.

Decided against: found by reading and never reproduced; the browser tests of the click during a refresh pass.
