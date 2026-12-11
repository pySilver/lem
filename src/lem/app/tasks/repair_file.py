"""The file of `lem task repair`, and the body it makes from the old one: its changes applied to
the old body's JSON, so that each value no change names stays as the old body holds it; or, only
with a block and only over an old body whose JSON does not parse, the whole record it gives,
since there no value is left to keep."""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel.errors import Refusal
from lem.model.task import repair_changes, repair_places
from lem.model.task.repairs import Asked

if TYPE_CHECKING:
    from pathlib import Path

WHOLE = "repair-whole"


def asked_of(path: Path) -> Asked:
    """The repair's file; refused when it does not read."""
    try:
        return msgspec.json.decode(path.read_bytes(), type=Asked)
    except (OSError, msgspec.DecodeError) as error:
        raise repair_places.refused(f"{path} does not read: {error}") from error


def parsed(body: bytes) -> object:
    """The old body's JSON, or None when it does not parse."""
    try:
        return msgspec.json.decode(body)
    except msgspec.DecodeError:
        return None


def body_of(
    asked: Asked, old: bytes, blocked: str | None
) -> tuple[bytes, tuple[str, ...]]:
    """The repaired body and what each change did: the changes on the old body's JSON, or a
    whole record only with a block, over a body whose JSON does not parse."""
    document = parsed(old)
    if asked.record is msgspec.UNSET:
        if document is None:
            raise Refusal(
                WHOLE,
                "the old body's JSON does not parse, so no change applies to it; nothing is "
                "written",
                "give the whole record as `record` in the file, with --blocked LINE",
            )
        return repair_changes.changed(document, asked.changes)
    if blocked is None or document is not None or asked.changes:
        raise Refusal(
            WHOLE,
            "a whole record goes only with --blocked, with no changes, over an old body whose "
            "JSON does not parse; nothing is written",
            "name each change on the old body's JSON, which keeps every value it does not "
            "name",
        )
    return msgspec.json.encode(asked.record), ()
