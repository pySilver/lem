"""`lem prune`: remove what the state folder no longer needs.

    lem prune [--dry-run] [--days N]

Each task that ended with nothing new for `state.keep_days` is deleted whole, its folder and its
lines in `settled.jsonl` and `merge-line.jsonl`, unless a live step still needs it: a feature that
has not ended, a task that waits for it, a dropped task that waits for it and that its breaker can
still resume, the red base it repairs, a resumed task that goes on from it, or a worktree git
still lists. A task that ended sooner, whose cleanup ran and whose folder had no activity for an
hour, keeps only the files a later step of Lem reads (`app/retention/`). The old folders of the
experts, the panels, the naps and the cast's copies go (`store/retention/`). Panels of tasks that
have not ended stay. A dry run removes nothing and says what would go; with `--days N` it says
what would go if the number were N. A removal that failed is a refusal that names it: the next
run finishes it.
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app import retention_days
from lem.app.retention import run as retention
from lem.cli import place
from lem.kernel import clock
from lem.kernel.envelope import Envelope
from lem.kernel.errors import Refusal
from lem.store import places
from lem.store.retention.said import failed_line, said

if TYPE_CHECKING:
    from lem.store.retention.answer import Pruned


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem prune`."""

    dry_run: bool = False
    days: int | None = None


def run(call: Call) -> Envelope:
    """Remove what the state folder no longer needs, or say what would go."""
    where = places.workspace(place.folder())
    keep, source = retention_days.kept(where.checkout, call.days, dry=call.dry_run)
    now = clock.now()
    pruned = retention.pruned(where.state, keep, source, now, dry=call.dry_run)
    if pruned.failed:
        raise refusal(pruned)
    return enveloped(pruned)


def enveloped(pruned: Pruned) -> Envelope:
    """The envelope of a run: what it did, and the owner's line."""
    encoded = msgspec.Raw(msgspec.json.encode(pruned))
    return Envelope(ok=True, outcome=encoded, say=said(pruned))


def refusal(pruned: Pruned) -> Refusal:
    """A run whose removals failed: what it did, and each removal that failed."""
    failed = "; ".join(map(failed_line, pruned.failed))
    return Refusal(
        "prune-failed",
        f"{said(pruned)}, and these removals failed: {failed}",
        "the owner fixes what the errors name; the next lem prune finishes the rest",
    )


COMMAND = click.Command(
    "prune",
    params=[
        click.Option(
            ["--dry-run"], is_flag=True, help="remove nothing: say what would go"
        ),
        click.Option(
            ["--days"],
            type=click.INT,
            help="with --dry-run: what would go if state.keep_days were N",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Remove what the state folder no longer needs.",
)
