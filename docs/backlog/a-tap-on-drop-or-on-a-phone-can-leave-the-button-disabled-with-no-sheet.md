---
worth: no
where: tools/board-kit/app.js
added: 2026-11-28
---
# A tap on Drop or + on a phone can leave the button disabled with no sheet

In the board's browser tests at a phone width (390 by 844), a tap on "Drop…" of a breaker, or on
"+" for a new task, left the button disabled, with no confirm sheet and no page, for 5 to 15
seconds. It happened 4 times in about 40 cases, while the machine's load average was 40 to 100,
and never in a run alone (the task board-views-tight-like-linear, its report 01, 2026-11-27).
Decided against: seen only on a machine under a load of 40 to 100, never in a run alone, so a slow machine may be the whole cause
