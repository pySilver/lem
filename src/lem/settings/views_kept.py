"""The settings of the local views (`board.for_views`), kept in this process while every input of
their load stays: the board's watch, the Inbox look and the merge duty then read git once for them
(one `git for-each-ref`), where a load reads it eight times.

The inputs, each read again at every read, before the load they would keep:

- every local branch's tip, origin's copy of every branch, and the branch origin's HEAD names, in
  one `git for-each-ref` (`GitRefs.branch_tips`): every ref the load reads (`base.py`,
  `base_copy.py`), every branch that may hold the team's file when the default holds none
  (`base.unset`), and origin's copy of the base the default's file names, which a fetch alone
  moves;
- the stamps of the files it reads (`files_of`): the branch the main checkout is on (`HEAD` of its
  git folder, and the list of its reftable where git keeps its refs there), the team's and the
  local file of the checkout, and the home and the machine file;
- the environment, which names the files and git's own;
- what the check of `[paths]` finds on the disk (`checked.paths`), read before the load: the
  checkout, its plans and its rulings, each resolved, and whether the rulings name a folder;
- git's answer whether the working team's file is the base's committed one, where the load asked
  it (`base.edited`): it rests on git's conversion of the file (its attributes and its config),
  which no stamp or ref shows, so it is asked again, one git call.

Every other thing the load reads is an object of git that those tips name (a commit's file, a
merge base), which git never changes under its name. A load that is refused is kept by nothing,
so the next read loads again and is refused as before. Nothing is kept for a time span.
"""

import contextvars
import hashlib
import os
import threading
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from lem.adapters.git_cli import GitCli
from lem.kernel.stamps import digest
from lem.ports.faults import Unanswered
from lem.settings import base, places
from lem.settings.board import for_views

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping
    from pathlib import Path

    from lem.ports.git import GitFacts
    from lem.ports.git_refs import Tips
    from lem.settings.load import Loaded
    from lem.settings.team import Paths

# The files of a git folder that say the branch the checkout is on and origin's default branch,
# and the list of tables of a git folder that keeps its refs in a reftable.
HEADS = ("HEAD", "refs/remotes/origin/HEAD", "reftable/tables.list")
GITDIR = "gitdir: "
# What the check of `[paths]` found on the disk: the checkout, its plans and its rulings, each
# resolved, and whether the rulings name a folder.
type Disk = tuple[str, str, str, bool]


@dataclass(frozen=True, kw_only=True, slots=True)
class Held:
    """One load and what proves it unchanged: the digest of its inputs, what the check of
    `[paths]` found on the disk before it (None when the load named other paths than the ones
    that read was for), and git's answers on the team's working file it asked."""

    inputs: str
    disk: Disk | None
    heard: tuple[base.Heard, ...]
    loaded: Loaded


@dataclass
class Keeper:
    """The settings kept by checkout and Lem's home folder, for every thread of the process."""

    held: dict[tuple[Path, Path], Held] = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def loaded(
        self,
        checkout: Path,
        home: Path,
        environ: Mapping[str, str],
        git: GitFacts | None = None,
        tips: Tips | None = None,
    ) -> Loaded:
        """The settings `for_views` gives now: kept while every input stays, else loaded and
        kept. `tips` is the caller's read of every branch's tip, made just now; with none it
        is read here. A tip that does not read loads with nothing kept."""
        reader = git or GitCli(environ=os.environ)
        try:
            found = reader.branch_tips(checkout) if tips is None else tips
        except Unanswered:
            return for_views(checkout, home, environ, git)
        inputs = inputs_of(checkout, home, environ, found)
        with self.lock:
            kept = self.held.get((checkout, home))
        if kept is not None and kept.inputs == inputs and still(checkout, kept, reader):
            return kept.loaded
        made = load(checkout, home, environ, git, kept)
        with self.lock:
            self.held[checkout, home] = Held(
                inputs=inputs, disk=made[0], heard=made[1], loaded=made[2]
            )
        return made[2]


KEEPER = Keeper()


def loaded(
    checkout: Path,
    home: Path,
    environ: Mapping[str, str],
    git: GitFacts | None = None,
    tips: Tips | None = None,
) -> Loaded:
    """The settings of the local views of `checkout`, kept while their inputs stay
    (`Keeper.loaded`)."""
    return KEEPER.loaded(checkout, home, environ, git, tips)


def load(
    checkout: Path,
    home: Path,
    environ: Mapping[str, str],
    git: GitFacts | None,
    kept: Held | None,
) -> tuple[Disk | None, tuple[base.Heard, ...], Loaded]:
    """One load of `for_views`, with what the check of `[paths]` found on the disk before it
    (for the paths of the load `kept`, None when this load names others or there was none)
    and git's answers on the team's working file it asked."""
    before = kept.loaded.settings.paths if kept else None
    disk = None if before is None else disk_of(checkout, before)
    heard: list[base.Heard] = []
    context = contextvars.copy_context()
    made = context.run(listened, heard, (checkout, home), environ, git)
    if made.settings.paths != before:
        disk = None
    return disk, tuple(heard), made


def listened(
    heard: list[base.Heard],
    place: tuple[Path, Path],
    environ: Mapping[str, str],
    git: GitFacts | None,
) -> Loaded:
    """One load of `for_views` for the checkout and home `place`, with git's answers on the
    team's working file put in `heard`; run in a context of its own, which the load's end
    drops."""
    base.HEARD.set(heard)
    checkout, home = place
    return for_views(checkout, home, environ, git)


def still(checkout: Path, kept: Held, git: GitFacts) -> bool:
    """Whether the disk and git's answers that the kept load rests on beside its inputs are
    the same now: the check of `[paths]` finds what it found, and git answers each question
    on the team's working file as it did."""
    if kept.disk is None:
        return False
    if disk_of(checkout, kept.loaded.settings.paths) != kept.disk:
        return False
    try:
        return all(
            git.unchanged(where, base.OWN, body) == same
            for where, body, same in kept.heard
        )
    except Unanswered:
        return False


def inputs_of(
    checkout: Path, home: Path, environ: Mapping[str, str], tips: Tips
) -> str:
    """The digest of what the settings' load reads beside git's objects: every branch's tip,
    origin's copies and its default, the stamps of the files it reads, and the environment."""
    local = sorted(tips.local.items())
    fetched = sorted(tips.fetched.items())
    named = hashlib.sha256(repr(sorted(environ.items())).encode())
    words = repr((local, fetched, tips.default, named.hexdigest()))
    return digest(files_of(checkout, home), words)


def files_of(checkout: Path, home: Path) -> Iterable[Path]:
    """The files the settings' load reads (`settings/base.py`, `settings/reading.py`): the
    branch the main checkout is on, origin's default branch, the reftable's list where git
    keeps its refs there, and the four settings files."""
    folder = git_folder(checkout)
    for name in HEADS:
        yield folder / name
    yield checkout / places.TEAM
    yield checkout / places.LOCAL
    yield places.path_of(places.Scope.home, home)
    yield places.path_of(places.Scope.machine, home)


def git_folder(checkout: Path) -> Path:
    """The git folder of `checkout`: `.git`, or the folder a `.git` file names (`gitdir:`),
    as a checkout that is a linked worktree or a submodule has."""
    dot = checkout / ".git"
    try:
        said = dot.read_text(encoding="utf-8").strip()
    except OSError:
        return dot
    if not said.startswith(GITDIR):
        return dot
    return checkout / said.removeprefix(GITDIR)


def disk_of(checkout: Path, paths: Paths) -> Disk:
    """What the check of `[paths]` reads on the disk (`checked.inside`, `checked.paths`): the
    checkout, its plans and its rulings, each resolved, and whether the rulings name a
    folder."""
    root = checkout.resolve()
    rulings = (root / paths.rulings).resolve()
    plans = (root / paths.plans).resolve()
    return str(root), str(plans), str(rulings), rulings.is_dir()
