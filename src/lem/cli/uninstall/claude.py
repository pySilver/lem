"""Claude Code's installs of the plugin `lem@lem` and its declarations of the marketplace `lem`,
by scope, which of them are Lem's, and the `claude plugin` calls that remove them.

The installs are Claude Code's list of installed plugins, which `claude_plugin` reads; a
declaration of the marketplace is `extraKnownMarketplaces.lem` of the scope's settings file, or
for the user also Claude Code's list of known marketplaces. A call for a project or a local scope
runs in that project's folder, and `marketplace remove` takes `--scope` (the help of Claude Code
2.1.332, read 2026-11-27). The plugin goes before the marketplace, and the marketplace only when
every install went.

A row of an install names no source, so a scope is judged by every source its items can come
from: the machine's entry `lem` of the list of known marketplaces, and the scope's own declaration.
Its plugin and its declaration go only when at least one of those is there and each that is there
names Lem's own GitHub repository (`lems_source`). While an install of `lem@lem` stays, no
marketplace call of any scope runs, so none reaches the clone a kept plugin came from, and a scope
whose declaration that holds back keeps its plugin too: the two items of one scope go or stay
together. Each call reads its scope's sources again just before it runs, since a settings file may
have changed while the question was open.
"""

import os
import shlex
import shutil
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.adapters.claude_plugin import PLUGIN, Installs, claude_home
from lem.cli.uninstall import lems_source
from lem.cli.uninstall.rules import table
from lem.kernel import fence
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Iterator

    from lem.cli.uninstall.report import Report

MARKET = "lem"
USER = "user"
PROJECT = "project"
LOCAL = "local"
PROJECTS = (PROJECT, LOCAL)
PROGRAM = "claude"
UNINSTALL = ("plugin", "uninstall", PLUGIN)
REMOVE = ("plugin", "marketplace", "remove", MARKET)
# How long one `claude plugin` call may take, in seconds. A guess.
WAIT = 120


class Scope(msgspec.Struct, frozen=True):
    """A scope of Claude Code and the folder its call runs in: the home for the user."""

    name: str
    folder: Path

    @property
    def said(self) -> str:
        """The scope in the owner's words."""
        return f"the {self.name} scope of {self.folder}"

    @property
    def settings(self) -> Path:
        """The settings file of a project's scope."""
        named = "settings.local.json" if self.name == LOCAL else "settings.json"
        return self.folder / ".claude" / named


type Scopes = tuple[Scope, ...]


class Kept(msgspec.Struct, frozen=True, kw_only=True):
    """The items of one scope that stay, and why, in the owner's words."""

    scope: Scope
    plugin: bool
    market: bool
    why: str

    @property
    def said(self) -> str:
        """The plugin, the marketplace or both, in the owner's words."""
        named = (
            (self.plugin, f"the plugin {PLUGIN}"),
            (self.market, f"the marketplace {MARKET}"),
        )
        return " and ".join(words for wanted, words in named if wanted)

    @property
    def both(self) -> bool:
        """Whether the plugin and the marketplace both stay."""
        return self.plugin and self.market

    @property
    def told(self) -> str:
        """What stays, where, and why."""
        where = self.scope.said
        return f"{self.said} of {where}, since {self.why}"

    @property
    def calls(self) -> tuple[str, ...]:
        """The `claude` lines that remove what stays, in the order they run."""
        named = ((self.plugin, UNINSTALL), (self.market, REMOVE))
        scoped = ("--scope", self.scope.name)
        return tuple(
            shlex.join((PROGRAM, *words, *scoped)) for wanted, words in named if wanted
        )


class Judged(msgspec.Struct, frozen=True, kw_only=True):
    """The scopes whose plugin and whose marketplace go, and the items that stay."""

    plugins: Scopes = ()
    markets: Scopes = ()
    kept: tuple[Kept, ...] = ()


def installs(home: Path) -> Scopes:
    """The scopes that install `lem@lem`, from Claude Code's list."""
    listed = claude_home(os.environ) / "plugins" / "installed_plugins.json"
    fence.inside_test_root(listed)
    try:
        found = msgspec.json.decode(listed.read_bytes(), type=Installs)
    except FileNotFoundError:
        return ()
    scopes = (
        Scope(one.scope, Path(one.project) if one.project else home)
        for one in found.plugins.get(PLUGIN, ())
        if one.scope
    )
    return tuple(dict.fromkeys(scopes))


def markets(home: Path, roots: tuple[Path, ...], plugins: Scopes) -> Scopes:
    """The scopes that declare the marketplace `lem`: the user's, and those of each
    repository of `roots` and each project of an install."""
    projects = (one.folder for one in plugins if one.name in PROJECTS)
    scopes = (
        Scope(name, root)
        for root in dict.fromkeys((*roots, *projects))
        for name in PROJECTS
    )
    found = tuple(scope for scope in scopes if declared(scope.settings) is not None)
    return (Scope(USER, home), *found) if user_declares() else found


def user_declares() -> bool:
    """Whether the user's settings or Claude Code's list of known marketplaces has `lem`."""
    claude = claude_home(os.environ)
    known = table(claude / "plugins" / "known_marketplaces.json")
    return MARKET in known or declared(claude / "settings.json") is not None


def declared(path: Path) -> object:
    """The entry `lem` of a file's `extraKnownMarketplaces`; None when it has none."""
    extra = table(path).get("extraKnownMarketplaces")
    return extra.get(MARKET) if isinstance(extra, dict) else None


def sources(scope: Scope) -> tuple[object, ...]:
    """The source of each entry the scope's items can come from: the machine's known entry
    `lem`, and the scope's own declaration."""
    claude = claude_home(os.environ)
    known = table(claude / "plugins" / "known_marketplaces.json").get(MARKET)
    own = scope.settings if scope.name in PROJECTS else claude / "settings.json"
    entries = (one for one in (known, declared(own)) if one is not None)
    return tuple(
        one.get("source") if isinstance(one, dict) else None for one in entries
    )


def held(scope: Scope, lem: str) -> str:
    """Why the scope's items stay, in the owner's words; empty when every source is Lem's."""
    found = sources(scope)
    if not found:
        return f"no source of the marketplace {MARKET} names Lem's own GitHub repository {lem}"
    others = tuple(
        dict.fromkeys(
            lems_source.said(one) for one in found if not lems_source.is_lems(one, lem)
        )
    )
    if not others:
        return ""
    if len(others) == 1:
        return f"the marketplace's source {others[0]} is not Lem's own GitHub repository {lem}"
    named = " and ".join(others)
    return (
        f"the marketplace's sources {named} are not Lem's own GitHub repository {lem}"
    )


def judged(plugins: Scopes, found: Scopes) -> Judged:
    """Which scopes' items go and which stay, before the owner's answer."""
    lem = lems_source.lems()
    scopes = dict.fromkeys((*plugins, *found))
    whys = {each: held(each, lem) for each in scopes}
    staying = next((each for each in plugins if whys[each]), None)
    if staying is not None:
        whys |= {each: behind(staying) for each in found if not whys[each]}
    return Judged(
        plugins=tuple(each for each in plugins if not whys[each]),
        markets=tuple(each for each in found if not whys[each]),
        kept=tuple(kept_of(whys, plugins, found)),
    )


def behind(staying: Scope) -> str:
    """Why a marketplace stays while an install of the plugin stays in `staying`."""
    return (
        f"the plugin {PLUGIN} stays in {staying.said}, and Lem removes no marketplace "
        f"{MARKET} while a plugin from it stays"
    )


def kept_of(whys: dict[Scope, str], plugins: Scopes, found: Scopes) -> Iterator[Kept]:
    """The items of each scope that has a reason to stay."""
    for scope, why in whys.items():
        plugin = scope in plugins
        market = scope in found
        if why:
            one = Kept(scope=scope, plugin=plugin, market=market, why=why)
            yield one


def removed(words: tuple[str, ...], scope: Scope, report: Report) -> bool:
    """Run `claude WORDS --scope S` in the scope's folder when the scope's sources, read again
    now, are still Lem's; whether the item went. A project's tracked settings file changes,
    which the owner commits."""
    called = (*words, "--scope", scope.name)
    line = shlex.join((PROGRAM, *called))
    with report.step(line, f"the owner runs {line} in {scope.folder}"):
        if still_held(words, scope, report):
            return False
        ran_in(scope.folder, called)
        name = words[-1]
        report.gone(f"{name} from {scope.said}")
        if scope.name == PROJECT:
            report.owner(f"commit the change of {scope.settings}")
        return True
    return False


def still_held(words: tuple[str, ...], scope: Scope, report: Report) -> bool:
    """Whether the scope's sources, read again now, keep the item of `words`, which is then
    said as kept: a settings file may have changed since the list."""
    why = held(scope, lems_source.lems())
    if why:
        plugin = words == UNINSTALL
        market = not plugin
        kept = Kept(scope=scope, plugin=plugin, market=market, why=why)
        report.stays(kept.told)
    return bool(why)


def ran_in(folder: Path, words: tuple[str, ...]) -> None:
    """One `claude` call; refused when there is no `claude` or the call fails."""
    fence.inside_test_root(folder)
    program = shutil.which(PROGRAM)
    line = " ".join((PROGRAM, *words))
    if program is None:
        raise Refusal(
            "uninstall-claude",
            f"there is no claude on the PATH to run {line}",
            "the owner puts Claude Code's claude on the PATH",
        )
    try:
        ran = subprocess.run(
            (program, *words),
            cwd=folder,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=WAIT,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        raise Refusal(
            "uninstall-claude",
            f"{line} did not end in {WAIT} s in {folder}",
            f"the owner runs {line} in {folder}",
        ) from error
    if ran.returncode:
        said = (ran.stderr or ran.stdout).decode(errors="replace").strip()
        raise Refusal(
            "uninstall-claude",
            f"{line} failed in {folder}: {said}",
            f"the owner reads what {line} says in {folder}",
        )
