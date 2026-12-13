---
worth: no
where: src/lem/app/owner/word_reply.py:his_reply
added: 2026-12-13
---
# No case fails when the author check of the owner's Inbox reply alone is broken

The tester of the task codex-seats-must-fix-left-open (2026-12-12) broke, in a throwaway copy, the
author check of `word_reply.his_reply` and the person check of `inbox_thread.named`, and left the
reply's binding to Lem's question as it was: no case on the base failed. The binding alone still
refuses an agent's message there, and
`test_criterion_9_his_reply_to_the_tasks_ask_in_the_inbox_proves_his_decision` fails when the
binding breaks too, so the owner's word stays proved today; only a later change that loosens both
would meet no test.
Decided against: the binding holds the owner's word today, and only a reader of the tests meets it
