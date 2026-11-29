"""The refusals of a checkout whose origin is not a repository GitHub shows: one whose origin is
not on GitHub at all, and one whose origin names a repository GitHub does not know, which the
forge and the GitHub tracker both give. Each fix gives the command that points origin elsewhere,
its path quoted for the shell.
"""

import re
import shlex
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    import subprocess
    from pathlib import Path

# What gh says when GitHub has no repository of the name it was given, or the login cannot see
# it (gh 2.101.0, the two-mac-trial's `lem.log` on the Mac mini, 2026-11-27).
UNKNOWN = re.compile(r"could not resolve to a repository", re.IGNORECASE)
# Why the forge needs origin on GitHub.
LANDS = "a task ends as a GitHub pull request, the one way Lem lands"


def unknown(ran: subprocess.CompletedProcess[str]) -> bool:
    """Whether gh's words of a call say that GitHub does not know the repository."""
    return UNKNOWN.search(f"{ran.stderr}\n{ran.stdout}") is not None


def not_github(checkout: Path) -> Refusal:
    """A task ends as a GitHub pull request, the one way Lem lands: origin must be there."""
    where = shlex.quote(str(checkout))
    return Refusal(
        "not-github",
        f"origin of {checkout} is not a repository on GitHub, or there is none: {LANDS}",
        f"point origin at the repository on GitHub (git -C {where} remote set-url origin "
        "git@github.com:OWNER/REPO.git), push the base there, then run the step again",
    )


def unknown_repo(checkout: Path, named: str, needs: str = LANDS) -> Refusal:
    """Origin names `named` on GitHub, and GitHub answers that it knows no such repository;
    `needs` says what Lem asks of it. That a private repository the login cannot read gets
    the same words is untested, so the why names both."""
    where = shlex.quote(str(checkout))
    return Refusal(
        "unknown-repo",
        f"GitHub does not know the repository {named} that origin of {checkout} names, or "
        f"the owner's gh login cannot see it: {needs}",
        f"create {named} on GitHub, or point origin at a repository GitHub knows (git -C "
        f"{where} remote set-url origin git@github.com:OWNER/REPO.git), then run it again",
    )
