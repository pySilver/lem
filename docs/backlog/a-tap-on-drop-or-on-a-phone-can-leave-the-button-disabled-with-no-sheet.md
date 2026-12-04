---
worth: later
where: tools/board-kit/app.js
added: 2026-11-28
---
# A tap on Drop or + on a phone can leave the button disabled with no sheet

In the board's browser tests at a phone width (390 by 844), a tap on "Drop…" of a breaker, or on
"+" for a new task, left the button disabled, with no confirm sheet and no page, for 5 to 15
seconds. It happened 4 times in about 40 cases, while the machine's load average was 40 to 100,
and never in a run alone (the task board-views-tight-like-linear, its report 01, 2026-11-27).

What a reader would get wrong: a slow test machine is not shown to be the whole cause. On
2026-11-29 the owner met a slow board on his own machine ("I click the card, nothing happens for
1-2 sec and then card opens"), and the measurement of the task `board-card-opens-at-once` found,
among five causes, a click that a stream refresh takes away: Turbo's page refresh against the
frame visit, 4 of 9 tries (`tools/board-kit/refresh.js`). "Drop…" was a GET form into the frame
`task` (`src/lem/board/templates/forms.html`, which #153 removed with the board's forms), and
Turbo disables its button while the request runs, so that cause can take its sheet. "+" is a plain link (`bars.html`), and no measurement says
why it failed. Neither tap was traced: no run kept the request, its answer or a refresh over it.

`tests/browser/test_kept.py` opens Park, Drop and "+" by their address since that task, which
skips the tap.

- (a) Nothing until the branch of `board-card-opens-at-once` is on `main`. Then tap "Drop…" and
  "+" at a phone width under such a load, each apart, and keep the request's start, its answer and
  any refresh over it. Cost: one run of the browser cases on a busy machine.
- (b) The same trace now, on `main`. Cost: it measures the board that branch replaces.

Recommendation: (a). The unknown that settles the `later` is that run: no failed tap, and the item
goes; a failed one names its cause.

Seen by the builder of task board-views-tight-like-linear (2026-11-27). Read again on 2026-11-30
in a maintaining session, with Astra.
