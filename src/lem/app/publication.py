"""Check public text and each outgoing commit. A later deletion leaves the earlier blob
on the remote. Report only the location and kind of a match, never its value.
"""

import re
from collections import Counter
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.git import Git

KEY = r"-----BEGIN (?:OPENSSH |RSA |EC |DSA |ENCRYPTED )?PRIVATE KEY-----"
QUOTED = re.compile(
    r"(?:/(?:Users|home)/[a-zA-Z0-9._-]+/"
    r"(?:Projects|Desktop|Documents|Downloads|Library|agent-routines|"
    r"\.ssh|\.config|\.claude|\.codex)/"
    r"|(?:\.claude/projects/|\.codex/sessions/)[\w.-]+/)[^\s\"'<>]*"
    rf"|{KEY}(?s:.*?)-----END [^-]*PRIVATE KEY-----"
    r"|\b(?:gh[pousr]_|github_pat_|sk-(?:ant-|proj-)?)[\w-]{30,}"
    r"|https?://[^/\s:]+:[^/\s@]+@"
)
# A lone header gives no safe end for an omission. Refuse it at the final check.
PRIVATE = re.compile(f"{KEY}|{QUOTED.pattern}")


def masked(text: str) -> str:
    """Mark omissions in a public rendering. The task keeps the original proof."""
    return QUOTED.sub("[private text omitted]", text)


def check_edit(before: str, after: str) -> None:
    """Leave existing lines on the forge alone. Check each extra copy as a new line."""
    held = Counter(before.replace("\r\n", "\n").split("\n"))
    rows = after.replace("\r\n", "\n").split("\n")
    for index, line in enumerate(rows):
        if held[line]:
            held[line] -= 1
            rows[index] = ""
    check("pull request edit", "\n".join(rows))


def check(location: str, text: str) -> None:
    """Refuse a local path, a transcript location or an apparent credential."""
    match = PRIVATE.search(text)
    if match is not None:
        line = text.count("\n", 0, match.start()) + 1
        raise Refusal(
            "private-text",
            f"{location}, line {line}, has a private path or a possible credential",
            "remove it from the public text and each outgoing commit that holds it. "
            "For an example, use a path such as /tmp/example. Run the checks again",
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
