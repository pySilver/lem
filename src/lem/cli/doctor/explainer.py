"""The row of the skill `plannotator-visual-explainer`, found only where Claude Code reads a skill:
the `skills` folder of Claude Code's own folder (`CLAUDE_CONFIG_DIR`, else `~/.claude`), the
repository's `.claude/skills`, and a plugin that carries it and that this repository gets and
turns on.

It does not use `skill_row` of `lem.cli.doctor.skills`: that row also reads `~/.agents/skills`,
which Claude Code does not read, and Claude Code's folder of plugins, where a plugin that is off
still has its files. A copy only in `~/.agents/skills`, where the skills tool installs it, is
named in the row with the line that links it into Claude Code's skills folder and the line that
removes that link. The row only reads; it writes no file.
"""

import shlex
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.adapters.claude_plugin import claude_home
from lem.cli.doctor import plannotator_words as words
from lem.cli.doctor import plugins
from lem.cli.doctor.checkouts import roots
from lem.cli.doctor.skills import SKILL, SKILLS, carries

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look
    from lem.cli.doctor.row import Row

SHARED = Path(".agents") / SKILLS
# The keys of the plugins that carry the skill: those turned on here, and those turned off.
type Turned = tuple[list[str], list[str]]


def shown(path: Path, home: Path) -> str:
    """`path` as a shell word, `~/...` when it is in `home`."""
    if path.is_relative_to(home):
        return f"~/{shlex.quote(str(path.relative_to(home)))}"
    return shlex.quote(str(path))


def held(folder: Path) -> bool:
    """Whether the skills folder `folder` holds the skill."""
    return (folder / words.SKILL_NAME / SKILL).is_file()


def in_folders(look: Look, here: tuple[Path, ...]) -> str | None:
    """The skill's folder in Claude Code's own skills folder or in a repository's."""
    own = claude_home(look.environ) / SKILLS
    folders = (own, *(root / ".claude" / SKILLS for root in here))
    found = next(filter(held, folders), None)
    return None if found is None else str(found / words.SKILL_NAME)


def carriers(look: Look, here: tuple[Path, ...]) -> Turned:
    """The plugins this repository gets that are the skill or carry it: those Claude Code's
    settings turn on here, and those they turn off."""
    root = here[0] if here else None
    on: list[str] = []
    off: list[str] = []
    for install in plugins.reaching(plugins.installs(look.home), here):
        if install.name != words.SKILL_NAME and not carries(install, words.SKILL_NAME):
            continue
        turned = on if plugins.enabled(install.key, look.home, root) else off
        turned.append(install.key)
    return on, off


def link_words(look: Look) -> tuple[str, str, str]:
    """The copy in `~/.agents/skills`, the line that links it into Claude Code's skills folder,
    and the line that removes that link."""
    shared = shown(look.home / SHARED / words.SKILL_NAME, look.home)
    target = claude_home(look.environ) / SKILLS / words.SKILL_NAME
    link = shown(target, look.home)
    return shared, f"ln -s {shared} {link}", f"rm {link}"


def missing(look: Look, off: list[str]) -> Row:
    """The row of a skill Claude Code does not load: the link of a copy in `~/.agents/skills`,
    else the install and the link."""
    plugin = (
        f"; the plugin {off[0]} carries it, and the settings turn it off here"
        if off
        else ""
    )
    shared, linked, unlinked = link_words(look)
    if held(look.home / SHARED):
        return msgspec.structs.replace(
            words.EXPLAINER,
            detail=f"only in {shared}, where Claude Code does not read a skill{plugin}",
            without_it=words.LINK_IT,
            line=linked,
            lines=(linked, unlinked),
        )
    return msgspec.structs.replace(
        words.EXPLAINER,
        detail=f"in no folder Claude Code reads a skill from{plugin}",
        without_it=words.ADD_IT,
        line=words.ADD_SKILL,
        lines=(words.ADD_SKILL, linked),
    )


def explainer_row(look: Look) -> Row:
    """Where Claude Code loads the skill from, if it loads it."""
    here = roots(look.folder)
    found = in_folders(look, here)
    on, off = carriers(look, here)
    if found is None and on:
        found = f"the plugin {on[0]}"
    if found is None:
        return missing(look, off)
    return msgspec.structs.replace(words.EXPLAINER, found=True, detail=found)
