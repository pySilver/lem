"""The file of the standing texts a task's session on Claude Code starts with in its system
prompt, which the launch line names with `--append-system-prompt-file` (`claude_launch`).

The file is the header of `HEADER`, filled with the release and the root of the Lem that opens
the session, then the three texts of `TEXTS` from that root, each under one line that names its
path from the root. It names no task, no path of a task and no time, so every task session of one
release and one root gets the same bytes, and Claude Code's cache keeps one entry for them.

It lives in Lem's home folder, which outlives an update (`brew upgrade` removes the folder of the
release before, `kernel.paths.replaced`), so a launch line that agterm runs again after an update
still finds its file. Its name is the release and a digest of its bytes, so a checkout's texts of
the same version number never take the installed release's name. A launch writes the file only
when no file has its name, by a link that only one writer wins (`kernel.files.publish`); each
launch after the first reads the texts, finds the file and writes nothing. No file of the folder
is ever removed: an open task's saved launch line names its file across releases.
"""

import re
from typing import TYPE_CHECKING

from lem.hooks import versions
from lem.kernel import files
from lem.kernel.errors import Fault

if TYPE_CHECKING:
    from pathlib import Path

# The header's template, whose only fields are `{release}` and `{root}`.
HEADER = "skills/lem/harness/claude-code/system-prompt.md"
# The standing texts, in the order a task session reads them, from the root.
TEXTS = (
    "skills/lem/SKILL.md",
    "skills/lem/harness/claude-code.md",
    "skills/lem/prompts/session.md",
)
# The folder of the files, in Lem's home folder.
FOLDER = "system-prompts"
# How many hex digits of the bytes' sha256 the file's name keeps.
DIGITS = 12
# The line above each text, which names its path from the root.
LINE = "===== {name} =====\n"
# A release that can stand in a file's name.
RELEASE = re.compile(r"[0-9A-Za-z][0-9A-Za-z.+-]*")


def file_of(root: Path, home: Path) -> Path:
    """The file of the standing texts of `root` in Lem's home folder `home`, written when no
    file has its name."""
    release = release_of(root)
    body = body_of(root, release)
    digest = files.digest(body)[:DIGITS]
    path = home / FOLDER / f"{release}-{digest}.md"
    if not path.is_file():
        files.publish(path, body)
    return path


def release_of(root: Path) -> str:
    """The release of the plugin's files at `root`, by its manifest."""
    release = versions.version_of(str(root))
    if RELEASE.fullmatch(release) is None:
        raise Fault(
            f"the release of Lem's files at {root} is {release!r}, which names no file of "
            "the standing texts: the owner installs Lem again"
        )
    return release


def body_of(root: Path, release: str) -> bytes:
    """The bytes of the file: the header, filled with `release` and `root`, then each text
    under the line that names its path."""
    header = text_of(root, HEADER).format(release=release, root=root)
    parts = [ended(header), *(part_of(root, name) for name in TEXTS)]
    return "".join(parts).encode()


def part_of(root: Path, name: str) -> str:
    """The text `name` of Lem's files at `root`, after a blank line and the line that names
    it."""
    named = LINE.format(name=name)
    return f"\n{named}\n{ended(text_of(root, name))}"


def text_of(root: Path, name: str) -> str:
    """The text of the file `name` of Lem's files at `root`."""
    path = root / name
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise Fault(
            f"{path} of Lem's files does not read ({error}): the owner installs Lem again"
        ) from error


def ended(text: str) -> str:
    """`text` with one line end at its end."""
    stripped = text.rstrip("\n")
    return f"{stripped}\n"
