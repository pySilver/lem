"""A short call of a program, started by the system's `posix_spawn` and not by a copy of the
calling process. It serves the short reads alone: every `agtermctl` call (`agterm_process.py`),
the git calls that only read the local repository (`adapters/git_cli_reads.py`), and the
Inbox's status command (`addons/inbox/door.py`). Of the 11,247 children the board's server made
in an hour with 40 timed cases, 7,469 were `agtermctl` and 3,072 `git`, nearly all of them reads
(the kit of task lighter-board-server, window after-hour-2, 2026-12-12). A git call that writes
or reaches a remote never comes here (`git_cli_shell.forked`).

`subprocess` starts a child with `fork` whenever it must close every descriptor the child would
inherit, and `fork` copies the page tables of the whole process: in a process of 240 MB that cost
3.25 ms of the parent's CPU and 1.5 to 1.7 ms of the child's for each call, against 0.20 ms and
0.75 to 0.78 ms with `posix_spawn` (`/usr/bin/true`, 50 and 100 calls, the same day). It takes
`posix_spawn` only when the program is named by its path and the child keeps the descriptors it
inherits, so the program is found here on the call's `PATH`, as `exec` would find it, and the
child is started with `close_fds` off. Python makes every descriptor it opens one that no child
inherits, but on macOS a pipe or a socket is made first and marked after (the system has no
`pipe2`), so a child started between the two would hold it. Each start of this module takes one
lock around the making of its pipes and the start of its child, so no call of it gives its pipes
to another's child. A descriptor that other code of the process makes in that moment can still
reach a child, which holds it open until the child ends; the child's own time limit bounds that:
30 s for `agtermctl` (`agterm_ctl.TIMEOUT`), 10 s for the Inbox's status (`door.SECONDS`), and
`git_cli_shell.TIMEOUT` for a git read of the local repository. A
program found nowhere on the `PATH` goes to `subprocess` by its name, which fails as before.

Standard library only: the Stop hook's agterm call runs it too (`agterm_process.py`).
"""

import os
import shutil
import subprocess
import threading
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

# One start at a time: the pipes of one call are marked before another call's child starts.
STARTS = threading.Lock()


def found(program: str, environ: Mapping[str, str]) -> str:
    """The path of `program` on the `PATH` of `environ`, as `exec` would find it: the first
    file there that may run; `program` itself when none is found."""
    folders = os.pathsep.join(os.get_exec_path(dict(environ)))
    return shutil.which(program, path=folders) or program


def run(
    words: Sequence[str],
    *,
    environ: Mapping[str, str],
    given: str | bytes | None,
    text: bool,
    timeout: float | None,
) -> subprocess.CompletedProcess:
    """Run `words` with the environment `environ`, `given` on its standard input (nothing with
    none), and its output and errors kept, as `subprocess.run` with `capture_output` would; a
    child that runs past `timeout` is killed, and `TimeoutExpired` raised."""
    piped = subprocess.DEVNULL if given is None else subprocess.PIPE
    with STARTS:
        child = subprocess.Popen(
            list(words),
            executable=found(words[0], environ),
            env=dict(environ),
            stdin=piped,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=text,
            close_fds=False,
        )
    with child:
        try:
            out, err = child.communicate(given, timeout=timeout)
        except subprocess.TimeoutExpired:
            child.kill()
            raise
    return subprocess.CompletedProcess(list(words), child.returncode, out, err)
