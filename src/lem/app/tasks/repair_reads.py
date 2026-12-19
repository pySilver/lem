"""What `lem task repair` reads and checks under the task's lock, before it writes anything: the
old body, which must not read; what its start shows of its form, release and revision, which
this Lem must be able to write and whose release and revision the repair's file must name; and
the repaired record, which must read as a record of this release with the old body's task,
release, revision and form. Each refusal writes nothing."""

from typing import TYPE_CHECKING, NamedTuple

import msgspec

from lem.app.tasks import repair_file
from lem.kernel import release
from lem.kernel.errors import Refusal
from lem.records.record import Record
from lem.store import forms, places, task_file, tasks, unread

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.task.repairs import Asked

OTHER = "repair-other"


class Prepared(NamedTuple):
    """A repair that may be written: the record's path, the old body, what its start shows,
    the repaired record, and what each change did."""

    path: Path
    body: bytes
    shown: unread.Identity
    record: Record
    said: tuple[str, ...]


def old_body(state: Path, slug: str) -> tuple[Path, bytes]:
    """The path and the body of the record of `slug`; refused when it reads, or when the
    task has none."""
    path = places.task_folder(state, slug) / tasks.RECORD
    if not path.is_file():
        tasks.read(state, slug)
    body = path.read_bytes()
    try:
        task_file.read(path, body)
    except unread.Unread:
        return path, body
    raise Refusal(
        "record-reads",
        f"the record of {slug} reads: nothing is repaired or written",
        f"lem task show {slug} says where it stands",
    )


def shown_of(path: Path, body: bytes, asked: Asked) -> unread.Identity:
    """What the old body shows of its form, release and revision; refused when it does not
    show them, when this Lem may not write that form or release, or when the file names
    another task, release or revision."""
    shown = unread.identity(body)
    if shown is None:
        raise Refusal(
            "record-lost",
            f"{path} does not show the form, the release and the revision of its record at "
            "its start, so Lem cannot tell what it repairs; nothing is written",
            "the task's session marks itself waiting and says it to the owner in one line: "
            f"he restores {path} from a copy, or helps in the session",
        )
    slug = path.parent.name
    refusal = forms.refusal(slug, shown.schema, shown.release, release.running())
    if refusal is not None:
        raise refusal
    same(slug, shown, (asked.task, asked.release, asked.revision, shown.schema))
    return shown


def same(slug: str, shown: unread.Identity, named: tuple[str, str, int, int]) -> None:
    """Refuse a task, release, revision and form `named` that are not the old body's: a repair
    that lowers the form would let the release before write the record and drop its keys."""
    if named == (slug, shown.release, shown.revision, shown.schema):
        return
    raise Refusal(
        OTHER,
        f"the repair names {named[0]} of Lem {named[1]} at revision {named[2]} of form "
        f"{named[3]}, and the old body is {slug} of Lem {shown.release} at revision "
        f"{shown.revision} of form {shown.schema}; nothing is written",
        "name the task, the release and the revision of the old body, and keep them and its "
        "form",
    )


def checked(path: Path, body: bytes, shown: unread.Identity) -> Record:
    """The repaired record as the read of `path` gives it; refused when it does not read as a
    record of this release, or names another task, release, revision or form."""
    slug = path.parent.name
    try:
        record = msgspec.json.decode(body, type=Record)
    except msgspec.DecodeError as error:
        raise Refusal(
            "repair-unread",
            f"the repaired record of {slug} does not read: {error}; nothing is written",
            "change each value this Lem does not read, and run the repair again",
        ) from error
    same(
        slug, shown, (record.task.slug, record.release, record.revision, record.schema)
    )
    return task_file.read(path, body)


def prepared(state: Path, slug: str, asked: Asked, blocked: str | None) -> Prepared:
    """Read and check all a repair needs, under the task's lock."""
    path, body = old_body(state, slug)
    shown = shown_of(path, body, asked)
    fresh, said = repair_file.body_of(asked, body, blocked)
    return Prepared(
        path=path, body=body, shown=shown, record=checked(path, fresh, shown), said=said
    )
