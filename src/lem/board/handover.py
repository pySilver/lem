"""The hand-over of a board server to the install that should serve: the installed Lem after an
update replaced the server's own install (`replaced.py`), or, on a Mac with a switch in Lem's home
folder, the install the switch names (`install.unnamed`: the link `current` moved after a merge,
or `lem use` changed the switch).

Every LOOK seconds the server looks at its install. When an update replaced it, the server's
answer to `GET /api/server` says why. When it is replaced, or not the install the switch names,
the server waits for its own merges to end, then starts `lem serve ensure` of the installed Lem
once for each reason, as the serve hook does, with its output in the server's log; for a build of
`main` that is the first installed app's `lem` on its search path, whose launcher sends it to the
install the switch names (`replaced.successor`). That `ensure` stops this server and starts its
own. A stop that this server refused while a merge of it started after the look (`memory.Gate`)
is tried again at the first look after its merges end. With no installed Lem, or when that
`ensure` leaves this server as it is for another reason, the server says why in its log and keeps
serving what it can.

The look at the start (the plan fresh-lem-after-each-merge, task 4, decision 16 of its log): the
server asks once, as it starts and before its loops run, whether it is the install the switch
names, and each look asks again. While it is not, the server's gate refuses every merge, so a
server that a late `lem serve ensure` of another install started serves for a moment and runs no
merge, and hands over at its first look.
"""

import os
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from lem.board import install, replaced, start
from lem.board.duties.memory import MEMORY
from lem.board.turns import Turn
from lem.kernel import paths, release

if TYPE_CHECKING:
    from collections.abc import Mapping

# How often the server looks at its install, in seconds. A guess: often enough that few of its
# looks fail before the hand-over; each look reads a few files.
LOOK = 5.0
NAME = "the look at its install"
# The folder of the standard library this process imports from, which `os` is a module of.
STDLIB = Path(os.__file__).parent
# The variable `lem serve ensure` sets for the server it starts, which would make the installed
# Lem import the package of this server.
IMPORTS = "PYTHONPATH"


def launched(
    command: Path, home: Path, environ: Mapping[str, str]
) -> subprocess.Popen[bytes]:
    """Start `command serve ensure` in a session of its own, with no input, its output in the
    server's log, and the server's environment without its package on the import path."""
    told = {name: word for name, word in environ.items() if name != IMPORTS}
    with (home / start.LOG).open("ab") as log:
        return subprocess.Popen(
            [str(command), "serve", "ensure"],
            cwd="/",
            env=told,
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )


def say(line: str) -> None:
    """One line in the server's log."""
    sys.stderr.write(f"lem serve: {line}\n")


@dataclass(kw_only=True)
class Handover:
    """What the server started from, where it runs, and what it did so far: why its install
    is replaced now, which the server's answer says, the reasons it handed over for, those it
    found no installed Lem for, the `ensure` it started, while that runs, with its reason and
    the count of stops the server had refused when it started."""

    version: str
    commit: str | None
    package: Path
    stdlib: Path
    executable: Path
    home: Path
    environ: Mapping[str, str]
    why: str | None = None
    handed: set[str] = field(default_factory=set)
    unserved: set[str] = field(default_factory=set)
    child: subprocess.Popen[bytes] | None = None
    cause: str | None = None
    refused: int = 0

    def look(self) -> None:
        """One look: the end of the `ensure` it started, else the hand-over its install
        needs, once no merge of the server runs."""
        if self.child is not None:
            self.ended(self.child)
            return
        unnamed = install.unnamed(str(self.package), self.environ)
        MEMORY.named(unnamed)
        why = replaced.replaced(self.version, self.commit, self.package, self.stdlib)
        self.why = why
        if why is not None:
            self.handed_over(
                why, f"Lem's install of this board server was replaced: {why}"
            )
        elif unnamed is not None:
            said = f"this board server's install is not the one the switch names: {unnamed}"
            self.handed_over(unnamed, said)

    def handed_over(self, cause: str, said: str) -> None:
        """Start the installed Lem's `ensure` for `cause` once, after the server's merges."""
        if cause in self.handed or MEMORY.merges():
            return
        command = replaced.successor(self.package, self.executable, self.environ)
        if command is not None and command.is_file() and os.access(command, os.X_OK):
            self.handed.add(cause)
            self.cause = cause
            self.refused = MEMORY.gate.refused
            say(f"{said}. It hands over to `{command} serve ensure`")
            self.child = launched(command, self.home, self.environ)
        elif cause not in self.unserved:
            self.unserved.add(cause)
            where = "on its search path" if command is None else f"at {command}"
            say(
                f"{said}. No installed Lem is {where}, so this server keeps serving what "
                "it can: the owner installs Lem again, or runs `lem serve ensure`"
            )

    def ended(self, child: subprocess.Popen[bytes]) -> None:
        """Say once that the `ensure` it started ended and left this server; when this server
        refused its stop for a merge meanwhile, the next look after the merge tries again."""
        code = child.poll()
        if code is None:
            return
        self.child = None
        if MEMORY.gate.refused > self.refused and self.cause is not None:
            self.handed.discard(self.cause)
            say(
                f"the hand-over ended with status {code} while a merge of this server ran: "
                "it goes again at the first look after the server's merges end"
            )
            return
        say(
            f"the hand-over ended with status {code}, and this server still serves: "
            "the lines before this one say why"
        )


def watching(home: Path) -> Handover:
    """The hand-over of this process's install, read as the server starts, with the
    server's environment; the look at the start shuts the server's gate of merges while its
    install is not the one the switch names."""
    MEMORY.named(install.unnamed(str(paths.PACKAGE), os.environ))
    return Handover(
        version=release.running(),
        commit=install.commit_of(paths.PACKAGE),
        package=paths.PACKAGE,
        stdlib=STDLIB,
        executable=Path(sys.executable),
        home=home,
        environ=os.environ,
    )


def turn(held: Handover) -> Turn:
    """The look as a loop of the server's life: one every LOOK seconds."""
    return Turn(name=NAME, every=LOOK, step=held.look)
