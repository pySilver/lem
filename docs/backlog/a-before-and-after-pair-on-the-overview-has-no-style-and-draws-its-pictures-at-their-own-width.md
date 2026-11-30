---
worth: later
where: src/lem/board/templates/task/shared.html:shots
added: 2026-11-29
---
# A before-and-after pair on the Overview has no style, and draws its pictures at their own width

A task's "What we are building" card on the Overview shows a before-and-after pair through the
macro `shots`: a `figure.pair-card`, a `div.md-pair`, and in it each picture as a plain `a` and
`img`. No rule of `board.css`, `lem.css` or the board kit names `pair-card` or `md-pair`, and the
`a` has no class `pic`, so neither `.app a.pic img { max-width: 100% }` nor `.app .pair` reaches
it. A builder's pair of 1440-pixel screenshots (`media/form-before.png`, `media/form-after.png`)
then draws one picture under the other at its own width, and not side by side in the card. Read in
the template and the CSS only, not yet seen in a browser.
