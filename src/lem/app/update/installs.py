"""The facts of each install of Lem on this Mac that the update takes, read at one moment: Lem's
app, each install of `lem@lem` in Claude Code's list (`claude_facts.py`) and Lem in Codex
(`codex_facts.py`). `lem update` plans its steps from them (`model/update/plan.py`), and the
board's look and notice read them as `Installs` (`model/update/news.py`).

`gathered` keeps what did not read beside the facts that did: `lem update` refuses on it, and the
board's notice shows from the lists that read. In `Installs`, an install the update leaves (a
project whose folder is gone, a fork's, a version that cannot be read) is no install: the plan
names it as left. The half-done update of Codex (`codex-half.json`) is a Codex install behind with
no version, unless Codex lists Lem with a version that reads.
"""

import glob
import re
import shlex
from typing import TYPE_CHECKING

import msgspec

from lem.adapters import codex_lists, lems_source
from lem.app.update import claude_facts, codex_facts
from lem.hooks import other
from lem.kernel import paths, release
from lem.kernel.envelope import Refused
from lem.kernel.errors import Fault, Refusal
from lem.model.update.codex_plan import CODEX
from lem.model.update.facts import App, Claude, Codex, Mac, readable
from lem.model.update.news import Install, Installs

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

type Environ = Mapping[str, str]

COMMAND = "update"
# The fix of a list of Codex's that does not read, and of a file of Claude Code's. Each ends
# with the step again in both places that read the installs: the board's Update and the command.
AGAIN = "then clicks Update on the board again, or runs lem update again"
SEE = f"the owner runs `{{line}}` to see why, {AGAIN}"
REPAIR = (
    "the owner opens the file it names and repairs what keeps it from reading (its JSON or "
    f"its permissions), {AGAIN}"
)
UNREAD_CLAUDE = "update-claude-unreadable"
UNREAD_CODEX = "update-codex-unreadable"
# The longest `gathered` may wait, in seconds: Codex's two lists, one after the other, each up to
# its wait; the rest reads files. The board's update overlay waits longer than that for it.
WAIT = 2 * codex_lists.WAIT
# A folder of a package's path that names its Python's minor version, and its glob.
PYTHON = re.compile(r"python\d+\.\d+")
PYTHON_GLOB = "python[0-9]*.[0-9]*"


class Gathered(msgspec.Struct, frozen=True, kw_only=True):
    """The facts that read, and a refusal for each list that did not."""

    mac: Mac
    unread: tuple[Refused, ...] = ()


def app_of(package: Path) -> App:
    """Lem's app of the package folder `package`: its release, whether it is a Homebrew keg,
    and its command. For a keg the release is the one Homebrew's `opt/lem` names now, so a
    process that still runs from the old keg after `brew upgrade` (the board server that waits
    for its merges) plans no brew step again; else the package's own."""
    return App(
        version=app_now(package) or release.named(paths.root(package)),
        keg=paths.keg_of(package) is not None,
        command=other.own_command(),
    )


def app_now(package: Path) -> str | None:
    """The release of the app that Homebrew's `opt/lem` names now, for the keg that holds the
    package folder `package`; None when it names none that reads. The new keg's package is
    found under any minor version of Python (`libexec/lib/python3.15/site-packages/lem`), as
    a formula of the new release may build on another Python than the old keg's."""
    found = paths.keg_of(package)
    if found is None:
        return None
    prefix, keg = found
    opt = prefix / "opt" / "lem"
    found_now = (
        named_now(moved)
        for moved in sorted(opt.glob(any_python(package.relative_to(keg))))
    )
    return next(filter(None, found_now), None)


def named_now(package: Path) -> str | None:
    """The release the package folder `package` names now; None when it names none that
    reads."""
    try:
        return release.named(paths.root(package))
    except Fault:
        return None


def any_python(inside: Path) -> str:
    """The glob of the path `inside` a keg, with each folder that names a minor version of
    Python (`python3.14`) as any such folder."""
    return "/".join(
        PYTHON_GLOB if PYTHON.fullmatch(part) else glob.escape(part)
        for part in inside.parts
    )


def refused(error: Exception, fix: str, code: str) -> Refused:
    """The refusal of a list that does not read, with the owner's next step `fix`; a
    `Refusal` keeps its own words."""
    if isinstance(error, Refusal):
        return Refused(code=error.code, why=error.why, fix=error.fix)
    return Refused(code=code, why=str(error), fix=fix)


def codex_fix(error: Exception) -> str:
    """The fix of a list of Codex's that does not read: run the command of the list that
    failed, else of the list of Lem's plugin."""
    if isinstance(error, codex_lists.Unread):
        return SEE.format(line=error.line)
    return SEE.format(line=shlex.join((codex_lists.PROGRAM, *codex_lists.PLUGINS)))


def claude_part(environ: Environ) -> tuple[tuple[Claude, ...], Refused | None]:
    """The Claude installs, or the refusal of a file that does not read."""
    try:
        return claude_facts.claude_of(environ, lems_source.lems(COMMAND)), None
    except (claude_facts.Unread, Refusal) as error:
        return (), refused(error, REPAIR, UNREAD_CLAUDE)


def codex_part(environ: Environ, home: Path) -> tuple[Codex | None, Refused | None]:
    """Lem in Codex, or the refusal of a list that does not read, whose fix names the
    command of that list."""
    try:
        return codex_facts.codex_of(environ, home, lems_source.lems(COMMAND)), None
    except (codex_lists.Unread, Refusal) as error:
        return None, refused(error, codex_fix(error), UNREAD_CODEX)


def gathered(environ: Environ, package: Path = paths.PACKAGE) -> Gathered:
    """The facts of the Mac of `environ`, whose app runs from the package folder `package`."""
    claude, claude_unread = claude_part(environ)
    codex, codex_unread = codex_part(environ, paths.home(environ))
    mac = Mac(app=app_of(package), claude=claude, codex=codex)
    return Gathered(mac=mac, unread=tuple(filter(None, (claude_unread, codex_unread))))


def codex_install(codex: Codex | None) -> Install | None:
    """Lem in Codex as an install the rule counts; None when Codex has no Lem, or it is one
    the update leaves."""
    if codex is None or codex.other is not None:
        return None
    if codex.listed and readable(codex.version) is not None:
        return Install(name=CODEX, version=codex.version)
    return Install(name=CODEX, version=None) if codex.half else None


def installs_of(mac: Mac) -> Installs:
    """The installs of `mac` that the update takes, each with a release that reads, or None
    for a half-done update of Codex."""
    claude = tuple(
        Install(name=one.name, version=one.version)
        for one in mac.claude
        if one.there and one.other is None and readable(one.version) is not None
    )
    codex = codex_install(mac.codex)
    plugins = claude if codex is None else (*claude, codex)
    return Installs(app=mac.app.version, plugins=plugins)


def read(environ: Environ) -> Installs:
    """The installs of Lem of the Mac of `environ` that the update takes, from the lists that
    read."""
    return installs_of(gathered(environ).mac)
