---
worth: yes
where: skills/lem/prompts/writing.md:In the acceptance criteria
added: 2026-12-03
---
# The outcome story has no failure path

A task adds an expiry date to a guest link. Its `## Outcome` tells the owner what he will see Today
and After: he picks seven days, the link shows the date. Nothing in the interview or in
`prompts/writing.md` asks what he sees when it fails: a date in the past, an empty field, a lost
connection. So no criterion holds that path, no test proves it, and the grilling and the review find a
missing failure case only by chance. The one failure rule of `prompts/writing.md` ("A failure too")
is about the picture of a bug, not about how a new feature fails.

What a reader could get wrong: this is not a rule to list every error. It is one step for the failure
a person can see, where the change has one.

The fix: when a change has a way to fail that a person sees, its outcome story gets one failure step
(what goes wrong, what the person sees, what he does next), and one criterion holds it, with its
example. A change with no such path (a rename, a text, an internal refactor) gets nothing. Three
templates ask for the same thing: the "Failure" line of a journey in Plannotator's PRD template, the
"Edge case" of a journey in BMAD's PRD template, and the "Failure and recovery" part of Plannotator's
technical specification template.

Surfaced in the maintaining session's review of Plannotator's and BMAD's templates on 2026-12-03,
on the owner's yes.
