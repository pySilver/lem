---
worth: no
where: src/lem/adapters/plannotator_inbox.py:InboxCalls.running
added: 2026-12-04
---
# A refusal of a stopped Inbox and the doctor's Inbox row name two different fixes

With the Plannotator Inbox stopped, a command of Lem that needs it is refused with
`plannotator-no-inbox`, and its fix says "the owner starts it with `plannotator inbox --open`,
then run this again". The Inbox row of `lem doctor` names `plannotator inbox` for the same state.
Plannotator's own help (`plannotator inbox --help`) asks an agent to start the Inbox only on the
person's word. Seen by the builder of task 3 of questions-on-plannotator.
Decided against: both fixes name a command that starts the Inbox, and the refusal gives it to the owner
