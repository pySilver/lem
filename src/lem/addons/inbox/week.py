"""The week of the owner's digest: it is due from Monday 08:00 local time until the next Monday
08:00, and it covers the tasks whose merge Lem recorded since the digest before, and the waits
past the owner's yes whose end Lem learned since then (`waited.py`).

Each digest's window runs from the moment the digest before went to the moment this one goes, so
each merge is in exactly one digest, by the moment Lem recorded it (`Merged.at`, which
`model/landing/reconcile.made` writes), and so is each wait, by the moment Lem learned its end.
A repository's first look, with no digest before it, sends nothing: it marks the newest Monday
08:00 done, at that moment (`first_of`), and the next Monday's digest covers the 7 days from it.
A server that did not run at 08:00 sends at its first look after it, up to the next Monday; a
week the server never ran in has no digest of its own, and the next digest holds its merges and
its waits.
"""

from datetime import date, datetime, timedelta

from lem.records.base import Frozen

# The digest's hour on Monday, local time (criterion 5 of the plan of 2026-12-05).
HOUR = 8
WEEK = timedelta(days=7)


class Local(Frozen, frozen=True, kw_only=True):
    """The machine of the look, by its name in the board's addresses (`Facts.host`), and the
    look's moment in the machine's local time, made from the kernel's clock by the caller."""

    host: str
    at: datetime


class Window(Frozen, frozen=True, kw_only=True):
    """The digest's Monday, and the moments after which and up to which its merges count."""

    monday: date
    after: datetime
    until: datetime


def monday_of(local: datetime) -> datetime:
    """The newest Monday 08:00 at or before `local`, in the zone of `local`."""
    day = local - timedelta(days=local.weekday())
    began = day.replace(hour=HOUR, minute=0, second=0, microsecond=0)
    return began if began <= local else began - WEEK


def first_of(local: datetime) -> Window:
    """The window that a repository's first look at `local` marks done and sends nothing of: its
    newest Monday 08:00, which starts and ends it, so the next digest's merges count from there."""
    monday = monday_of(local)
    return Window(monday=monday.date(), after=monday, until=monday)


def window_of(local: datetime, last: datetime) -> Window:
    """The window of a digest that goes at `local`, after the digest that went at `last`."""
    return Window(monday=monday_of(local).date(), after=last, until=local)


def inside(moment: datetime, window: Window) -> bool:
    """Whether a merge Lem recorded, or the end of a wait Lem learned, at `moment` is in
    `window`: after its start, up to its end."""
    return window.after < moment <= window.until
