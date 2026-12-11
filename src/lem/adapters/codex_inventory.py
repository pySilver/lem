"""Codex skill discovery and the tools advertised by the owner's Inbox connection."""

from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.adapters import codex_server
from lem.kernel.errors import Refusal
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Mapping


class Skill(Frozen, frozen=True, kw_only=True):
    """A skill visible to this project, with its effective enablement."""

    name: str
    path: str
    enabled: bool


class Folder(Frozen, frozen=True, kw_only=True):
    """The skills for one requested working directory."""

    skills: tuple[Skill, ...]


class Skills(Frozen, frozen=True, kw_only=True):
    """The native result of skills/list."""

    folders: tuple[Folder, ...] = msgspec.field(name="data")


class Server(Frozen, frozen=True, kw_only=True):
    """Only publicly advertised tools identify a functioning connection."""

    name: str
    tools: dict[str, msgspec.Raw]


class Servers(Frozen, frozen=True, kw_only=True):
    """The native result of the filtered mcpServerStatus/list request."""

    entries: tuple[Server, ...] = msgspec.field(name="data")


def inventory(cwd: Path, environ: Mapping[str, str]) -> dict[str, str]:
    """The effective skills of the target directory, including enabled plugin skills, each
    by the name Codex gives it. A skill of a plugin that is off, or a skill turned off, is not
    in it: Codex does not load it."""
    try:
        listed = skills_at(cwd, environ)
    except (OSError, msgspec.DecodeError) as error:
        raise Refusal(
            "codex-skills-unreadable",
            str(error),
            "the owner checks the skills in the project's Codex session",
        ) from error
    return {
        entry.name: str(Path(entry.path).parent)
        for folder in listed.folders
        for entry in folder.skills
        if entry.enabled
    }


def folder_of(skills: Mapping[str, str], name: str) -> str | None:
    """The folder of the skill `name` in `skills`: one of that name, else one that a plugin
    carries, which Codex names `PLUGIN:NAME` (`revmux:revmux` of the plugin `revmux@revmux`,
    codex-cli 0.177.1, read on 2026-12-11)."""
    carried = sorted(key for key in skills if key.endswith(f":{name}"))
    named = (name, *carried)
    return next((skills[key] for key in named if key in skills), None)


def inbox(cwd: Path, environ: Mapping[str, str]) -> bool:
    """Check the target server's actual published tools without sending a message."""
    try:
        return provides(
            cwd, environ, "plannotator-inbox", {"read_thread", "send_message"}
        )
    except (OSError, msgspec.DecodeError) as error:
        raise Refusal(
            "codex-inbox-unreadable",
            str(error),
            "the owner checks the Plannotator Inbox connection in Codex",
        ) from error


def provides(
    cwd: Path,
    environ: Mapping[str, str],
    name: str,
    tools: set[str],
) -> bool:
    """Ask for one server by name. Other servers cannot satisfy its tool check."""
    arguments: dict[str, object] = {"serverName": name, "detail": "toolsAndAuthOnly"}
    listed = servers_at(cwd, environ, arguments)
    return any(
        server.name == name and tools <= server.tools.keys()
        for server in listed.entries
    )


def skills_at(cwd: Path, environ: Mapping[str, str]) -> Skills:
    """Decode the native effective skill inventory."""
    answer = codex_server.query(cwd, environ, "skills/list", {"cwds": [str(cwd)]})
    return msgspec.json.decode(answer, type=Skills)


def servers_at(
    cwd: Path, environ: Mapping[str, str], arguments: codex_server.Arguments
) -> Servers:
    """Decode the effective tools that Codex discovered for one server."""
    answer = codex_server.query(cwd, environ, "mcpServerStatus/list", arguments)
    return msgspec.json.decode(answer, type=Servers)
