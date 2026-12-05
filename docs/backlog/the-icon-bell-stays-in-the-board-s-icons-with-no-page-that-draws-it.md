---
worth: no
where: skills/lem/assets/vendor/board-icons.json
added: 2026-12-05
---
# The icon bell stays in the board's icons with no page that draws it

The board's section "Notify this device when something waits" (`templates/push.html`) was the one
part of a page that drew the icon `bell`. Web Push left the board in the task
`merge-messages-in-inbox-no-web-push`, and no template of `src/lem/board/templates/` draws `bell`
now, but `skills/lem/assets/vendor/board-icons.json` still holds it: the board kit's build of a
task's worktree keeps the icons file (`--keep-icons`), since the icons need the Font Awesome Pro
download in the owner's home.

Decided against: the plan of 2026-12-05 keeps the icon, and one unused icon in the file costs a
page nothing the owner sees.
