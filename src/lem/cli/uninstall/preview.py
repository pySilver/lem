"""The list `lem uninstall` shows before its one question: what goes, what stays, and what is
left for the owner.

It names each of the owner's settings files in Lem's home folder, `settings.toml` and
`machine.toml`, when it is there. A plain file goes with the folder. A link goes too, and only the
link: `shutil.rmtree` unlinks a link and does not follow it. The file a link points to, found as
Lem's whole writes find it (`os.path.realpath` with `ALLOW_MISSING`), stays when it lies outside
every folder the run removes; inside one of them, the list says it goes with that folder, and
inside the `.lem/state/` or `.lem/worktrees/` of a repository with no open task, that it stays
with `yes` and goes with `all`.
"""

import os
from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters.claude_plugin import PLUGIN
from lem.cli.uninstall.claude import MARKET
from lem.settings.places import HOME, MACHINE

if TYPE_CHECKING:
    from collections.abc import Iterator

    from lem.cli.uninstall.claude import Kept
    from lem.cli.uninstall.found import Found
    from lem.cli.uninstall.repos import Repo

HOME_FOLDER = "Lem's home folder"
PAGES_FOLDER = "Lem's folder of temporary pages"


def lines(found: Found) -> Iterator[str]:
    """The list, one line for each thing."""
    yield "Lem stops the board server of this computer, and closes its tailnet door if open."
    yield from claude_lines(found)
    both = " and ".join(found.rules)
    for path in found.holders:
        yield f"Lem removes {both} from {path}."
    for repo in found.repos:
        yield from repository(repo)
    for job in found.jobs or ():
        yield f"The owner deletes the cronn job {job.command!r} from {found.jobs_file}."
    yield f"Lem removes {HOME_FOLDER} {found.home} and {PAGES_FOLDER} {found.pages}."
    yield from owners_files(found)
    yield "The other files of each .lem/ stay: they are the team's files in git."


def claude_lines(found: Found) -> Iterator[str]:
    """The plugin and the marketplace of each scope: what goes, and what stays."""
    for scope in found.plugins:
        yield f"Lem removes the plugin {PLUGIN} from the {scope.name} scope of {scope.folder}."
    for scope in found.markets:
        yield f"Lem removes the marketplace {MARKET} from the {scope.name} scope of {scope.folder}."
    for kept in found.kept:
        yield staying(kept)


def staying(kept: Kept) -> str:
    """The line of a scope's items that stay: why, and the lines that remove them."""
    verb, them = ("stay", "them") if kept.both else ("stays", "it")
    scope = kept.scope
    runs = ", then ".join(kept.calls)
    named = kept.said.capitalize()
    return (
        f"{named} of {scope.said} {verb}, since {kept.why}. "
        f"To remove {them}, the owner runs {runs} in {scope.folder}."
    )


def owners_files(found: Found) -> Iterator[str]:
    """A line for each of the owner's settings files in Lem's home folder that is there."""
    for name in (HOME, MACHINE):
        path = found.home / name
        if path.is_symlink():
            yield linked(path, found)
        elif path.exists():
            yield f"Lem deletes the owner's settings file {path} with {HOME_FOLDER}."


def linked(path: Path, found: Found) -> str:
    """The line of a settings file that is a link: the link goes, and what of its target."""
    start = f"Lem removes the link {path} with {HOME_FOLDER}"
    try:
        target = Path(os.path.realpath(path, strict=os.path.ALLOW_MISSING))
    except OSError:
        return f"{start}; it leads to no file, since its links go round in a loop."
    if not target.exists():
        return f"{start}; the file it points to, {target}, is not there."
    for folder, named in ((found.home, HOME_FOLDER), (found.pages, PAGES_FOLDER)):
        if inside(target, folder):
            return (
                f"{start}, and the owner's file it points to, {target}, goes with "
                f"{named} too."
            )
    place = repository_place(target, found)
    if place is not None:
        return (
            f"{start}; the file it points to, {target}, stays with yes, and goes "
            f"with all, with {place}."
        )
    return f"{start}, and only the link: the file it points to, {target}, stays."


def repository_place(target: Path, found: Found) -> Path | None:
    """The `.lem/state/` or `.lem/worktrees/` that holds `target` and that `all` removes: one of
    a repository with no open task."""
    for repo in found.repos:
        places = () if repo.open else (repo.state, repo.worktrees)
        held = next((one for one in places if inside(target, one)), None)
        if held is not None:
            return held
    return None


def inside(target: Path, folder: Path) -> bool:
    """Whether `target`, a resolved path, lies in `folder` as its removal finds it."""
    return target.is_relative_to(os.path.realpath(folder))


def repository(repo: Repo) -> Iterator[str]:
    """The lines of one repository."""
    for slug in repo.open:
        yield f"The open task {slug} keeps its worktree, its branch and {repo.state}."
    if repo.state.exists() or repo.worktrees.exists():
        yield (
            f"With 'all', Lem removes {repo.state} and the worktrees of {repo.worktrees} "
            "of the tasks that ended, by git worktree remove."
        )
    for branch in repo.branches:
        yield f"The branch {branch} of {repo.root} stays."
