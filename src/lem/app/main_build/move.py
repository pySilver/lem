"""The move of Lem's own build of `main` to the tip of `origin/main` (the plan
fresh-lem-after-each-merge, task 1).

Under one lock in Lem's home folder, so that two merges close together move one after the
other, each to the tip it fetched: fetch `main` into Lem's own clone; make the build folder of
its commit when it is not whole (a detached worktree of the clone, then `uv sync --locked` with
the `uv` that `lem use main` kept, then the mark `built`, written last); switch the link
`current` to it in one rename; then remove the old builds (`old.py`). A folder of the commit
with no mark, which a stopped move left, is removed and made again. Only a whole build is ever
linked, and a call that fails leaves `current` where it was, refused with git's or uv's words.
Each move writes its end into `main/moved` (`ended.py`), done or failed, before its lock goes, so
that the board and `lem version` say how the last one ended (task 3). The move never reads,
writes or moves the main checkout of any repository.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.main_build import calls, clone, ended, old
from lem.hooks import switch
from lem.kernel import fence, files, locks
from lem.kernel.errors import Refusal
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Mapping

LOCK = "move.lock"
# The name the new link takes before it replaces `current` in one rename.
NEW_LINK = "current.new"
# `main` of origin into the clone's `origin/main`, whatever the clone's own refspec says.
FETCH = "+refs/heads/main:refs/remotes/origin/main"
TIP = "origin/main^{commit}"


class Moved(Frozen, frozen=True, kw_only=True):
    """The end of a move: the commit `current` names now and its folder, whether this move
    made that build, the commits of the old builds it removed, and one line for each old
    build it could not remove."""

    commit: str
    build: str
    made: bool
    removed: tuple[str, ...] = ()
    left: tuple[str, ...] = ()


def moved(home: Path, environ: Mapping[str, str]) -> Moved:
    """Move Lem's own build of `main` in the home folder `home` to the tip of `origin/main`;
    refused when the clone is not there, when no `uv` was kept, or when git or uv fails."""
    main = home / switch.MAIN
    main.mkdir(parents=True, exist_ok=True)
    with locks.held(main / LOCK):
        return held(home, environ)


def held(home: Path, environ: Mapping[str, str]) -> Moved:
    """The move, under its lock, with its end written into `main/moved`: failed, with the
    commit it went for once its fetch told it, or done."""
    own = home / switch.MAIN / switch.CLONE
    try:
        commit = tip(own, environ)
    except (Refusal, OSError) as error:
        ended.failed(home, None, error)
        raise
    try:
        done = placed(home, own, commit, environ)
    except (Refusal, OSError) as error:
        ended.failed(home, commit, error)
        raise
    ended.done(home, done.commit)
    return done


def tip(own: Path, environ: Mapping[str, str]) -> str:
    """The full commit of the tip of `origin/main`, fetched into the clone `own`; refused when
    the clone is not there."""
    if not (own / ".git").is_dir():
        raise Refusal(
            "no-main-clone",
            f"Lem has no clone of its repository at {own}, so its build of main cannot move",
            "the owner runs `lem use main`, which makes the clone",
        )
    return fetched(own, environ)


def placed(home: Path, own: Path, commit: str, environ: Mapping[str, str]) -> Moved:
    """Make the build of `commit` whole when it is not, link it as `current`, and remove the
    old builds."""
    folder = Path(switch.build(str(home), commit))
    made = not switch.whole(str(folder))
    if made:
        built(own, folder, clone.uv_of(home), environ)
    linked(home, folder)
    went, left = old.removed(own, folder, environ)
    return Moved(
        commit=folder.name, build=str(folder), made=made, removed=went, left=left
    )


def fetched(own: Path, environ: Mapping[str, str]) -> str:
    """Fetch `main` of origin into the clone `own`, and give its tip's full commit."""
    calls.ran(
        ("git", "-C", str(own), "fetch", "--quiet", "origin", FETCH),
        own,
        environ,
        calls.NETWORK,
    )
    return calls.ran(
        ("git", "-C", str(own), "rev-parse", "--verify", TIP), own, environ
    )


def built(own: Path, folder: Path, uv: str, environ: Mapping[str, str]) -> None:
    """Make the build `folder` of the commit its name holds, whole: a folder a stopped move
    left goes first; the worktree, then its environment, then the mark, last."""
    if folder.exists():
        calls.dropped(own, folder, environ)
    folder.parent.mkdir(parents=True, exist_ok=True)
    calls.ran(
        (
            "git",
            "-C",
            str(own),
            "worktree",
            "add",
            "--detach",
            "--quiet",
            str(folder),
            folder.name,
        ),
        own,
        environ,
    )
    calls.ran((uv, "sync", "--locked", "--quiet"), folder, environ, calls.NETWORK)
    files.write_whole(folder / switch.BUILT, f"{folder.name}\n".encode())


def linked(home: Path, folder: Path) -> None:
    """Point the link `current` of `home` at the whole build `folder`, in one rename."""
    link = Path(switch.current(str(home)))
    fresh = link.with_name(NEW_LINK)
    fence.inside_test_root(fresh)
    if fresh.is_symlink() or fresh.exists():
        fresh.unlink()
    fresh.symlink_to(folder)
    fresh.replace(link)
