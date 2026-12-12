"""His looks at a task's merge page, in the task's folder (`model/landing/last_look.py`); his last
look for the page of a new tip is `explainer_since.py`'s.

A look is `explainer/looks/AT/look.json`, beside `explainer.html`, the copy of the page he got.
The copy is written first and the record last, by a new name that only one writer takes, so a look
on record always has its page, and no look is ever written again. A later round that makes the page
of the same tip rewrites `explainer/TIP/`, never a look.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel import files
from lem.model.landing import explainer, last_look
from lem.records.landing.explainer import Look

if TYPE_CHECKING:
    from pathlib import Path


def looks_folder(folder: Path) -> Path:
    """The folder of the looks in the task's folder `folder`."""
    return folder / explainer.FOLDER / last_look.LOOKS


def kept(folder: Path) -> tuple[last_look.Kept, ...]:
    """Each look on record in the task's folder `folder`, by the name of its folder."""
    looks = looks_folder(folder)
    if not looks.is_dir():
        return ()
    found = (
        (one.name, one / last_look.LOOK)
        for one in sorted(looks.iterdir())
        if (one / last_look.LOOK).is_file()
    )
    return tuple(
        last_look.Kept(
            name=name, look=msgspec.json.decode(path.read_bytes(), type=Look)
        )
        for name, path in found
    )


def one(folder: Path, name: str) -> Look | None:
    """The look whose folder is `name` in the task's folder `folder`; None when no such look is
    on record, or its record does not read."""
    record = looks_folder(folder) / name / last_look.LOOK
    try:
        return msgspec.json.decode(record.read_bytes(), type=Look)
    except OSError, msgspec.DecodeError:
        return None


def written(folder: Path, look: Look, page: Path) -> Path | None:
    """Write the look `look` in the task's folder `folder`, with a copy of the page `page` he
    got beside it, and give the record's path; None when a look of that moment is on record."""
    place = looks_folder(folder) / last_look.name_of(look.at)
    record = place / last_look.LOOK
    if record.exists():
        return None
    place.mkdir(parents=True, exist_ok=True)
    files.write_whole(place / explainer.PAGE, page.read_bytes())
    if not files.write_new(record, msgspec.json.encode(look)):
        return None
    return record
