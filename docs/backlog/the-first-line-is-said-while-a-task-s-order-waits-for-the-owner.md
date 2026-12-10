---
worth: no
where: src/lem/app/sessions/first_line.py:ended
added: 2026-12-10
---

# The first line is said while a task's order waits for the owner

A task that runs with the owner, asked as "fix the login, after export-notes lands", is read with
`lem task read gift-note --type fix --why "..." --track small --order "after export-notes lands"`
and no `--after`, since no task of Lem is named export-notes. That read writes the shape and the
hold `owner: order` in one write. The session where the owner typed `/lem new` waits with
`lem session wait --first-line`, and `ended` returns the line `gift-note · fix: "fix the login".
Fast track: ...` because the shape is there and the task is not a night's. The branch of
`ended_why` that says the task "waits for the owner's order" runs only when the shape is None, so
a read never reaches it, and the module's docstring says that the wait ends with no line when the
order waits for the owner. The line says nothing of the wait, while the task's own session asks
him the order.

Decided against: the task's own session asks the order question at once, so the owner meets it;
only a reader of the code meets the dead branch and the docstring.
