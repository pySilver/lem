"""The row of the skill `plannotator-visual-explainer`, found only where Claude Code reads a skill,
by the one rule that `lem land explainer`, the board server, and the stops of `lem decisions
breaker` and `lem task plan-waits` (`app/tasks/stop_page.py`) read too
(`adapters/claude_skill.py`): the `skills` folder of Claude Code's own folder
(`CLAUDE_CONFIG_DIR`, else `~/.claude`), the repository's `.claude/skills`, and a plugin that
carries it and that this repository gets and turns on.

It does not use `skill_row` of `lem.cli.doctor.skills`: that row also reads `~/.agents/skills`,
which Claude Code does not read, and Claude Code's folder of plugins, where a plugin that is off
still has its files. A copy only in `~/.agents/skills`, where the skills tool installs it, is
named in the row with the line that links it into Claude Code's skills folder and the line that
removes that link; a skill in no folder, with the one line that installs it for Claude Code. The
row is required: a task stops before each page that needs the skill. It only reads; it writes no
file.
"""

import shlex
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.adapters import claude_skill
from lem.adapters.claude_plugin import claude_home
from lem.cli.doctor import plannotator_words as words

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look
    from lem.cli.doctor.row import Row

SHARED = Path(".agents") / claude_skill.SKILLS


def shown(path: Path, home: Path) -> str:
    """`path` as a shell word, `~/...` when it is in `home`."""
    if path.is_relative_to(home):
        return f"~/{shlex.quote(str(path.relative_to(home)))}"
    return shlex.quote(str(path))


def link_words(look: Look) -> tuple[str, str, str]:
    """The copy in `~/.agents/skills`, the line that links it into Claude Code's skills folder,
    and the line that removes that link."""
    shared = shown(look.home / SHARED / words.SKILL_NAME, look.home)
    target = claude_home(look.environ) / claude_skill.SKILLS / words.SKILL_NAME
    link = shown(target, look.home)
    return shared, f"ln -s {shared} {link}", f"rm {link}"


def missing(look: Look, off: tuple[str, ...]) -> Row:
    """The row of a skill Claude Code does not load: the link of a copy in `~/.agents/skills`,
    else the install and the link."""
    plugin = (
        f"; the plugin {off[0]} carries it, and the settings turn it off here"
        if off
        else ""
    )
    shared, linked, unlinked = link_words(look)
    if claude_skill.held(look.home / SHARED, words.SKILL_NAME):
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
    )


def explainer_row(look: Look) -> Row:
    """Where Claude Code loads the skill from, if it loads it (`adapters/claude_skill.py`)."""
    found = claude_skill.found(look.environ, look.home, look.folder, words.SKILL_NAME)
    if found.place is None:
        return missing(look, found.off)
    return msgspec.structs.replace(words.EXPLAINER, found=True, detail=found.place)
