"""Lem's plugin in Codex: installed and enabled at this app's release, and each of its hooks
trusted and on.

A Codex lead or planner runs in an agterm pane with the plugin, whose hooks write the task's
session line, send the owner's typed corrections and fence the test runs. The events are read
from the plugin's own `hooks/codex.json` of this app, so a row comes for each event the plugin
has. Codex says which plugins are installed (`codex plugin list --json`) and which hooks it runs,
with each one's trust (`hooks/list` of its app-server, `Look.codex_hooks`). Codex runs a hook
of a plugin only once the owner trusted it in its `/hooks` view, a step only Codex's own
interface takes; Lem writes none of Codex's files, and each row gives the owner's step.
"""

import json
from typing import TYPE_CHECKING

import msgspec

from lem.cli.doctor.row import Need, Row
from lem.hooks import versions
from lem.kernel import paths
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Iterator

    from lem.adapters.codex_plugins import Hook
    from lem.cli.doctor.look import Look

NAME = "Lem for Codex"
PROGRAM = "codex"
PLUGIN = "lem@lem"
# The trust of a hook that Codex runs: one the owner trusted, or one a managed setting brings.
RUNS = frozenset(("trusted", "managed"))
NO_CODEX = "codex is not on PATH: see the codex row"
USED_FOR = (
    "a Codex lead's session line, the owner's corrections and the fence of its tests"
)


class Listed(msgspec.Struct, frozen=True, kw_only=True, rename="camel"):
    """One plugin as `codex plugin list --json` prints it."""

    plugin_id: str
    installed: bool = False
    enabled: bool = False
    version: str = ""


class Plugins(msgspec.Struct, frozen=True, kw_only=True):
    """The installed plugins `codex plugin list --json` prints."""

    installed: tuple[Listed, ...] = ()


def install(release: str) -> str:
    """The line that installs Lem's plugin of `release` in Codex."""
    return (
        f"codex plugin marketplace add pySilver/lem --ref v{release} && "
        f"codex plugin add {PLUGIN}"
    )


def events() -> tuple[str, ...]:
    """The events of the plugin's hooks, as `hooks/codex.json` of this app names them."""
    path = paths.root() / "hooks" / "codex.json"
    try:
        named = json.loads(path.read_text(encoding="utf-8"))["hooks"]
    except (OSError, ValueError, KeyError) as error:
        raise Refusal(
            "codex-plugin-unreadable",
            f"cannot read the events of {path}: {error}",
            "the owner installs Lem again",
        ) from error
    return tuple(named)


def listed(look: Look) -> Listed | None:
    """Lem's plugin as Codex lists it; None when Codex lists no such plugin."""
    program = look.which(PROGRAM)
    ran = look.ran((str(program or PROGRAM), "plugin", "list", "--json"))
    if ran is None or ran.returncode:
        raise Refusal(
            "codex-unreadable",
            "`codex plugin list --json` did not answer",
            "the owner runs `codex plugin list --json` to see why, and lem doctor again",
        )
    try:
        plugins = msgspec.json.decode(ran.stdout, type=Plugins)
    except msgspec.DecodeError as error:
        raise Refusal(
            "codex-unreadable",
            f"`codex plugin list --json` printed no list Lem reads: {error}",
            "the owner runs `codex plugin list --json` to see why, and lem doctor again",
        ) from error
    return next((one for one in plugins.installed if one.plugin_id == PLUGIN), None)


def plugin_row(look: Look, need: Need) -> Row:
    """Whether Codex has Lem's plugin of this app's release, on."""
    release = versions.version_of(str(paths.root()))
    row = Row(
        name=NAME,
        need=need,
        found=False,
        detail=None,
        used_for=USED_FOR,
        without_it=(
            "a Codex lead starts with no Lem: the owner installs the plugin with the line of "
            "this row"
        ),
        line=install(release),
    )
    if look.which(PROGRAM) is None:
        return msgspec.structs.replace(row, detail=NO_CODEX, line=None)
    found = listed(look)
    if found is None or not found.installed:
        return msgspec.structs.replace(row, detail=f"Codex has no {PLUGIN}")
    said = f"{PLUGIN} {found.version}"
    if found.version != release:
        return msgspec.structs.replace(
            row,
            detail=f"{said}, and this Lem is {release}",
            line=f"codex plugin marketplace remove lem && {install(release)}",
        )
    if not found.enabled:
        return msgspec.structs.replace(
            row,
            detail=f"{said}, turned off",
            without_it="the owner opens /plugins in Codex and turns Lem on",
            line=None,
        )
    return msgspec.structs.replace(row, found=True, detail=said, line=None)


def hook_rows(look: Look, need: Need) -> tuple[Row, ...]:
    """One row for each event of the plugin's hooks."""
    return tuple(hook_row(look, need, event) for event in events())


def lems(look: Look, event: str) -> Iterator[Hook]:
    """The hooks of Lem's plugin that Codex lists for `event`."""
    wanted = event[:1].lower() + event[1:]
    for hook in look.codex_hooks:
        if hook.plugin_id == PLUGIN and hook.event_name == wanted:
            yield hook


def hook_row(look: Look, need: Need, event: str) -> Row:
    """Whether Codex runs each hook of Lem's plugin for `event`."""
    row = Row(
        name=f"{NAME}: {event} hook",
        need=need,
        found=False,
        detail=None,
        used_for=USED_FOR,
        without_it=(
            f"Codex skips Lem's {event} hook: the owner opens /hooks in Codex, and trusts "
            f"and turns on Lem's {event} hook there"
        ),
    )
    if look.which(PROGRAM) is None:
        return msgspec.structs.replace(row, detail=NO_CODEX, without_it=None)
    hooks = tuple(lems(look, event))
    if not hooks:
        return msgspec.structs.replace(
            row,
            detail=f"Codex lists no {event} hook of {PLUGIN}",
            without_it=(
                f"the owner installs Lem's plugin with the line of this row, then trusts "
                f"Lem's {event} hook in Codex's /hooks view"
            ),
            line=install(versions.version_of(str(paths.root()))),
        )
    states = [state(hook) for hook in hooks]
    return msgspec.structs.replace(
        row, found=set(states) == {"runs"}, detail=", ".join(states)
    )


def state(hook: Hook) -> str:
    """`runs` for a hook Codex runs, else its trust and whether it is off."""
    if hook.enabled and hook.trust_status in RUNS:
        return "runs"
    return hook.trust_status if hook.enabled else f"{hook.trust_status}, off"
