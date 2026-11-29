---
worth: later
where: src/lem/board/views/artifacts/chosen.py:chosen_of
added: 2026-11-29
---
# A link to an artifact opens the first document instead of the file it names

On the board's task page of the demo afternoon, open the tab Artifacts of `refund-line-on-receipt`
and click "Report". The address becomes
`/studio/shop/tasks/refund-line-on-receipt/artifacts/report.md/`, but the tab still shows and
selects `task.md`, the first document. Opening `.../artifacts/page.html/` directly also shows
`task.md`, and the panel gets no `page-open`; the same address without the last slash,
`.../artifacts/page.html`, opens the page wide. `src/lem/board/inputs/names.py:task_href` puts a
slash after each file ("Turbo needs the slash after a file"), the route
`{TASK}/artifacts/{path:path}` in `src/lem/board/pages/routes.py` passes `page.html/` as the path,
and `src/lem/board/views/artifacts/chosen.py:chosen_of` finds no entry of that name, so the board
falls back to the first document. No test opens an artifact by an address with the slash.

Seen outside the change by the builder of task pull-link-shows-once (2026-11-29); the base commit has it.
