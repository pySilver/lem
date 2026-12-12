---
worth: no
where: src/lem/board/pages/address.py:page_of
added: 2026-12-12
---
# A stream request with the header Turbo-Frame task would fail its render

A stream draws its tab's address through the page's provider (`address.page_of`). A stream request
that carried the header `Turbo-Frame: task` would get a `TaskFrame` from the provider
(`provider.framed`), and its render would raise `jinja2.UndefinedError`, which `Address.drawn`
does not catch. A browser's `EventSource` cannot set that header, so no request of the board
sends it today (task lighter-board-server, report 12, 2026-12-12).

Decided against: only a request that no browser of the board can make meets it.
