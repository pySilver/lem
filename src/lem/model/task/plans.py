"""The name of a task's plan file, and the plan a task has (`plans.py` on `main`).

`[paths] plan_file` is a pattern of the tokens `YYYY`, `MM` and `DD`, the day the plan was
written, and `<slug>`, the task's. A task resumed from another works on a branch cut from the old
one's tip, so its plan is the old task's file until its lead writes one of its own name. A
feature in parts names its end's plan apart (`end_of`): the plan of the whole that a plan-only
feature took into its split stays on `feature/NAME` as the parts' map, and is never the end's.

The prune deletes an ended task whole after `state.keep_days`, and a new task may then take its
slug, while the gone task's plan stays on the base under that slug's name. So a plan counts for a
task only when the day its name holds is not before the day the task opened (`counts`): a gone
task's plan is at least `state.keep_days` older than a new task of its slug. A line of resumes
ends at a task that no record holds now, or before a record of its slug that opened after the
task that names it, a newer task of a freed slug (`walked`); its plan then comes only with the
branch it goes on from.
"""

import re
from datetime import UTC, date
from types import MappingProxyType
from typing import TYPE_CHECKING, NamedTuple

from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Iterator
    from datetime import datetime

    from lem.records.record import Record

SLUG = "<slug>"
TOKENS = MappingProxyType(
    {
        "YYYY": r"(?P<Y>\d{4})",
        "MM": r"(?P<M>\d{2})",
        "DD": r"(?P<D>\d{2})",
        SLUG: r"(?P<slug>[a-z0-9]+(?:-[a-z0-9]+)*)",
    }
)
TOKEN = re.compile(r"YYYY|MM|DD|<slug>")
DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
DAY_KEYS = ("Y", "M", "D")
# What the end of a feature adds to the feature's slug in the name of its plan: a slug never
# holds two hyphens in a row, so no task's own plan takes that name.
END = "--end"

type Slugs = tuple[str, ...]
# A slug of a task's line, with the day its task opened, or None for the line's end that no
# record holds now, whose plan any day's name may be.
type Link = tuple[str, date | None]
# What `walked` gives: a link, or None where the line ends at a task that no record holds now.
type Step = Link | None


def regex(pattern: str, slug: str | None) -> re.Pattern[str]:
    """The names a pattern gives the plan of `slug` on any day, or of any task with None."""
    parts: list[str] = []
    at = 0
    for found in TOKEN.finditer(pattern):
        parts.append(re.escape(pattern[at : found.start()]))
        parts.append(token_form(found.group(), slug))
        at = found.end()
    parts.append(re.escape(pattern[at:]))
    return re.compile("".join(parts))


def token_form(token: str, slug: str | None) -> str:
    """What a token of the pattern stands for: the slug named, or any of its kind."""
    if token == SLUG and slug:
        return re.escape(slug)
    return TOKENS[token]


def name(pattern: str, slug: str, day: date) -> str:
    """The name the plan of `slug` takes when it is written on `day`."""
    year, month, of_month = day.isoformat().split("-")
    named = pattern.replace(SLUG, slug).replace("YYYY", year)
    return named.replace("MM", month).replace("DD", of_month)


def end_of(slug: str) -> str:
    """What stands for `<slug>` in the name of the plan of the end of the feature `slug`."""
    return f"{slug}{END}"


def newest(names: Iterable[str], pattern: str, line: Iterable[Link]) -> str | None:
    """Of `names`, the plan of the first slug of `line` that has one that counts for its task
    (`counts`), the newest day's of several; None when none has."""
    listed = tuple(names)
    for slug, since in line:
        form = regex(pattern, slug)
        matches = [
            found
            for found in map(form.fullmatch, listed)
            if found is not None and counts(found, since)
        ]
        if matches:
            return max(matches, key=placed).string
    return None


def latest(names: Iterable[str], pattern: str) -> str | None:
    """Of `names`, the newest day's plan of any task; None when none is a plan's name."""
    form = regex(pattern, None)
    matches = [found for found in map(form.fullmatch, names) if found is not None]
    return max(matches, key=placed).string if matches else None


def named_day(found: re.Match[str]) -> date | None:
    """The day a plan's name holds; None when the pattern names no whole day, or the name
    holds no day of the calendar."""
    day = found.groupdict()
    parts = [day.get(key) or "" for key in DAY_KEYS]
    if not all(parts):
        return None
    try:
        return date.fromisoformat("-".join(parts))
    except ValueError:
        return None


def counts(found: re.Match[str], since: date | None) -> bool:
    """Whether a plan's name counts for a task that opened on the day `since`: its day is not
    before that day. A name with no day, and any name for a task of no known day, counts."""
    day = named_day(found)
    return since is None or day is None or day >= since


def opened_day(opened: datetime) -> date:
    """The day a task opened, in UTC, as a plan's name holds the day it was written
    (`kernel/clock.py`)."""
    return opened.astimezone(UTC).date()


def walked(
    slugs: Iterable[str], opened_of: Callable[[str], datetime | None]
) -> Iterator[Step]:
    """The line of `slugs`, the nearest first, each with the day its task opened, as
    `opened_of` gives the moment of the record that holds a slug now. A slug that no record
    holds is the line's end: it comes with no day, then None. A record that opened after the
    task before it in the line is a newer task of a freed slug, no task of the line: None comes
    in its place, and the line ends there."""
    before: datetime | None = None
    for slug in slugs:
        moment = opened_of(slug)
        if moment is None:
            yield slug, None
            yield None
            return
        if before is not None and moment > before:
            yield None
            return
        yield slug, opened_day(moment)
        before = moment


class Search(NamedTuple):
    """What a search of a task's line found: its plan, or None, and whether the line ended at a
    task that no record holds now before a plan was found."""

    plan: str | None
    gone: bool


def searched(names: Iterable[str], pattern: str, steps: Iterable[Step]) -> Search:
    """The plan of the first task of the line `steps` (`walked`) that has one that counts for
    it, read one step at a time, so that a search that finds a plan reads no older task; with
    none, whether the line ended at a task that no record holds now, whose plan may come only
    with the branch the line goes on from."""
    listed = tuple(names)
    for step in steps:
        if step is None:
            return Search(plan=None, gone=True)
        found = newest(listed, pattern, (step,))
        if found is not None:
            return Search(plan=found, gone=False)
    return Search(plan=None, gone=False)


def placed(found: re.Match[str]) -> tuple[str, ...]:
    """A plan's place among a task's plans: its day, then its name."""
    day = found.groupdict()
    parts = [day.get(key) or "" for key in DAY_KEYS]
    return (*parts, found.string)


def chain(slug: str, every: tuple[Record, ...]) -> Slugs:
    """The task `slug`, then the tasks it was resumed from, the nearest first."""
    came_from = {record.task.slug: record.task.resumed_from for record in every}
    found = [slug]
    here = came_from.get(slug)
    while here is not None and here not in found:
        found.append(here)
        here = came_from.get(here)
    return tuple(found)


def day_of(given: str | None, today: date) -> date:
    """The day a plan is written: `given` as YYYY-MM-DD, else today."""
    if given is None:
        return today
    try:
        return date.fromisoformat(given if DAY.fullmatch(given) else "")
    except ValueError as error:
        raise Refusal(
            "date",
            f"--date {given!r} is not a day as YYYY-MM-DD",
            "give the day as 2026-11-25, or leave --date out for today",
        ) from error
