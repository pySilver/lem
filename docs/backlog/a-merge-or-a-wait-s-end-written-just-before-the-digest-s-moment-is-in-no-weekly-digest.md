---
worth: no
where: src/lem/addons/inbox/digest.py:due
added: 2026-12-05
---
# A merge or a wait's end written just before the digest's moment is in no weekly digest

The board server's look takes its moment first (`week.Local.at`, Monday 08:00:00.000 local), and
the digest's window ends at that moment (`week.window_of`: `until = local`). Then `due` reads the
task records (`records_of`). A merge that `model/landing/reconcile.made` records with `Merged.at`
of 07:59:59.990, or the end of a wait past the owner's yes that `lem ask took` writes at that
moment (`Answer.at`, `Question.withdrawn`), but whose record write lands after `records_of` read
the records, is not in this digest. The next digest's window starts after 08:00:00.000
(`week.inside`: `window.after < moment`), so it is not in that one either: the merge's line, or
the wait in the line "N tasks waited on a question of yours after your yes", is in no digest.

Decided against: the gap is the milliseconds between the look's moment and its read of the
records, once a week, and the digest only informs the owner; nothing has shown it.
