---
worth: no
where: skills/lem/assets/board.css:.tabbody
added: 2026-12-11
---
# Two phone rules of the task panel take 48 px for a tab row of 45 px

On a phone, the task panel's tab row (`.app .ptabs`, each tab with `padding: 12px 8px`, a line of
20 px and a 1 px line under it) is 45 px high. Two phone rules of `skills/lem/assets/board.css`
take 48 px for it: `.app .tabbody { min-height: calc(100dvh - 48px) }` and
`.app a.pic img { max-height: calc(100svh - 48px) }`. On a phone 390 by 844, a tab's body so has a
minimum height 3 px under the room below the tab row, and a picture is at most 3 px shorter than
that room. The phone rule of `.av-body.frame` takes 45 px.

Decided against: a difference of 3 px that nobody sees.
