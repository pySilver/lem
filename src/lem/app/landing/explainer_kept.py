"""What a page was made from, kept beside it, and the copy of a page that stands
(`docs/plans/2026-12-12-page-stands-through-a-clean-rebase.md`, task 2).

`lem land explainer --made` keeps `explainer/TIP/lines.md`, the drafts' lines file the builder was
given (`explainer_given.py`) under a first line that names the tip and the landing's round
(`page_stands.first_line`), and `explainer/TIP/notes.md`, a copy of `notes.md` of the task's
folder, beside the page and before the end that says made: a later round on the same tip writes
the drafts' file again, and the kept copy still says what the page tells. A copy whose first line
is not the page record's tip and round is no copy (`page_stands.lines_of`).

When the page of the tip proposed before stands for the tip now (`explainer_stands.py`), the step
`explainer` copies its page and its picture under the new tip, keeps the lines and the notes now
under a first line that names the new tip and the landing's round, and writes the record last, as
a made page of the new tip in that round with the tip and the round it copies, so that the row
holds only once each file is there (`model/landing/explainer_row.py`). Lem 0.4.31 reads no kept
file, and its folder takes them with no change.
"""

from typing import TYPE_CHECKING

from lem.app.landing import (
    explainer_files,
    explainer_given,
    explainer_inputs,
    explainer_picture,
)
from lem.kernel import files
from lem.model.landing import explainer, page_stands
from lem.records.landing.explainer import Page

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.base import Moment


def lines_path(folder: Path, tip: str) -> Path:
    """The kept copy of the lines of the page of `tip` in the task's folder `folder`."""
    return folder / explainer_files.named(tip, explainer.LINES)


def notes_path(folder: Path, tip: str) -> Path:
    """The kept copy of the notes of the page of `tip` in the task's folder `folder`."""
    return folder / explainer_files.named(tip, explainer.NOTES)


def text_of(path: Path) -> str | None:
    """The text of the file `path`, None while none is there."""
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None


def own_kept(folder: Path, tip: str, now: Moment) -> bool:
    """Whether the page of `tip` has its own kept copy of its lines, under a first line that names
    its tip and its round (`explainer_repaired.py` asks it of the page an old page was first made
    from)."""
    page = explainer_files.page_of(folder, tip, now)
    kept = text_of(lines_path(folder, tip))
    if page is None or page.round is None or kept is None:
        return False
    return kept.partition("\n")[0] == page_stands.first_line(tip, page.round)


def notes_now(folder: Path) -> str | None:
    """The notes of the pull request in the task's folder `folder` now, None while none are
    there."""
    return text_of(folder / explainer_inputs.NOTES)


def kept(path: Path, text: str | None) -> None:
    """Write `text` as the file `path`, whole, or remove the file for no text, so that a copy
    of an earlier round never passes for this one."""
    if text is None:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    files.write_whole(path, text.encode("utf-8"))


def keep(folder: Path, tip: str, made_in: int, lines: str | None) -> None:
    """Keep the lines `lines` of the page of `tip` made in the landing's round `made_in` under
    their first line, and the notes now, beside the page; with no lines, neither, so the page
    stands on nothing Lem cannot show."""
    if lines is None:
        kept(lines_path(folder, tip), None)
        kept(notes_path(folder, tip), None)
        return
    head = page_stands.first_line(tip, made_in)
    kept(lines_path(folder, tip), f"{head}\n{lines}")
    kept(notes_path(folder, tip), notes_now(folder))


def kept_at_made(folder: Path, tip: str, made_in: int) -> None:
    """Keep, for `lem land explainer --made`, the drafts' lines file the builder of the page of
    `tip` was given and the notes now, for the landing's round `made_in`."""
    keep(folder, tip, made_in, text_of(explainer_given.path_of(folder, tip)))


def copied(folder: Path, old: Page, tip: str, made_in: int, now: Moment) -> Page:
    """Copy the page and the picture of the page `old` under `tip`, keep the lines Lem gives a
    page now (the drafts' lines file of `tip`, which the step wrote just before) with the notes
    now, and write the record last, as a page of `tip` made in the landing's round `made_in`
    `now`; give the record."""
    page = explainer_files.page_path(folder, tip)
    page.parent.mkdir(parents=True, exist_ok=True)
    files.write_whole(page, explainer_files.page_path(folder, old.tip).read_bytes())
    picture = explainer_picture.picture_path(folder, old.tip).read_bytes()
    files.write_whole(explainer_picture.picture_path(folder, tip), picture)
    kept_at_made(folder, tip, made_in)
    made = Page(
        tip=tip,
        made=True,
        at=now,
        round=made_in,
        copied_from=old.tip,
        copied_round=old.round,
        first_tip=old.first(),
    )
    explainer_files.written(folder, made)
    return made
