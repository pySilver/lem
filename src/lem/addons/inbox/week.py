"""The week of the owner's digest: it is due from Monday 08:00 local time until the next Monday
08:00, and it covers the tasks whose merge Lem recorded since the digest before.

Each digest's window runs from the moment the digest before went (7 days before its Monday 08:00
for the first one) to the moment this one goes, so each merge is in exactly one digest, by the
moment Lem recorded it (`Merged.at`, which `model/landing/reconcile.made` writes). A server that did
not run at 08:00 sends at its first look after it, up to the next Monday; a week the server never
ran in has no digest of its own, and the next digest holds its merges.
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


def window_of(local: datetime, last: datetime | None) -> Window:
    """The window of a digest that goes at `local`, after the digest that went at `last` (none
    for the first one)."""
    monday = monday_of(local)
    after = monday - WEEK if last is None else last
    return Window(monday=monday.date(), after=after, until=local)


def inside(moment: datetime, window: Window) -> bool:
    """Whether a merge Lem recorded at `moment` is in `window`: after its start, up to its end."""
    return window.after < moment <= window.until
