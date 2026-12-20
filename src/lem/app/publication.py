"""Check public text and each outgoing commit. A later deletion leaves the earlier blob
on the remote. Report only the location and kind of a match, never its value.
"""

import re
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.git import Git

PRIVATE = re.compile(
    r"/(?:Users|home)/[a-zA-Z0-9._-]+/(?:Projects|Desktop|Documents|Downloads|Library|\.ssh)/"
    r"|(?:\.claude/projects/|\.codex/sessions/)[\w.-]+/"
    r"|-----BEGIN (?:OPENSSH |RSA |EC |DSA |ENCRYPTED )?PRIVATE KEY-----"
    r"|\b(?:gh[pousr]_|github_pat_|sk-(?:ant-|proj-)?)[\w-]{30,}"
    r"|https?://[^/\s:]+:[^/\s@]+@"
)


def check(location: str, text: str) -> None:
    """Refuse a local path, a transcript location or an apparent credential."""
    match = PRIVATE.search(text)
    if match is not None:
        line = text.count("\n", 0, match.start()) + 1
        raise Refusal(
            "private-text",
            f"{location}, line {line}, has a private path or a possible credential",
            "remove it from the public text and each outgoing commit that holds it, "
            "then run the checks on the corrected branch",
        )


def history(git: Git, where: Path, base: str, tip: str) -> None:
    """Check all commits outside the trusted base, including side branches and merges."""
    for message in git.bodies(where, base, tip):
        check(f"message of {message.sha}", message.body)
    for commit in git.commits(where, base, tip):
        added = git.additions(where, commit)
        location = f"additions of {commit.sha}"
        check(location, added)
        if "\0" in added:
            # ASCII paths can be interleaved with zero bytes in UTF-16 or UTF-32.
            check(location, added.replace("\0", ""))
