---
worth: no
where: skills/lem/assets/board.css:.ws-item + .ws-head
added: 2026-12-06
---
# The rule of a group's head after an item of the workspaces menu never matches

The rule `.ws-item + .ws-head` of `skills/lem/assets/board.css` draws a line and space above a
group's head that follows an item of the menu of workspaces. It never matches: `switcher.html`
makes each `.ws-head` the first child of its `.ws-group`, and the menu has one group
(`src/lem/board/pages/spaces.py` gives `groups=(group,)`).
Decided against: only a reader of the code meets it
