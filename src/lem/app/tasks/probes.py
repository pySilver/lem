"""`lem probe add`: a second copy of the repository for a task's session, as a detached worktree
`SLUG.probe-N` beside the task's own under `.lem/worktrees/`, never a clone in the task's folder.

A slug holds no dot, so no task can have a probe's name, as `SLUG.red-*` of the criteria's
check (`app/landing/checks_red_places.py`); N is one more than the highest probe of the task that
stands, and the folder is claimed by its creation, so two adds at once take two names. The probe
is detached: it makes no branch, so the cleanup's deletion of the task's branch never meets it.
It stands at the commit asked for, else at the HEAD of the task's worktree when it is there,
else at origin's base of the task (`bases.chosen`). Then `checks.setup` runs in it, its log
`probe-N-setup.log` in the task's folder, never over the task's own `setup.log`.

A task that ended is refused: its cleanup ran or comes next, and gives its stored result on a
later call without a sweep, so a probe made then would have nobody to remove it. The add takes no
lock against the cleanup; it reads the task again right after git made the probe, before the
setup, and when the task ended meanwhile, it removes the probe by its name (`probes_gone.py`) and
refuses. Every end of a task is on its record before the cleanup's sweep, so the second read sees
each end whose sweep could have missed the probe. A removal that fails there is named in the
refusal with git's words.

Git runs through the git adapter's own shell: the `Git` port has no detached worktree yet (a
stand-in, as `app/landing/checks_git.py`).
"""

import itertools
import os
from typing import TYPE_CHECKING

from lem.adapters.git_cli_shell import Shell, last_words
from lem.app.tasks import bases, ports, probes_gone, release, where
from lem.app.tasks.setup import LOG, Commands, Ran, failed, ran_all
from lem.kernel.errors import Refusal
from lem.model.landing.invariants import ENDED
from lem.records.base import Frozen
from lem.settings.load import team_of
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.wiring import Ports
    from lem.records.record import Record


class Probe(Frozen, frozen=True, kw_only=True):
    """A probe made: its absolute path, its name, the commit it stands at, and the setup run in
    it."""

    path: str
    name: str
    commit: str
    setup: tuple[Ran, ...] = ()


def ended(record: Record) -> Refusal | None:
    """The refusal of a probe for a task that ended; None for an open task."""
    task = record.task
    if task.status not in ENDED:
        return None
    return Refusal(
        "task-ended",
        f"the task {task.slug} is {task.status}: its cleanup ran or comes next, so a probe made "
        "now would have nobody to remove it",
        "make a probe only for an open task, from its own session",
    )


def rev_of(
    given: Ports, workspace: places.Workspace, record: Record, at: str | None
) -> tuple[str, Path]:
    """The rev the probe stands at and the folder it is read in: `at`, else the HEAD of the
    task's worktree when it is there, else origin's base of the task (the local base in a
    repository with no origin)."""
    checkout = workspace.checkout
    if at is not None:
        return at, checkout
    worktree = where.worktree(workspace, record.task.slug)
    if worktree.is_dir():
        return "HEAD", worktree
    base = bases.chosen(given.git, workspace, record)
    if given.git.origin_url(checkout) is None:
        return base, checkout
    return f"origin/{base}", checkout


def commit_of(
    given: Ports, workspace: places.Workspace, record: Record, at: str | None
) -> str:
    """The commit the probe stands at (`rev_of`), as its full sha."""
    rev, inside = rev_of(given, workspace, record, at)
    found = given.git.tip(inside, rev)
    if found is not None:
        return found
    slug = record.task.slug
    raise Refusal(
        "no-commit",
        f"{rev} names no commit in {inside}",
        f"name a commit with lem probe add {slug} --at COMMIT",
    )


def made(path: Path) -> bool:
    """Whether the empty folder `path` was made now, by this call alone."""
    try:
        path.mkdir()
    except FileExistsError:
        return False
    return True


def claimed(parent: Path, slug: str) -> Path:
    """The folder of the next probe of `slug`, made empty: N one more than the highest that
    stands, and the next when another add took that one first."""
    found = probes_gone.standing(parent, slug)
    last = found[-1].name if found else ""
    highest = probes_gone.number(slug, last) or 0
    numbers = itertools.count(highest + 1)
    names = (parent / probes_gone.named(slug, at) for at in numbers)
    return next(path for path in names if made(path))


def emptied(path: Path) -> str:
    """Remove the empty folder `path` again; what stays of it, else nothing."""
    try:
        path.rmdir()
    except OSError as error:
        return f"; its folder {path} stays: {error.strerror}"
    return ""


def added(checkout: Path, path: Path, commit: str) -> None:
    """`git worktree add --detach` into the empty folder `path`; refused in git's words, with
    the empty folder removed again."""
    shell = Shell(environ=os.environ)
    ran = shell.tried(checkout, "worktree", "add", "--detach", str(path), commit)
    if not ran.returncode:
        return
    said = last_words(ran)
    left = emptied(path)
    raise Refusal(
        "git",
        f"git worktree add of {path.name} at {commit} failed: {said}{left}",
        "the owner reads git's words, puts the repository right, and runs lem probe add again",
    )


def undone(workspace: places.Workspace, path: Path, why: Refusal) -> Refusal:
    """The refusal `why`, after the probe just made at `path` is removed by its name; a probe
    that stays is named with what keeps it."""
    slug = path.name.partition(".")[0]
    try:
        probes_gone.cleared(workspace, slug, path.name)
    except Refusal as stays:
        said = f"{why.why}; the probe it made stays: {stays.why}"
        return Refusal(why.code, said, stays.fix)
    said = f"{why.why}; the probe {path.name} it made is removed"
    return Refusal(why.code, said, why.fix)


def again(workspace: places.Workspace, path: Path, slug: str) -> None:
    """Read the task a second time, after git made the probe: refused, with the probe removed,
    when it ended meanwhile or its record no longer reads."""
    try:
        record = release.checked(workspace.state, slug)
    except Refusal as failure:
        raise undone(workspace, path, failure) from None
    refused = ended(record)
    if refused is not None:
        raise undone(workspace, path, refused)


def setup_failed(one: Ran, path: Path, log: Path) -> Refusal:
    """The refusal of a command of `checks.setup` that failed in the probe `path`: the probe
    stays, and its fix removes it by its name."""
    slug = path.name.partition(".")[0]
    return Refusal(
        "setup",
        f"`{one.command}` of checks.setup failed in the probe {path} (exit {one.exit}; its "
        f"output is in {log}), and the probe stays",
        f"lem probe remove {slug} --probe {path.name} removes it",
    )


def prepared(commands: Commands, path: Path, folder: Path) -> tuple[Ran, ...]:
    """Run `checks.setup` in the probe, its log `probe-N-setup.log` in the task's folder;
    refused at the first command that fails, and the probe stays for its own removal."""
    if not commands:
        return ()
    own = path.name.partition(".")[2]
    log = f"{own}-{LOG}"
    done = ran_all(commands, path, folder, log=log)
    one = failed(done)
    if one is None:
        return done
    raise setup_failed(one, path, folder / log)


def opened(start: Path, slug: str) -> tuple[places.Workspace, Record]:
    """The workspace and the task's record; refused for a task that ended."""
    workspace = places.workspace(start)
    record = release.checked(workspace.state, slug)
    refused = ended(record)
    if refused is not None:
        raise refused
    return workspace, record


def add(start: Path, slug: str, at: str | None) -> Probe:
    """`lem probe add SLUG [--at COMMIT]`, from the folder `start`."""
    workspace, record = opened(start, slug)
    commands = team_of(workspace.checkout).checks.setup
    commit = commit_of(ports.bound(workspace), workspace, record, at)
    path = claimed(where.worktrees(workspace), slug)
    added(workspace.checkout, path, commit)
    again(workspace, path, slug)
    return Probe(
        path=str(path.resolve()),
        name=path.name,
        commit=commit,
        setup=prepared(commands, path, places.task_folder(workspace.state, slug)),
    )
