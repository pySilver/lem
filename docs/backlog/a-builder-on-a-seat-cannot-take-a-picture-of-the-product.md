---
worth: later
where: skills/lem/harness/claude-code.md
added: 2026-12-19
---
# A builder on a seat cannot take a picture of the product

In the task board-update-waits-for-codex on 2026-12-18 (PR 432, merged as 55ad4f66c), the review's
must-fix m1.1 asked for pictures of the board's update overlay. The builder seat came from the
settings, so the builder ran through `lem seat run SLUG builder`. That worker's sandbox refuses a
local port and Chromium's Mach port, and two builders on the seat took no picture. The session
then started the builder on the Agent tool, as the landing's review agent runs (the task's
decision 4).

So every change to what a person sees, on a repository whose settings name a builder seat, loses
its before and after pictures on the seat, or the session finds the cause again and starts the
builder another way. The explainer page's picture does not meet this: Lem takes it at `lem land
explainer --made`, outside every worker's sandbox.
