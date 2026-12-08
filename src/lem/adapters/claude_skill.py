"""Where Claude Code loads a skill from, if it loads it: the `skills` folder of Claude Code's own
folder (`CLAUDE_CONFIG_DIR`, else `~/.claude`), the repository's `.claude/skills`, and a plugin
that carries it and that the repository gets and turns on. One rule for the row of `lem doctor`
(`cli/doctor/explainer.py`), `lem land explainer`, the board server's questions and the stops
of `lem decisions breaker` and `lem task plan-waits`, which all ask for the skill
`plannotator-visual-explainer`.

It does not read `~/.agents/skills`, which Claude Code does not read, nor Claude Code's folder of
plugins, where a plugin that is off still has its files. It only reads; it writes no file.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters import claude_installs
from lem.adapters.claude_checkouts import roots
from lem.adapters.claude_plugin import claude_home

if TYPE_CHECKING:
    from collections.abc import Mapping

SKILLS = "skills"
SKILL = "SKILL.md"
# The skill that makes the explainer page of a merge that is the owner's.
EXPLAINER = "plannotator-visual-explainer"


@dataclass(frozen=True, kw_only=True, slots=True)
class Found:
    """Where Claude Code loads the skill from (its folder, or `the plugin KEY`), None when it
    does not; and the plugins that carry it and that Claude Code's settings turn off here."""

    place: str | None
    off: tuple[str, ...] = ()


def held(folder: Path, name: str) -> bool:
    """Whether the skills folder `folder` holds the skill `name`."""
    return (folder / name / SKILL).is_file()


def carries(install: claude_installs.Install, name: str) -> bool:
    """Whether the folder of `install` holds the skill `name`."""
    if not install.folder:
        return False
    return held(Path(install.folder) / SKILLS, name)


def bears(install: claude_installs.Install, name: str) -> bool:
    """Whether `install` is the plugin `name`, or carries the skill `name` in its folder."""
    return install.name == name or carries(install, name)


def in_folders(
    environ: Mapping[str, str], name: str, here: tuple[Path, ...]
) -> str | None:
    """The skill's folder in Claude Code's own skills folder or in a repository's."""
    own = claude_home(environ) / SKILLS
    folders = (own, *(root / ".claude" / SKILLS for root in here))
    found = next((folder for folder in folders if held(folder, name)), None)
    return None if found is None else str(found / name)


def carriers(
    home: Path, name: str, here: tuple[Path, ...]
) -> tuple[list[str], list[str]]:
    """The plugins the repository of `here` gets that are the skill or carry it: those Claude
    Code's settings turn on here, and those they turn off."""
    root = here[0] if here else None
    reached = claude_installs.reaching(claude_installs.installs(home), here)
    keys = [one.key for one in reached if bears(one, name)]
    on = [key for key in keys if claude_installs.enabled(key, home, root)]
    return on, [key for key in keys if key not in on]


def found(
    environ: Mapping[str, str], home: Path, folder: Path, name: str = EXPLAINER
) -> Found:
    """Where Claude Code, started with `environ` by the user of `home`, loads the skill `name`
    in the repository that `folder` is in."""
    here = roots(folder)
    place = in_folders(environ, name, here)
    on, off = carriers(home, name, here)
    if place is None and on:
        place = f"the plugin {on[0]}"
    return Found(place=place, off=tuple(off))
