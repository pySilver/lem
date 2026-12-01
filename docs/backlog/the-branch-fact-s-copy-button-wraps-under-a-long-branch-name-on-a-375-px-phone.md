---
worth: no
where: skills/lem/assets/board.css:.facts dd
added: 2026-12-01
---
# The Branch fact's copy button wraps under a long branch name on a 375 px phone

On a phone 375 px wide, the details of the task panel of check-output-holds-no-secret show the
Branch fact as `fix/check-output-holds-no-secret` on the label's line and its copy button alone on
the next line, under the name: the fact takes two lines, with an empty band beside the button. At
390 px the button stays beside the name. The value of `.facts dd` is a wrapping flex row, so a name
that fills the row pushes the button down.

Seen outside the change by the builder of task long-card-values-sit-well-2 (2026-12-01); the base commit has it.
Decided against: the name and the button both stay readable and work; only the line count changes.
