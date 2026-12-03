---
worth: no
where: src/lem/board/templates/task/overview.html
added: 2026-12-03
---
# A link straight in a card of a task's Overview shows in the browser's default blue

On the Overview of the demo task `refund-line-on-receipt`, the "What we are building" card ends
with the link "1 important decision waits for a look", which the macro `href` of `parts.html`
draws as a plain `a` straight in the `section.card`. No rule of `board.css` or `lem.css` colors
such a link (`.md a`, `.facts a` and the `.app .now-body a` group name other parents), so it shows
in the browser's default blue, not in the board's accent. Seen in a picture of the board of a
browser case at 1440 by 900 pixels.
Seen outside the change by the builder of task before-after-pair-gets-style (2026-12-03); the base commit has it.
Decided against: the link reads and works; only its color differs from the board's palette.
