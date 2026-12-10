"""Find the explainer skill in a folder the configured session reads."""

from typing import TYPE_CHECKING

from lem.adapters import claude_skill, codex_inventory
from lem.app import seat_host

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path


def found(environ: Mapping[str, str], home: Path, folder: Path) -> claude_skill.Found:
    """Codex reports enabled skills from the project, the owner and installed plugins."""
    hosts = seat_host.selected(folder, environ)
    if hosts.session != "codex":
        return claude_skill.found(environ, home, folder)
    available = codex_inventory.inventory(folder, environ)
    return claude_skill.Found(place=available.get(claude_skill.EXPLAINER))
