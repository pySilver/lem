"""Copy a starting cast, and make a scratch folder for each panel."""

import shutil
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from lem.addons.cast import project, refs, source
from lem.kernel.errors import Refusal
from lem.kernel.paths import root
from lem.store import sessions
from lem.store.guard import writable
from lem.store.places import STATE, checkout_of, task_folder
from lem.store.task_file import RECORD


def init(folder: Path) -> dict[str, str]:
    """Copy the built-in templates for the owner to edit."""
    git, state = project.project(folder)
    target = git.path / source.CAST
    if occupied(target):
        raise Refusal(
            "cast-exists",
            f"the owner's cast path {target} is in use",
            "the owner edits it there",
        )
    if project.cast_at(git, state, refs.refs(git)) is not None:
        raise Refusal(
            "cast-exists",
            "the default branch has the owner's cast",
            "the owner uses that cast",
        )
    shipped = root() / "skills" / "lem-panel" / "cast"
    if not source.paths_of(shipped):
        raise Refusal(
            "cast-missing", "Lem has no cast templates", "the owner installs Lem again"
        )
    copy_cast(shipped, target)
    return {"dir": str(target), "source": str(shipped)}


def copy_cast(shipped: Path, target: Path) -> None:
    """Publish the whole cast after the copy is ready."""
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent, prefix=".cast-") as temporary:
        ready = Path(temporary) / "cast"
        shutil.copytree(shipped, ready)
        try:
            ready.rename(target)
        except OSError as error:
            if not occupied(target):
                raise
            raise Refusal(
                "cast-exists",
                f"the owner's cast path {target} is in use",
                "edit it there",
            ) from error


def occupied(target: Path) -> bool:
    """A file or a nonempty directory already belongs to the owner."""
    if target.is_dir():
        return next(target.iterdir(), None) is not None
    return target.exists()


def run_dir(folder: Path, slug: str) -> str:
    """Make the dated directory of a panel in the main checkout's untracked state, and
    `NAME-2`, `NAME-3` and on for each further panel that day: `tasks/SLUG/panels/DAY` for a
    task with a record, whose folder its own agents may edit, and `panels/DAY-SLUG` for a slug
    of no task, since a task folder with no record stops every read of all tasks."""
    state = checkout_of(folder) / STATE
    panels, name = place(state, slug)
    writable(state)
    panels.mkdir(parents=True, exist_ok=True)
    target = panels / name
    count = 1
    while True:
        try:
            target.mkdir()
        except FileExistsError:
            count += 1
            target = panels / f"{name}-{count}"
        else:
            return str(target)


def place(state: Path, slug: str) -> tuple[Path, str]:
    """The folder that holds today's panels of `slug` in `state`, and the first panel's name."""
    task = task_folder(state, slug)
    day = datetime.now().astimezone().date()
    if (task / RECORD).is_file():
        return task / "panels", str(day)
    return state / "panels", f"{day}-{slug}"


def family(folder: Path, slug: str) -> tuple[str, str | None]:
    """The agent the task's session runs on now, and its seat: those of the task's newest
    session line, which its session-start hook wrote; Claude Code and no seat for a task with
    no line, or a line of the release before. A read on the session's own family (the criteria
    read of `lem-panel`) runs on it, never on the settings' seat, which may have changed since
    the session started."""
    state = checkout_of(folder) / STATE
    lines = sessions.read(task_folder(state, slug))
    if not lines:
        return "claude", None
    newest = lines[-1]
    return newest.agent, newest.seat
