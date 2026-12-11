---
worth: later
where: src/lem/model/landing/green_proof.py:fenced
added: 2026-12-11
---
# A clean rebase after a failed run drops the fence, so the request goes green with no short read

fenced matches failed.tip only against red.inputs.tip and checked.tip, so after a failed run on X a clean rebase to X' whose checks pass gives None, the review before the failure binds again through carry.source, and nobody reads the later run's output

Seen in the change by review round 2 of task small-landing-defects-from-the-suite-designs (2026-12-11), as a should over the bar.
