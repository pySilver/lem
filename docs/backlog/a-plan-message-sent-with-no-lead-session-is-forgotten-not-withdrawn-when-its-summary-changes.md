---
worth: yes
where: src/lem/addons/inbox/rules.py:action
added: 2026-12-07
---
# A plan message sent with no lead session is forgotten, not withdrawn, when its summary changes

`rules.action` forgets a plan message that went out while no lead session was named, instead of
withdrawing it, when the plan's summary changes. The owner then sees two open plan messages for one
task in its Inbox thread, A and B, and may answer the stale one.

Seen by the merge agent of change-ask-five-gaps (PR 254, 2026-12-07, "What you should see"), as the
review's one "should": the rule is older than that change, and the fix is small (withdraw it, as the
named-session path does), with a test that sends A with no lead session, changes the summary, and
asserts one open message.
