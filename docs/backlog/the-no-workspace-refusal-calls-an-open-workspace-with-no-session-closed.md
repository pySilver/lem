---
worth: later
where: src/lem/app/sessions/placing.py:refused
added: 2026-12-07
---

# The no-workspace refusal calls an open workspace with no session closed

`workspace_for` builds the set of known workspaces from the sessions agterm lists, so a workspace
that is open but holds no session is not in it. agterm has such workspaces: `agtermctl workspace
new` makes one with no session, and Lem's agterm adapter opens a session in an empty workspace by
name.

The run: Lem opened the sessions of fix-login in workspace W-9. Each of them closed, and W-9 stays
open with no session in it. From his Inbox the owner says "go alone" for fix-login. The refusal
and his line then say "the agterm workspace where the sessions of fix-login ran is closed", while
W-9 stands open in his sidebar. The step the line gives (`lem session open fix-login` in an agterm
session of the repository) still opens the session, so he is not stuck, but the reason is a fact
Lem did not see.

The repair: say what Lem saw, "agterm shows no session in the workspace where the sessions of
fix-login ran: it is closed or empty", in `refused`, its docstring, the module docstring and the
expected whys of the two tests that hold it (`tests/unit/sessions/test_acts.py`,
`tests/unit/owner/test_later_go_alone.py`). Found by review 1 of the task
no-workspace-refusal-says-the-truth.
