---
worth: later
where: skills/lem/stages/learn.md
added: 2026-12-05
---
# An HTML report of what Lem learns

The owner asks for one HTML page that shows what Lem learned in a repository. Today he finds it in
four places: the lines of `.lem/lessons.md`, the edits that `/lem learn` made to the file that owns
a step, the corrections that the correction queue collected (`corrections.collect`), and the
proposals of the night and the retro with their verdicts, which the board's **Backlog** lists and
which a retro sends to his Inbox as a file (`docs/night.md`). No page puts them side by side.

What the report shows. The task that filed this item named the lessons, the corrections and the
proposals; the rest of this list and the next paragraph are the proposal of this item:

- each lesson of `.lem/lessons.md`, with the step it is about;
- each correction that came back and the file whose edit took it;
- the proposals of the night and the retro, each with the reviewer's verdict and the item it
  became;
- for each of these, its day.

When he opens it: after each retro, from a link in the retro's message in his Inbox and from the
board, and at any time at the Mac with a `/lem` command.

Unknown, and for the task that takes this item to settle with him:

- whether the page is one of the board's views, a page that the retro writes, or both;
- the time that it covers: the last week, since the last retro, or all;
- whether a correction that the queue collected and no retro took shows too;
- whether the page shows the same in each repository of the board, or one repository at a time.

The task that takes this item removes it, and in the same commit the case
`test_the_backlog_asks_for_an_html_report_of_what_lem_learns` of `tests/unit/guides/test_guides.py`,
which fails when the item is gone.

Raised by the owner in step 9 of `docs/plans/2026-12-03-lem-on-plannotator.md` ("A backlog item for
an HTML report of what Lem learns"), filed on 2026-12-05 by the task
`docs-and-site-after-plannotator`.
