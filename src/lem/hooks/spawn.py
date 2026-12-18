"""A short call of a program, started by the system's `posix_spawn` and not by a copy of the
calling process. It serves the short reads alone: every `agtermctl` call (`agterm_process.py`),
the git calls that only read the local repository (`adapters/git_cli_reads.py`), and the
Inbox's status command (`addons/inbox/door.py`). Of the 11,247 children the board's server made
in an hour with 40 timed cases, 7,469 were `agtermctl` and 3,072 `git`, nearly all of them reads
(the kit of task lighter-board-server, window after-hour-2, 2026-12-12). A git call that writes
or reaches a remote never comes here (`git_cli_shell.forked`).

`fork` copies the parent's page tables. For `posix_spawn`, find the program on PATH
and turn off `close_fds`. On macOS a pipe exists briefly before Python marks it
private. Lock pipe creation and child start together so calls here never pass one
another's pipes to a child. A descriptor made elsewhere can still reach it, but
only for the child's time limit. The Stop hook needs the standard library alone.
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
