"""What `lem decisions log` says after its write: the line for the owner that a word of his asks
for (`model/decisions/marks.said`), and, for a decision taken for him (by Lem or by any level of
the ladder but his) written while a pull request is on record, why its text with the decision
waits, when the edit that runs at once failed (`app/landing/text_now.py`; decision 9 of
`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, and decision 14 of
`docs/plans/2026-12-09-second-look-opens-with-what-changed.md`: the landing's repair climbs the
ladder after the proposal)."""

from typing import TYPE_CHECKING

from lem.app.criteria import where
from lem.app.landing import text_now
from lem.model.decisions import marks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.wiring import Ports
    from lem.records.decisions import Taken
    from lem.records.record import Record

WAITS = "The pull request's newer text waits: {0}."


def said(ports: Ports, folder: Path, saved: Record, taken: Taken) -> str | None:
    """The line after the decision `taken`, saved in `saved`: the owner's line, then why the
    pull request's text waits; None when neither has one."""
    lines = [marks.said(saved, taken)]
    if taken.by != "owner":
        slug = saved.task.slug
        workspace = where.acting_of(folder, slug).workspace
        lines.extend(
            WAITS.format(why) for why in text_now.edited(workspace, slug, ports)
        )
    kept = [line for line in lines if line]
    return " ".join(kept) or None
