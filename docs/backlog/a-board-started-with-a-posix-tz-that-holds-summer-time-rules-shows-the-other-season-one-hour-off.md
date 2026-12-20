---
worth: later
where: src/lem/kernel/clock.py:zone
added: 2026-12-21
---
# a board started with a POSIX TZ that holds summer-time rules shows the other season one hour off

an owner starts the board server with `TZ='CET-1CEST,M3.5.0,M10.5.0/3'`, a POSIX `TZ` that names no key `ZoneInfo` reads, so `zone()` takes the C library's offset of now as a fixed offset; started on December 6, the board shows December 6 06:19Z as 07:19+01:00, which is right, and July 6 06:19Z as 07:19+01:00 too, one hour off (08:19 is right); every moment of the other season stays one hour off until the server starts again in that season, and a Mac that takes its zone from `/etc/localtime` or a `TZ` that names a key (`Europe/Warsaw`) is not affected

Seen by review round 2 of task show-local-board-facts (2026-12-20, its should 1); the task keeps the C library's offset of now for such a `TZ` (decision 8 of its plan).
