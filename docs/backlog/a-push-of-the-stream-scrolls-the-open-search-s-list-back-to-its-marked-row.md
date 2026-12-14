---
worth: later
where: tools/board-kit/controllers/search.js:mark
added: 2026-12-14
---
# A push of the stream scrolls the open search's list back to its marked row

On the board at a phone's width (390 x 844, headless Chromium), with 30 more building tasks, the
owner opens the search with the search button and scrolls its list of results to its end: the list
`#search-list` stands at `scrollTop` 1057 of 1834. One task moves from building to ready, and the
stream pushes it. Once the push is drawn, the list stands at `scrollTop` 4: it jumped back to its
first row. The cause is in `tools/board-kit/controllers/search.js`: `onMorph` calls `filter(true)`
on each `turbo:morph` while the box is open, and `filter` calls `mark`, which runs
`row.scrollIntoView({ block: 'nearest' })` on the marked row. Each push of the stream ends with a
`turbo:morph`, so with tasks at work the list moves back under the owner's finger at each push.
The pill strip of the phone's columns had the same cause in `columns.js`, fixed by task
mobile-pills-keep-their-scroll.

Seen outside the change by the builder of task mobile-pills-keep-their-scroll (2026-12-14); the base commit has it.
