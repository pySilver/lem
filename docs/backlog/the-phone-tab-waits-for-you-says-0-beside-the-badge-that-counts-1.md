---
worth: later
where: src/lem/board/templates/tasks.html:ktab
added: 2026-12-21
---
# The phone tab "Waits for you" says 0 beside the badge that counts 1

An owner looks at the board on a phone while a task in Building has no session. The wait stands
in the sidebar and in the badge "Waits for you 1", but no card of it is in the first column. The
phone's tab of that column (`ktab` in `src/lem/board/templates/tasks.html`) shows
`column.total`, the count of the column's cards, as every tab does, so it says "Waits for you 0".
The empty column now says "No task needs your step here" (`ELSEWHERE` in
`src/lem/board/views/tasks.py`), but the tab and the badge still give two counts for one name.
