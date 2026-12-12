"""How the `git` adapter runs git: one process for each call, in the folder named, with nothing
on its standard input and the environment of the call (`Place.environ`). A call that only reads
the local repository starts by `posix_spawn` (`hooks/spawn.py`); every other call, and every call
whose words `git_cli_reads.reads` does not know, starts with each descriptor of the process closed
in the child (`forked`), so that a long fetch or push holds no other call's pipe.

A call that git answers with an exit code the caller reads goes through `tried`; one that must
succeed goes through `said`, and a failure there raises `Unanswered` with git's own words.
"""

import subprocess
from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.adapters import git_cli_reads
from lem.hooks import spawn
from lem.ports.faults import Unanswered

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from pathlib import Path

# The longest a git call may take before it counts as no answer, in seconds: a fetch of a
# large repository on a slow link (unmeasured estimate).
TIMEOUT = 300
GIT = "git"
QUIET = "--quiet"
# How git opens the line that names its fault.
FAULTS = ("fatal:", "error:")
AIMED = frozenset(("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE"))


@dataclass(frozen=True, kw_only=True, slots=True)
class Shell:
    """The environment every git of this adapter runs with."""

    environ: Mapping[str, str]

    def tried(self, where: Path, *args: str) -> subprocess.CompletedProcess[str]:
        """`git -C WHERE ARGS`, whatever its exit code."""
        return self.started(where, args, text=True)

    def said(self, where: Path, *args: str) -> str:
        """The output of `git -C WHERE ARGS`, without its last line end; a failure is
        `Unanswered` with git's words."""
        ran = self.tried(where, *args)
        if ran.returncode:
            raise Unanswered(GIT, last_words(ran))
        return ran.stdout.rstrip("\n")

    def commit_at(self, where: Path, rev: str) -> str | None:
        """The commit `rev` names in `where`, or None when it names none."""
        ran = self.tried(where, "rev-parse", "--verify", QUIET, f"{rev}^{{commit}}")
        if ran.returncode:
            return None
        return ran.stdout.strip() or None

    def head(self, where: Path) -> str:
        """The commit HEAD of `where` is at."""
        found = self.commit_at(where, "HEAD")
        if found is None:
            raise Unanswered(GIT, f"{where} has no commit at HEAD")
        return found

    def raw(self, where: Path, *args: str) -> subprocess.CompletedProcess[bytes]:
        """`git -C WHERE ARGS` with its output as git wrote it, whatever its exit code: for a
        read in which a path may hold a byte that is not UTF-8."""
        return self.started(where, args, text=False)

    def started(
        self, where: Path, args: tuple[str, ...], *, text: bool
    ) -> subprocess.CompletedProcess:
        """`git -C WHERE ARGS` run to its end, by `posix_spawn` for a read
        (`git_cli_reads.reads`), else forked; `Unanswered` when it does not start or end in
        time."""
        words = (GIT, "-C", str(where), *args)
        start = spawn.run if git_cli_reads.reads(args) else forked
        try:
            return start(
                words, environ=own(self.environ), given=None, text=text, timeout=TIMEOUT
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            raise Unanswered(GIT, str(error)) from error

    def output(self, where: Path, *args: str) -> bytes:
        """The bytes git gives for `args`, or `Unanswered` with git's words."""
        ran = self.raw(where, *args)
        if ran.returncode:
            said = ran.stderr.decode(errors="replace").strip()
            raise Unanswered(GIT, said or f"git exited {ran.returncode}")
        return ran.stdout


def forked(
    words: Sequence[str],
    *,
    environ: Mapping[str, str],
    given: str | bytes | None,
    text: bool,
    timeout: float,
) -> subprocess.CompletedProcess:
    """Run `words` as `spawn.run` does, but by `subprocess`'s own start, which closes every
    descriptor of the process in the child: for a call that writes or reaches a remote."""
    return subprocess.run(
        list(words),
        input=given,
        capture_output=True,
        text=text,
        env=dict(environ),
        stdin=subprocess.DEVNULL if given is None else None,
        timeout=timeout,
        check=False,
    )


def own(environ: Mapping[str, str]) -> dict[str, str]:
    """The environment of a call, but what would aim git at another repository than the
    folder named."""
    return {name: word for name, word in environ.items() if name not in AIMED}


def all_words(said: str) -> str:
    """Git's words on one line, or "nothing" when it said nothing."""
    lines = (line.strip() for line in said.splitlines())
    return " / ".join(line for line in lines if line).rstrip(".") or "nothing"


def last_words(ran: subprocess.CompletedProcess[str]) -> str:
    """What git said of its fault, by `fault_words`: from its errors, else from its output."""
    return fault_words(ran.stderr or ran.stdout, ran.returncode)


def fault_words(said: str, code: int) -> str:
    """Git's last line, with its first `fatal:` or `error:` line before it when that is
    another line, joined by " / ": git names the fault first and its repair last (for a
    repository of another owner, its `safe.directory` line), so both stay; `git exited CODE`
    when it said nothing."""
    lines = [line.strip() for line in said.splitlines() if line.strip()]
    if not lines:
        return f"git exited {code}"
    last = lines[-1]
    first = next((line for line in lines if line.startswith(FAULTS)), last)
    return last if first == last else f"{first} / {last}"
