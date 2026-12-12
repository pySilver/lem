"""The plugin of Lem's own build of `main`, which a task's session loads on a Mac that runs `main`
(the plan fresh-lem-after-each-merge, task 5).

On a Mac whose switch says `main` (`lem.hooks.switch`), `--plugin-dir` of every task's session
names the link `current`, not the build it names: Claude Code keeps the link as the plugin's root
(`CLAUDE_PLUGIN_ROOT`) and runs its hooks by the link's path (Claude Code 2.1.346 on the owner's
Mac, 2026-12-11, a `claude -p --plugin-dir LINK` probe), so a live session's hooks and each plugin
file it reads later follow the newest whole build, as its `lem` does through the launcher. A
plugin loaded with `--plugin-dir` takes the place of an installed plugin of the same name for that
session (code.claude.com/docs/en/plugins/loading, "Name conflicts", read 2026-12-11), so the link
holds also where the project enables `lem@lem`.

The commit is read from the same one resolve of the link as the check that it names a whole
build, so the launch line's `LEM_PLUGIN_COMMIT` and the build `--plugin-dir` reaches are one at
the launch. With the switch at `release`, or with no whole build behind `current`, there is no
plugin of `main`, and the plugin is chosen as on any other Mac.
"""

from dataclasses import dataclass
from pathlib import Path

from lem.hooks import switch


@dataclass(frozen=True, kw_only=True, slots=True)
class MainPlugin:
    """The plugin of Lem's own build of `main`: the link `current`, which `--plugin-dir`
    names, and the full commit of the whole build that link names now."""

    folder: Path
    commit: str


def of_main(home: Path) -> MainPlugin | None:
    """The plugin of Lem's own build of `main` in Lem's home folder `home`, when its switch says
    `main` and the link `current` names a whole build; None otherwise."""
    folder = str(home)
    if switch.runs(folder) != switch.MAIN:
        return None
    build = switch.current_build(folder)
    if build is None:
        return None
    link = Path(switch.current(folder))
    return MainPlugin(folder=link, commit=build.rpartition("/")[2])
