---
worth: later
where: src/lem/board/duties/seams.py:noted
added: 2026-11-30
---
# A duty problem that holds is written to serve.log again at each tick

The board server's duties run a tick about every 20 seconds. While a duty has a problem that
holds (the forge does not answer, say), `noted` in `src/lem/board/duties/seams.py` puts it on the
board and writes the same line to `serve.log` through `context.said` at each tick, not only when
the problem first appears. On 2026-11-30 a problem that held filled `serve.log` to its
1,000,000-byte cap (`LOG_CAP` in `src/lem/board/start.py`) within one day, and the start's trim
then cut the older lines, among them the lines that could show why the board's looks at GitHub
stopped. A start now keeps the newest half of the log, but a problem that holds still fills that
half with one line written again and again.

Seen by the interview of task board-looks-at-open-pull-requests (2026-11-30).
