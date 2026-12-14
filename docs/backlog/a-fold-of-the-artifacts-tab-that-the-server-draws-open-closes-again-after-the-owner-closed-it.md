---
worth: later
where: tools/board-kit/controllers/artifacts.js
added: 2026-12-14
---
# A fold of the Artifacts tab that the server draws open closes again after the owner closed it

On the task panel's Artifacts tab, the owner closes a fold that has an id (a section of "All files", or "Working files"); later in the same page life he asks for a file inside it, and the server draws that fold open, but the controller closes it again from its memory of his close: the file opens and shows, and its mark in the list stays hidden in the closed fold.

Seen outside the change by the polish pass of task artifacts-shows-one-map (2026-12-14); Jev read it over the bar at 0.78.
