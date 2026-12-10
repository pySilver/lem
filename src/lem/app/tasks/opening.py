"""The first record of a task, from the words of `lem task open`: its ask, its ticket, its
backlog item, its night, its queue, the feature it is a part of, the dropped task it goes on
from, and its way, with the owner or without him from its open (`--auto` or `--night`), which
the open writes once (`Task.autonomous`, with `mode` `alone` beside it)."""

import datetime as dt
from typing import TYPE_CHECKING

from lem.app.tasks import named_item
from lem.app.tasks import pictures as given
from lem.kernel import errors, release
from lem.model.task import tickets
from lem.records import tickets as ticket_records
from lem.records.base import Frozen, Moment
from lem.records.journal.task import OwnerAct, StateNoted
from lem.records.record import Record
from lem.records.task import Task

if TYPE_CHECKING:
    from lem.store.places import Workspace


class Asked(Frozen, frozen=True, kw_only=True):
    """What `lem task open` was given; `pictures` is the line that names the files of `images`
    (`app/tasks/pictures.py`), which the open writes."""

    slug: str
    ask: str
    ticket: str | None = None
    ticket_repo: str | None = None
    branch: str | None = None
    night: str | None = None
    after: tuple[str, ...] = ()
    plan_only: bool = False
    auto: bool = False
    backlog_item: str | None = None
    origin: str | None = None
    part_of: str | None = None
    owner_act: OwnerAct | None = None
    images: tuple[str, ...] = ()
    pictures: tuple[given.Picture, ...] = ()


def ticket_of(
    asked: Asked, kind: ticket_records.Tracker | None
) -> ticket_records.Ticket | None:
    """The task's ticket in its one form, or None; `--ticket-repo` goes with `--ticket`."""
    if asked.ticket is None:
        if asked.ticket_repo is not None:
            raise errors.Refusal(
                "ticket-repo",
                "--ticket-repo is the repository of the issue the task came from",
                "give it with --ticket, or leave it out",
            )
        return None
    named = tickets.ticket_id(kind, asked.ticket)
    if kind is None:
        return None
    repo = tickets.repository(kind, asked.ticket_repo)
    return ticket_records.Ticket(tracker=kind, id=named, repo=repo)


def night_of(asked: Asked) -> dt.date | None:
    """The night that opens the task, or None."""
    if asked.night is None:
        return None
    try:
        return dt.date.fromisoformat(asked.night)
    except ValueError:
        raise errors.Refusal(
            "night",
            f"--night is the night's date, YYYY-MM-DD, not {asked.night!r}",
            "give the night's date, as 2026-11-25",
        ) from None


def autonomous_of(asked: Asked) -> bool:
    """Whether the task runs without the owner from its open: the key `--auto` or a night's
    open; refused with `--plan-only`, whose stop at the plan waits for him."""
    auto = asked.auto or asked.night is not None
    if auto and asked.plan_only:
        use = "--auto" if asked.night is None else f"--night {asked.night}"
        raise errors.Refusal(
            "auto-plan-only",
            f"{use} runs the task without the owner to its pull request, and --plan-only "
            "stops it after its plan for the owner to read",
            f"give {use} without --plan-only for a task that runs without the owner, "
            "or only --plan-only for one that stops at its plan",
        )
    return auto


def words_of(asked: Asked) -> str:
    """The owner's words, as given, and the line that names his pictures (`pictures.line`) on a
    line of its own; refused when the words are empty."""
    words = asked.ask.strip()
    if not words:
        raise errors.Refusal(
            "ask",
            "--ask is the owner's words for this task, and they are empty",
            "give his words as he typed them",
        )
    return f"{words}\n{given.line(asked.pictures)}" if asked.pictures else words


def fresh(
    workspace: Workspace, asked: Asked, kind: ticket_records.Tracker | None, now: Moment
) -> Record:
    """The first record of the task `asked` names."""
    night = night_of(asked)
    auto = autonomous_of(asked)
    status = "queued" if asked.after else "shaping"
    task = Task(
        slug=asked.slug,
        ask=words_of(asked),
        opened=now,
        status=status,
        since=now,
        branch=asked.branch,
        backlog_item=named_item.item_of(workspace, asked),
        resumed_from=asked.origin,
        ticket=ticket_of(asked, kind),
        night=night,
        plan_only=asked.plan_only,
        after=asked.after,
        part_of=asked.part_of,
        mode="alone" if auto else "with-owner",
        mode_since=now if auto else None,
        autonomous=auto,
    )
    return Record(
        release=release.running(), task=task, journal=opened_lines(asked, task)
    )


def opened_lines(asked: Asked, task: Task) -> tuple[StateNoted | OwnerAct, ...]:
    """The first lines of the task's journal: that it is open, and the owner's act that opened
    it, when one did."""
    entry = StateNoted(at=task.opened, status=task.status, line="the task is open")
    return (entry,) if asked.owner_act is None else (entry, asked.owner_act)
