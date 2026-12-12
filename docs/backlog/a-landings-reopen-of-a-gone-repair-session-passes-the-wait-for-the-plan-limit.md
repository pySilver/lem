---
worth: no
where: skills/lem/stages/land-repair.md
added: 2026-12-11
---
# A landing's reopen of a gone repair session passes the wait for the plan limit

A landing whose base is red opens a repair task and waits for it with `lem session wait REPAIR
--until landed,dropped,answered` (`skills/lem/stages/land-repair.md`). When that wait ends with
`"gone": true`, the landing's session opens the repair's session again with `lem session open
REPAIR --why dead`. The why `dead` is one of the owner's, so `limit_hold.checked` in
`src/lem/app/sessions/limit_hold.py` lets it pass: while another task session on the Mac waits for
the plan limit, this open still starts one session that the owner did not ask for, and that session
meets the same 429 and joins the wait.

Seen by the polish pass of task plan-limit-waits-and-wakes-in-place (2026-12-11), its decision 47.

Decided against: it needs a red base, a gone repair session and a plan limit at once, and its one session only joins the wait
