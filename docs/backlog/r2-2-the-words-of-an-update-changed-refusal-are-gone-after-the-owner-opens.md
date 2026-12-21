---
worth: later
where: tools/board-kit/controllers/update.js:open
added: 2026-12-21
---
# r2.2 the words of an update-changed refusal are gone after the owner opens Update again

an owner confirms an offer whose plan changed since, and closes the overlay before the read that the refusal starts ends; when he opens Update again, open loads with no note, so the overlay shows the new offer with its own button and not why his update did not run; nothing installs, and the new button confirms the plan in view

Seen outside the change by review round 2 of task show-the-latest-update (2026-12-21); the base commit has it.
