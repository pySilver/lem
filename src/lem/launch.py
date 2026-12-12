"""The launcher that `lem` and `lem-hook` start first: which Lem runs the words, this one or the
build of `main` (the plan fresh-lem-after-each-merge, task 2).

An installed app (its package holds `data`, the rule of `kernel.paths.root`) whose switch in Lem's
home folder says `main` replaces its own process with the command of the build that the link
`current` names, with the same words, so that every `lem` and every hook of this Mac runs the
newest whole build. `lem use ...` and `lem uninstall` always stay in the installed app: the way
back to the release must work while the build of `main` faults, and `uninstall` removes Lem's
home folder, the build too, which a process of that build would run from. A checkout never sends
its words on, so a worktree's `.venv/bin/lem` runs its own code, and a build of `main`, which is a
checkout, never starts itself again. When the switch says `main` and the build's command is not
there or does not run, `lem` refuses with the way back, and `lem-hook` runs the release's own
hook, since a hook never fails a session.

It runs before every command and every hook, so it imports `os`, `sys` and the modules of
`lem.hooks` it needs (`switch`, `raw`, `where`), which use the standard library only, alone (no
`typing` and no `json`, about 3 ms each on the owner's Mac, `python -X importtime`, 2026-12-11),
and the app's own modules only once it knows that they run here.
"""

import os
import sys

from lem.hooks import raw, switch, where

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

# The real path of this package folder: `src/lem` of a checkout, or `lem` of an installed app.
# The entries read it when they run, so that a case can name another.
PACKAGE = where.parent(os.path.realpath(__file__))
LEM = "lem"
HOOK = "lem-hook"
# The commands that stay in the installed app whatever the switch says.
KEPT = ("use", "uninstall")
REPO = "--repo"
# What the launcher does with the words: send them to the build, run them here, or refuse.
BUILD = "build"
HERE = "here"
REFUSE = "refuse"
NO_BUILD = "no-main-build"
# The variables that would make the build's Python import another install's package: a board
# server that a release started sets `PYTHONPATH` to the release's (`board/start.py`), and its
# children inherit it, so the build would run the release's launcher, which sends it on again.
FOREIGN = ("PYTHONPATH", "PYTHONHOME")


class Route:
    """Where the words go: `act` is `build` with the build's command in `path`, `here`, or
    `refuse` with the home folder whose build of `main` does not run in `path`."""

    __slots__ = ("act", "path")

    def __init__(self, act: str, path: str | None = None) -> None:
        """The route `act`, with its path."""
        self.act = act
        self.path = path

    def __repr__(self) -> str:
        """The route as a case's message shows it."""
        return f"Route({self.act!r}, {self.path!r})"


def words_of(argv: Sequence[str]) -> list[str]:
    """The command's words, past the root's `--repo PATH` or `--repo=PATH`."""
    words = list(argv)
    if words and words[0] == REPO:
        return words[2:]
    if words and words[0].startswith(f"{REPO}="):
        return words[1:]
    return words


def repo_of(argv: Sequence[str]) -> str | None:
    """The folder the root's `--repo PATH` or `--repo=PATH` names; None with neither."""
    if len(argv) > 1 and argv[0] == REPO:
        return argv[1]
    if argv and argv[0].startswith(f"{REPO}="):
        return argv[0].partition("=")[2]
    return None


def installed(package: str) -> bool:
    """Whether `package` is the package folder of an installed app: it holds `data`."""
    return raw.is_folder(f"{package}/data")


def kept(program: str, words: Sequence[str]) -> bool:
    """Whether the words stay in this app whatever the switch says."""
    if program != LEM:
        return False
    command = words_of(words)
    return bool(command) and command[0] in KEPT


def route(
    program: str, words: Sequence[str], environ: Mapping[str, str], package: str
) -> Route:
    """Where the words of `program` (`lem` or `lem-hook`) go, for the app whose package folder
    is `package`, on the switch of Lem's home folder of `environ`."""
    if not installed(package) or kept(program, words):
        return Route(HERE)
    home = switch.home(environ)
    if home is None or switch.runs(home) != switch.MAIN:
        return Route(HERE)
    build = switch.current_build(home)
    command = None if build is None else switch.command(build, program)
    if command is not None and runs(command):
        return Route(BUILD, command)
    return Route(HERE) if program == HOOK else Route(REFUSE, home)


def runs(command: str) -> bool:
    """Whether `command` is a file this process may run."""
    return os.access(command, os.X_OK) and not raw.is_folder(command)


def lem() -> None:
    """The entry `lem`: the build of `main` runs the words, or this app, or the refusal."""
    words = sys.argv[1:]
    routed = route(LEM, words, os.environ, PACKAGE)
    if routed.act == BUILD and routed.path is not None:
        replaced(routed.path, words)
        refused(f"{routed.path} did not start")
    if routed.act == REFUSE:
        current = switch.current(routed.path or "Lem's home folder")
        refused(f"{current} names no whole build whose `lem` runs")
    from lem.__main__ import main

    main()


def hook() -> None:
    """The entry `lem-hook`: the build of `main` answers the hook, else this app."""
    words = sys.argv[1:]
    routed = route(HOOK, words, os.environ, PACKAGE)
    if routed.act == BUILD and routed.path is not None:
        replaced(routed.path, words)
    from lem.hooks.main import main

    main()


def replaced(command: str, words: list[str]) -> None:
    """Replace this process with `command` and the same words, in its environment but for
    `FOREIGN`. A command that cannot start (a move removed it since the look) returns: `lem`
    then refuses, and `lem-hook` answers with this app's own hook."""
    try:
        os.execve(command, [command, *words], environment())
    except OSError:
        return


def environment() -> dict[str, str]:
    """This process's environment without `FOREIGN`."""
    told = dict(os.environ)
    for name in FOREIGN:
        told.pop(name, None)
    return told


def refused(what: str) -> None:
    """Print the refusal of a switch that says `main` with no build of `main` that runs, `what`
    says why, in the JSON envelope of `kernel.envelope`, and exit 1."""
    import json

    envelope = {
        "ok": False,
        "refusal": {
            "code": NO_BUILD,
            "why": (
                "the switch of Lem's home folder says that this Mac runs Lem's own build of "
                f"main, and {what}"
            ),
            "fix": (
                "the owner runs `lem use release` to run the Homebrew release, or "
                "`lem use main` to make the build of main again"
            ),
        },
    }
    sys.stdout.write(f"{json.dumps(envelope)}\n")
    sys.stdout.flush()
    sys.exit(1)
