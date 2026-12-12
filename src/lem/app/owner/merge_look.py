"""The current merge authority for the board's pages and server duties."""

import os
from typing import TYPE_CHECKING

from lem.app.owner import merge_bases, read_order
from lem.kernel import paths
from lem.model.owner import due
from lem.model.owner.looks import Look, MergeBasis
from lem.settings import views_kept
from lem.settings.board import for_views

if TYPE_CHECKING:
    from lem.app.sessions.here import Here
    from lem.records.record import Record
    from lem.settings.load import Loaded
    from lem.settings.team import Branch


UNKNOWN = MergeBasis()


def bases_of(here: Here, records: tuple[Record, ...]) -> merge_bases.Bases:
    """Read the settings and the current base for this look at the approved tasks."""
    if not any(record.task.status == "open" for record in records):
        return merge_bases.Bases()
    found = loaded_of(here)
    return merge_bases.gathered(
        here, found.settings.branch, records, own_land=found.own_land
    )


def branch_of(here: Here) -> Branch:
    """The board's branch settings, with peer settings left to their reader, read now: the
    server's merge reads them for its act (`board/duties/merge_run.py`)."""
    home = here.home or paths.home(os.environ)
    return for_views(here.where.checkout, home, os.environ).settings.branch


def loaded_of(here: Here) -> Loaded:
    """The board's settings, with peer settings left to their reader, kept while every input
    of their load stays (`settings/views_kept.py`)."""
    home = here.home or paths.home(os.environ)
    return views_kept.loaded(here.where.checkout, home, os.environ)


def look(record: Record, basis: MergeBasis) -> Look:
    """The facts that settle who merges, including events within one second."""
    return Look(
        record=record,
        basis=basis,
        read_after_refusal=read_order.after_refusal(record, basis.tree),
    )


def server_merges(record: Record, basis: MergeBasis) -> bool:
    """Whether the current merge belongs to the board server, by the rule of who takes a due
    step (`model/owner/due.py`)."""
    return due.server_merges(look(record, basis))
