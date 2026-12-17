"""`lem probe remove`: each probe of a task goes, or the one named, only when the check
finds it idle, through git and never by a removal of its folder.

A probe is a detached worktree `SLUG.probe-N` beside the task's own under `.lem/worktrees/`
(`probes.py`); a slug holds no dot, so the name is this task's alone and no task can have it.
The removal reads no task record: it needs only the slug and the folder of the worktrees, so it
works where this release cannot read the record.

Each probe gets its own look over the processes (`probes_looked.py`) when its turn comes.
A process can enter it while git removes another probe. It can still enter after the look
reads that process and before git removes the probe.

If the look finds a working folder or executable inside the probe, the probe stays.
The refusal names each such process by its pid and program.
A command whose own folder is inside a probe keeps that probe too. With nothing in it, `git
worktree remove --force`, once: what a probe holds is scratch. A probe git does not remove (a
locked one, an error) stays, named with git's words; no second force, no removal of its folder,
and no `git worktree prune`, which acts on every worktree of the repository and drops the entry
and the index of one on a volume that is not mounted (`adapters/git_cli_worktrees.py`). Each
other probe is still tried, and the refusal names each that stays with its own fix by `--probe
NAME`: no fix of this command names the whole task, since two builders of one task can each
hold a probe. The refusal of a name that is no probe that stands (`no-probe`: a typo, or a
probe removed already) holds it too: its fix sends the agent to the name `lem probe add`
printed to it, and the removal of the whole task, with no `--probe`, stays the session's own
step. A pane that handed the task over to another session removes no probe of it
(`app/sessions/guarded.py`), since the probes may be the other session's.

Git runs through the git adapter's own shell: the `Git` port has no forced removal of a
worktree yet (a stand-in, as `app/landing/checks_git.py`).
"""

import os
import re
from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters.git_cli_shell import Shell, last_words
from lem.app.sessions import guarded
from lem.app.tasks import probes_looked
from lem.app.tasks.where import WORKTREES
from lem.kernel.errors import Refusal
from lem.records.base import Frozen
from lem.store import places

if TYPE_CHECKING:
    from collections.abc import Sequence

CODE = "probe"
JOIN = "; "
LISTED = ", "
AGAIN = "then run lem probe remove {slug} --probe {name} again"
HELD = f"stop each process the way it was started, {AGAIN}"
INSIDE = f"leave the probe for another folder, {AGAIN}"
REFUSED = f"read git's words and put the worktree right, {AGAIN}"

# Why a probe stays, and the form of its fix.
type Kept = tuple[str, str]
# The names of the probes that went, and those that stay.
type Tried = tuple[list[str], list["Stays"]]


class Removed(Frozen, frozen=True, kw_only=True):
    """What `lem probe remove` did: each probe it removed, and a line that says it."""

    removed: tuple[str, ...] = ()
    said: str


class Stays(Frozen, frozen=True, kw_only=True):
    """A probe that stays: its name, why, and the fix that names it alone."""

    name: str
    why: str
    fix: str


def named(slug: str, at: int) -> str:
    """The name of the probe number `at` of `slug`."""
    return f"{slug}.probe-{at}"


def number(slug: str, name: str) -> int | None:
    """The N of a probe's name `SLUG.probe-N`, N from 1; None for a name that is no probe of
    `slug`."""
    found = re.fullmatch(rf"{re.escape(slug)}\.probe-([1-9][0-9]*)", name)
    return None if found is None else int(found.group(1))


def folder(workspace: places.Workspace) -> Path:
    """The folder of the worktrees, read as it is: nothing is made for a removal."""
    return workspace.lem / WORKTREES


def standing(parent: Path, slug: str) -> tuple[Path, ...]:
    """Each probe of `slug` in the folder of the worktrees `parent`, by its number."""
    if not parent.is_dir():
        return ()
    found: list[tuple[int, Path]] = []
    for one in parent.glob(f"{slug}.probe-*"):
        at = number(slug, one.name)
        if at is not None and one.is_dir():
            found.append((at, one))
    return tuple(path for _, path in sorted(found))


def kept(probe: Path) -> Kept | None:
    """Why `probe` may not go now: a process runs in it, or this command does."""
    held = probes_looked.looked(probe)
    if held:
        runs = "runs" if len(held) == 1 else "run"
        names = LISTED.join(held)
        return f"{names} {runs} in it, and nothing of it is removed", HELD
    if probes_looked.inside(Path.cwd().resolve(), probe.resolve()):
        return "this command runs inside it", INSIDE
    return None


def by_git(checkout: Path, probe: Path) -> Kept | None:
    """Remove `probe` through git, once forced; None when it went, else git's words."""
    shell = Shell(environ=os.environ)
    ran = shell.tried(checkout, "worktree", "remove", "--force", str(probe))
    if not ran.returncode:
        return None
    return f"git worktree remove refused it: {last_words(ran)}", REFUSED


def gone(checkout: Path, probe: Path) -> Stays | None:
    """Remove one probe; None when it went, else why it stays."""
    stays = kept(probe) or by_git(checkout, probe)
    return None if stays is None else staying(probe.name, stays)


def staying(name: str, stays: Kept) -> Stays:
    """The probe `name` that stays, why, and its own fix."""
    why, fix = stays
    said = f"{name} stays: {why}"
    named_fix = fix.format(slug=name.partition(".")[0], name=name)
    return Stays(name=name, why=said, fix=named_fix)


def chosen(
    workspace: places.Workspace, slug: str, only: str | None
) -> tuple[Path, ...]:
    """The probes of `slug` that stand, or the one named `only`; refused when `only` is no
    probe of this task that stands."""
    probes = standing(folder(workspace), slug)
    if only is None:
        return probes
    picked = tuple(probe for probe in probes if probe.name == only)
    if picked:
        return picked
    raise Refusal(
        "no-probe",
        f"{only} is no probe of {slug} that stands",
        f"check the name that lem probe add {slug} printed to you; a probe you removed already "
        "needs no second removal, and add no probe for it",
    )


def tried(checkout: Path, probes: Sequence[Path]) -> Tried:
    """Try each probe: the names of those that went, and those that stay."""
    removed: list[str] = []
    stays: list[Stays] = []
    for probe in probes:
        stayed = gone(checkout, probe)
        if stayed is None:
            removed.append(probe.name)
        else:
            stays.append(stayed)
    return removed, stays


def refusal(removed: Sequence[str], stays: Sequence[Stays]) -> Refusal:
    """The refusal of a removal: each probe that stays and why, each removed, and a fix for
    each that stays by its own name."""
    whys = [one.why for one in stays]
    if removed:
        listed = LISTED.join(removed)
        whys.append(f"removed {listed}")
    fixes = JOIN.join(one.fix for one in stays)
    return Refusal(CODE, JOIN.join(whys), fixes)


def cleared(workspace: places.Workspace, slug: str, only: str | None = None) -> Removed:
    """Remove each probe of `slug`, or the one named `only`; refused, after each other probe
    was tried, with each that stays. No probe at all is no refusal."""
    places.task_folder(workspace.state, slug)
    probes = chosen(workspace, slug, only)
    if not probes:
        return Removed(said=f"no probe of {slug} stood")
    removed, stays = tried(workspace.checkout, probes)
    if stays:
        raise refusal(removed, stays)
    listed = LISTED.join(removed)
    return Removed(removed=tuple(removed), said=f"removed {listed}")


def remove(
    start: Path, slug: str, only: str | None, *, pane: str | None = None
) -> Removed:
    """`lem probe remove SLUG [--probe NAME]`, from the folder `start`, in the pane of agterm
    `pane`; refused when that pane handed the task over (`guarded.held_here`)."""
    workspace = places.workspace(start)
    guarded.held_here(places.task_folder(workspace.state, slug), slug, pane)
    return cleared(workspace, slug, only)
