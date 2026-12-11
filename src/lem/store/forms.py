"""Whether this Lem may write a task's record of a form and a release: a record of a newer form,
or of a task begun on a newer release, holds what this release does not know, and its write
would drop it. The write of a record (`tasks.writable`) and the repair of one that does not read
(`app/tasks/repair_reads.py`) refuse it alike."""

from lem.kernel import release
from lem.kernel.errors import Refusal
from lem.records.record import SCHEMA

UPDATE = "the owner updates Lem, then runs the command again"


def refusal(slug: str, schema: int, began: str, running: str) -> Refusal | None:
    """Why this Lem, of release `running`, may not write a record of `slug` of form `schema`
    whose task began on `began`; None when it may."""
    if schema != SCHEMA:
        return Refusal(
            "record-form",
            f"the record of {slug} is of form {schema}, and this Lem writes form {SCHEMA}",
            UPDATE,
        )
    if release.newer(began, running):
        return Refusal(
            "newer-release",
            f"{slug} began on Lem {began}, which is newer than this Lem, {running}",
            UPDATE,
        )
    return None
