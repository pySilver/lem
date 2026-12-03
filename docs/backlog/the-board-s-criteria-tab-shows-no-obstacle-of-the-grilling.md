---
worth: later
where: src/lem/board/views/criteria/
added: 2026-12-02
---
# The board's Criteria tab shows no obstacle of the grilling

Before the owner's yes, one or two agents grill the acceptance criteria against the code
(`stages/interview.md`, step 5), and the record keeps what each found (`Criteria.grilling`). The
board's tab "Criteria and decisions" (`src/lem/board/views/criteria/tab.py`) shows the criteria,
the rows of their read, the approval and the changes, and nothing of the grilling: no agent's
line, no obstacle, no guess of how the work can be built, no agent that failed.

What shows the grilling today:

- The page of step 6 in the task's session: Lem's lines (`checks` of `lem criteria grilled
  SLUG`), then the agents' block as plain text.
- The question of the criteria in his Inbox: the same lines after the criteria, then the agents'
  words as Markdown (`src/lem/addons/inbox/criteria.py:grilled_of`).
- The pull request, in its checks (`src/lem/app/landing/pr_tests.py:grilled`).
- On the board, only the row's words while an agent is open, "Lem checks the criteria against
  the code" (`src/lem/board/views/rule.py:CHECKS`, `src/lem/board/views/panel/held_head.py`).

So on the board, a task whose criteria wait for his yes says nothing of an obstacle that his
page shows. #167 left it so on purpose ("The Criteria tab does not show the obstacles; the page
in the session and the Inbox do"). A repair reads `grill_lines.told` in the tab's card of the
criteria and shows the block as literal text, as the page and the pull request do.

Found by the sweep after step 4 of the plan of 2026-12-01.
