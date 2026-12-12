"""The ask's file in the task's folder: `ask/ID/question.md`, with each local picture copied
into `ask/ID/media/` and named there by its absolute path (`model/asks/pictures.py`), and each
chart of a `<details>` fold moved to the top level, before its outermost fold, where the owner's
Inbox draws it (`model/asks/fold_charts.py`, criterion 11 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`). The text is stored once in that form, so
every send of the ask, by the session or by Lem's server, sends the same body under its key.

The task's folder is in the project, so the Inbox shows a picture there (`plannotator inbox
--help`: a hidden folder inside the project shows), and the copy outlives the session's own
file. A picture that is not there refuses the ask before anything is written.
"""

import shutil
from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.criteria.where import NAME
from lem.kernel import fence, files
from lem.kernel.errors import Refusal
from lem.model.asks import pictures
from lem.model.asks.fold_charts import lifted
from lem.store import places

if TYPE_CHECKING:
    from lem.records.asks import Ask

MEDIA = "media"


def sources(text: str, source: Path) -> dict[str, Path]:
    """Each local picture of `text`, the file `source`, by its path as written."""
    return {
        named: Path(pictures.resolved(named, source.parent))
        for named in pictures.named(text)
    }


def missing(text: str, source: Path) -> tuple[str, ...]:
    """A fault for each picture of `text` that is not there."""
    return tuple(
        f"the picture {named} is not there ({found})"
        for named, found in sources(text, source).items()
        if not found.is_file()
    )


def copied(found: dict[str, Path], media: Path) -> dict[str, str]:
    """Each picture copied into `media`, numbered so two of one name keep apart: the path of
    each copy, by the path the text wrote."""
    if found:
        media.mkdir()
    copies: dict[str, str] = {}
    for number, (named, path) in enumerate(found.items(), start=1):
        target = media / f"{number}-{path.name}"
        shutil.copyfile(path, target)
        copies[named] = str(target)
    return copies


def stored(text: str, source: Path, folder: Path, ask: Ask) -> str:
    """Write the ask's file once into the task's `folder`, with its pictures copied beside it
    and each chart of a fold before its outermost fold; the digest of the text as stored."""
    target = folder / ask.path
    fence.inside_test_root(target)
    target.parent.mkdir(parents=True)
    copies = copied(sources(text, source), target.parent / MEDIA)
    return files.publish(target, pictures.moved(lifted(text), copies).encode())


def stored_in(text: str, folder: Path, ask: Ask) -> str:
    """`stored`, for an ask whose text Lem made of the task's criteria: each of its pictures is
    where the task's `criteria.md` names it, in the task's `folder`; refused, with nothing
    written, when one is not there."""
    source = folder / NAME
    found = missing(text, source)
    if found:
        listed = "; ".join(found)
        raise Refusal(
            "ask-picture",
            f"the ask {ask.id} shows a criterion of {source}, and {listed}",
            f"put each picture back where {source} names it, or change the criterion so that "
            "it names none that is not there, then run the command again",
        )
    return stored(text, source, folder, ask)


def removed(folder: Path, ask: Ask) -> None:
    """Remove the stored folder of `ask` from the task's `folder`: its file and the copies of
    its pictures."""
    shutil.rmtree((folder / ask.path).parent)


def text_of(state: Path, slug: str, ask: Ask) -> str:
    """The ask's stored text, which its digest names."""
    return (places.task_folder(state, slug) / ask.path).read_text(encoding="utf-8")
