"""The files of the explainer page of a pull request, in the task's folder, and whether its skill
is where Claude Code reads it: what `lem land explainer`, the landing and the board server read
alike (`model/landing/explainer.py`, `model/landing/explainer_row.py`).

Each tip's page, its picture (`explainer_picture.py`), the lines and the notes it was made from
(`explainer_kept.py`) and its end on record are in `explainer/TIP/`, so a builder of an earlier
tip writes where no message of a later tip reads; the builder's drafts are `explainer_made.py`'s.
An end that does not read is a page given up with that reason: the owner's question goes with its
`Missing:` line, never without its message.
"""

import os
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.app import skill_folder
from lem.kernel import files
from lem.model.landing import explainer
from lem.records.landing.explainer import Page

if TYPE_CHECKING:
    from lem.records.base import Moment


def named(tip: str, name: str) -> str:
    """The path of the page's file `name` of the tip `tip` in the task's folder: each tip's
    page has a folder of its own, so a builder of an earlier tip writes where no message of a
    later tip reads."""
    return f"{explainer.FOLDER}/{tip}/{name}"


def page_path(folder: Path, tip: str) -> Path:
    """The page of the tip `tip` in the task's folder `folder`."""
    return folder / named(tip, explainer.PAGE)


def page_of(folder: Path, tip: str, now: Moment) -> Page | None:
    """The builder's end for the page of `tip` in the task's folder `folder`; None while none
    is on record, and a page given up `now` when the file does not read."""
    path = named(tip, explainer.RECORD)
    try:
        body = (folder / path).read_bytes()
    except FileNotFoundError:
        return None
    except OSError as error:
        return unread(tip, path, error, now)
    try:
        return msgspec.json.decode(body, type=Page)
    except msgspec.DecodeError as error:
        return unread(tip, path, error, now)


def unread(tip: str, path: str, error: Exception, now: Moment) -> Page:
    """The page of `tip` given up `now`, as the end on record at `path` does not read."""
    why = f"its record {path} does not read ({error})"
    return Page(tip=tip, made=False, why=why, at=now)


def written(folder: Path, page: Page) -> Path:
    """Write the builder's end `page` beside its page, whole, and give its path."""
    path = folder / named(page.tip, explainer.RECORD)
    path.parent.mkdir(parents=True, exist_ok=True)
    files.write_whole(path, msgspec.json.encode(page))
    return path


def skill_found(checkout: Path) -> bool:
    """Whether the agent of the task's session, started with this process's environment, loads
    the skill `plannotator-visual-explainer` in the repository of `checkout`: Claude Code by
    `adapters/claude_skill.py`, the rule of `lem doctor`'s row, and Codex by its own inventory
    (`app/skill_folder.py`)."""
    home = Path(os.environ.get("HOME") or Path.home())
    return skill_folder.found(os.environ, home, checkout).place is not None
