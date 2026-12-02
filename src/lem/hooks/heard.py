"""The moment of the owner's last message on this Mac, for a pick by time
(`model/owner/pick.py`): on each prompt that is his, the `UserPromptSubmit` hook touches the
file `heard` in Lem's home folder, and its time of change is that moment. The file holds
nothing, and no history.

A prompt is his when he types it in a Claude Code session where the plugin loads, and when it is
his reply in the Plannotator Inbox, which Plannotator brings into the session that asked as a
prompt of its own. None of these is his: an agent's message or report (`Another Claude
session`), the end of a background command (`<task-notification>`), a reminder or a command's
output that Claude Code puts in a user turn, the launch line of a task's session (`Read BRIEF
and follow it.`), the other text an agent's machinery writes there, and any prompt of a session
that nobody attends (a scheduled job). A wake of Lem (`lem: SLUG WHY`) comes through the mailbox
hook as the feedback of a Stop hook, which fires no `UserPromptSubmit`. A program that types
into a pane is read as him: the hook cannot tell its keys from his. His Inbox reply that no live
session takes is touched by the board's server when it wakes the next session for it
(`addons/inbox/reconcile.py`).
"""

import os

from lem.hooks import marker, raw

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Mapping

NAME = "heard"
# What Claude Code or an agent's machinery puts into a user turn, by its first words.
MACHINE = (
    "<task-notification",
    "<system-reminder",
    "<local-command",
    "<command-",
    "[peer chat]",
    "[agterm mailbox",
    "Caveat:",
    "This session is being continued",
    "[Request interrupted",
    "Base directory for this skill",
    "Stop hook",
    "[SYSTEM",
    "Another Claude session",
)
# The stamp opens with no wait: never through a link, and a name that is no file (a FIFO with
# no reader) fails at once (`O_NONBLOCK`) instead of holding the prompt.
OPEN = os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK
# The first and the last words of the launch line of a task's session
# (`adapters/claude_launch.py`).
LAUNCH = ("Read ", " and follow it.")


def stamp(environ: Mapping[str, str], prompt: str) -> None:
    """Touch `heard` in Lem's home folder when `prompt` is his, in an attended session and a
    home folder this Lem made; nothing else."""
    if environ.get("CLAUDE_CODE_SESSION_ATTENDED") == "0" or not his(prompt):
        return
    home = marker.home_of(environ)
    if home is not None and marker.has(home):
        touch(home)


def touch(home: str) -> None:
    """Touch `heard` in Lem's home folder `home` with no wait; any failure is silent. The
    hook's stamp and the board's server, which takes his Inbox reply for a session that is
    gone, both touch it here."""
    try:
        descriptor = os.open(f"{home}/{NAME}", OPEN, raw.MODE)
    except OSError:
        return
    try:
        os.utime(descriptor)
    except OSError:
        return
    finally:
        os.close(descriptor)


def his(prompt: str) -> bool:
    """Whether `prompt` is a message of the owner: not empty, not the launch line of a task's
    session, and nothing the machinery of an agent wrote."""
    words = prompt.strip()
    if not words or words.startswith(MACHINE):
        return False
    opens, ends = LAUNCH
    launch = words.startswith(opens) and words.endswith(ends) and "\n" not in words
    return not launch
