"""The row of Plannotator's plugin of Claude Code, `plannotator@plannotator`, installed and on in
the repository of the call (`docs/plans/2026-12-04-questions-on-plannotator.md`, "Who sends").

A task's session sends its own question to the Inbox, and the owner's reply comes back into
that session only through this plugin: it sets `PLANNOTATOR_SESSION_TAG` in each command the
session runs, which files `lem ask put`'s message under the session, and it wakes the session
with his reply (`plannotator inbox --help`, "Connecting yourself" and "Where replies go",
0.29.17). The row reads Claude Code's list of plugins and its settings, and writes nothing.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.adapters import claude_installs
from lem.adapters.claude_checkouts import roots
from lem.cli.doctor.row import REQUIRED, Row

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look

KEY = "plannotator@plannotator"
INSTALL = f"claude plugin install {KEY}"
MARKETPLACE = "claude plugin marketplace add backnotprop/plannotator"

PLUGIN = Row(
    name=f"{KEY} plugin",
    need=REQUIRED,
    found=False,
    detail=None,
    used_for=(
        "Plannotator's plugin of Claude Code: a task's session sends its question to the "
        "Plannotator Inbox as itself, and the owner's reply there comes back into that session"
    ),
    without_it=(
        "the owner's reply in the Inbox does not come back to the session that asked: the "
        f"owner runs `{MARKETPLACE}` and `{INSTALL}`, then starts Claude Code again"
    ),
    guide="https://plannotator.ai/inbox/",
    line=INSTALL,
    lines=(MARKETPLACE, INSTALL),
)


def plugin_row(look: Look) -> Row:
    """Whether Claude Code has the plugin, and turns it on in the repository of the call."""
    here = roots(look.folder)
    root = here[0] if here else None
    found = [
        one
        for one in claude_installs.reaching(claude_installs.installs(look.home), here)
        if one.key == KEY
    ]
    if not found:
        return msgspec.structs.replace(
            PLUGIN, detail="Claude Code has not installed it"
        )
    if not claude_installs.enabled(KEY, look.home, root):
        return msgspec.structs.replace(
            PLUGIN,
            detail="installed, and Claude Code's settings turn it off here",
            without_it=(
                "the owner's reply in the Inbox does not come back to the session that asked: "
                f"the owner turns {KEY} on in Claude Code (/plugin), then starts it again"
            ),
            line=None,
            lines=(),
        )
    version = found[0].version or "of no version"
    return msgspec.structs.replace(
        PLUGIN, found=True, detail=f"installed, {version}, and on", line=None, lines=()
    )
