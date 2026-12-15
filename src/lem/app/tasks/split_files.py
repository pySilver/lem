"""The feature's files each part's lead reads from its own folder (`prompts/lead.md`, step 2):
the owner's directions, the scout's report and the investigation, copied by `lem task split`
into each part's folder once the part's record is published, each one the part lacks
(`docs/plans/2026-12-09-lem-proposes-the-split.md`, task 1). Not before: a task folder that
holds a file and no record is a task whose record does not read, which stops every command that
reads all the tasks (`store/task_file.py`, `published`). A run again copies into every part of
the split, so a run cut off between a publish and its copy leaves no part without them, and a
file a part has of its own stays. The split returns, and its parts' sessions open, only after
the copy.

The approved mockup that the line of the feature's `directions.md` names goes to each part beside
it, under its own name (`model/task/mockups.py`): the part's lead builds to it.

The split's own file stays in the feature's folder as `criteria.md`, with the headings of its
parts, the file the plan of the feature's end reads them from (`stages/feature.md`, "The end"):
a lead that split another file gets it there too.
"""

from typing import TYPE_CHECKING

from lem.kernel import files
from lem.model.task import mockups
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.task.parts import Part

CARRIED = ("directions.md", "scout.md", "investigation.md")
CRITERIA = "criteria.md"


def filled(own: Path, kept: dict[str, Path]) -> None:
    """Each file of `kept` into the folder `own` by its name, unless `own` has one."""
    for name, path in kept.items():
        if (own / name).exists():
            continue
        own.mkdir(parents=True, exist_ok=True)
        files.write_whole(own / name, path.read_bytes())


def copied(where: places.Workspace, feature: str, found: tuple[Part, ...]) -> None:
    """Each file of `CARRIED` the feature's folder holds, and the approved mockup its
    `directions.md` names, into the folder of each part of `found` that has none."""
    folder = places.task_folder(where.state, feature)
    names = (*CARRIED, *approved_of(folder))
    kept = {name: folder / name for name in names if (folder / name).is_file()}
    for part in found:
        filled(places.task_folder(where.state, part.slug), kept)


def approved_of(folder: Path) -> tuple[str, ...]:
    """The approved mockup that the line of the feature's `directions.md` names, under the
    same name, so that the line the part's copy of `directions.md` holds names a file of the
    part's own folder (`model/task/mockups.py`); none when it names none."""
    path = folder / mockups.DIRECTIONS
    if not path.is_file():
        return ()
    name = mockups.approved(path.read_bytes().decode("utf-8", errors="replace"))
    return () if name is None else (name,)


def stays(where: places.Workspace, feature: str, path: Path) -> None:
    """The split's file `path` as the feature's `criteria.md`, unless it is that file."""
    own = places.task_folder(where.state, feature) / CRITERIA
    if own.exists() and own.resolve() == path.resolve():
        return
    files.write_whole(own, path.read_bytes())
