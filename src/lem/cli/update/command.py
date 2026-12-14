"""`lem update`: bring each install of Lem on this Mac to the newest release, the steps the board's
Update runs and the owner's terminal runs alike
(`docs/plans/2026-12-13-board-offers-the-new-release-with-its-changelog.md`, task 2; criteria 3 to
6, 8, 11 and 12).

    lem update [--yes] [--to NUMBER] [--plan DIGEST]

It takes the one lock of the update, names its attempt on its first line of standard error
(`attempt: ID`), or names the run that holds the lock and starts nothing: the refusal
`update-runs`, with that run's record as its result. Then it asks GitHub for
Lem's releases, reads this Mac's installs, and plans the steps (`model/update/plan.py`). It prints
the notes of each newer release and the steps, asks the owner's yes (`--yes` takes it; with no one
at the terminal and no `--yes` it refuses), reads the installs again after his yes and asks again
when the plan changed, then runs the steps one at a time, says each as it ends, and stops at the
first that failed. `--to` and `--plan` name the release and the plan's digest that the board's
overlay showed: another newest release, or another plan, is the refusal `update-changed`, with no
step. With every install at the newest release it says so and runs nothing; with an app that is no
Homebrew keg it runs nothing and gives the steps by hand. Each end, a refusal and a fault too,
writes its attempt with its end into `update.json` (`app/update/record.py`).
"""

import os
from typing import TYPE_CHECKING

import click
import msgspec
from msgspec.structs import replace

from lem.app.update import record
from lem.cli.update import attempt
from lem.kernel import clock, folders, locks
from lem.kernel.envelope import Envelope, Refused
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from io import TextIOWrapper
    from pathlib import Path


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem update`: `unasked` is `--yes`."""

    unasked: bool = False
    to: str | None = None
    plan: str | None = None


def said(line: str) -> None:
    """Say a line for the owner on standard error."""
    click.echo(line, err=True)


def named(stream: TextIOWrapper, attempt_id: str) -> None:
    """Write `attempt_id` into the held lock file `stream`, or empty it with an empty id."""
    stream.seek(0)
    stream.truncate()
    stream.write(attempt_id)
    stream.flush()


def ended(home: Path, attempt_id: str, refused: Refused) -> None:
    """Write the end of the attempt `attempt_id` with its refusal into the record."""
    found = record.read(home)
    if found is None or found.attempt != attempt_id:
        return
    now = clock.now()
    record.written(home, replace(found, asks=False, ended=now, refusal=refused))


def held(call: Call, home: Path, stream: TextIOWrapper) -> Envelope:
    """The run that holds the lock: its attempt, named first; each end written."""
    now = clock.now()
    attempt_id = record.attempt_of(now)
    named(stream, attempt_id)
    run = record.Run(attempt=attempt_id, started=now, target=call.to)
    record.written(home, run)
    said(record.first_line(attempt_id))
    try:
        return attempt.attempted(
            attempt.Asked(call.to, call.plan, call.unasked), home, run
        )
    except Refusal as refusal:
        ended(
            home,
            attempt_id,
            Refused(code=refusal.code, why=refusal.why, fix=refusal.fix),
        )
        raise
    except Exception as error:
        fault = Refused(
            code="update-fault", why=str(error), fix="the owner reads lem.log"
        )
        ended(home, attempt_id, fault)
        raise
    finally:
        named(stream, "")


def run(call: Call) -> Envelope:
    """Take the lock and run the update, or name the run that holds it."""
    if not call.unasked and not os.isatty(0):
        raise Refusal(
            "update-unattended",
            "lem update asks the owner's yes, and no one answers at this terminal",
            "the owner runs lem update in a terminal, or lem update --yes",
        )
    home = folders.home_for_writing(os.environ)
    lock = home / record.LOCK
    with locks.tried(lock) as stream:
        if stream is not None:
            return held(call, home, stream)
    return another(home, record.holder(lock) or "unknown")


def another(home: Path, holder: str) -> Envelope:
    """The start that found the lock held by the attempt `holder`: its id named first, and the
    refusal `update-runs` with that run's record as its result."""
    said(record.first_line(holder))
    refused = Refused(
        code="update-runs",
        why=f"another update of Lem runs, the attempt {holder}, and this one starts nothing",
        fix="the owner waits for it to end: the board's overlay and update.json in Lem's home "
        "folder show its steps",
    )
    running = record.read(home)
    if running is None:
        return Envelope(ok=False, refusal=refused)
    outcome = msgspec.Raw(msgspec.json.encode(running))
    return Envelope(ok=False, outcome=outcome, refusal=refused)


COMMAND = click.Command(
    "update",
    params=[
        click.Option(
            ["--yes", "unasked"],
            is_flag=True,
            help="take the owner's yes with no question",
        ),
        click.Option(
            ["--to"],
            metavar="NUMBER",
            help="the release the owner confirmed; another newest release refuses",
        ),
        click.Option(
            ["--plan"],
            metavar="DIGEST",
            help="the digest of the steps the owner confirmed; another plan refuses",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Bring each install of Lem on this Mac to the newest release, after the owner's yes.",
)
