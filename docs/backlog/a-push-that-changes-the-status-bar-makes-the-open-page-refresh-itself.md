---
worth: later
where: tools/board-kit/controllers/stream.js:connect
added: 2026-12-01
---
# A push that changes the status bar makes the open page refresh itself

On an open task page of the board, a push of the stream that changes the status bar (any new journal
entry in the workspace, which changes its "N entries") morphs `#status`. The morph attaches
`#status .st-live` again, so Stimulus runs the stream controller's `connect`, which calls `open`.
That open names the page token from before the push: in one round the push had id
`3b490af0d9e08c3e` and the open said `rendered=8817e0e572ddcaf5`. So the server takes the page as
behind (`src/lem/board/stream.py`, `behind`) and sends a `refresh`, and the page fetches itself
again after the push. This came in 14 of 14 rounds of the investigation of task
lost-server-case-flakes-under-load, on 2026-12-01; why the open reads the old token was seen in its
logs and not read to its end in the code. It goes against the aim of c09869a5, that a change loads
only the parts it changed, on every journal entry. The reconnect also sets `lastMessage` to 0, so
the status shows "live" with no "last change" for a moment. When it is fixed, the lost-server cases
of `tests/browser/test_close_refresh.py` keep passing, because they take each change as the page's
refresh.

Seen outside the change by the builder of task lost-server-case-flakes-under-load (2026-12-01); the base commit has it.
