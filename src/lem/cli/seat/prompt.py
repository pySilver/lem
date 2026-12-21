"""`lem seat prompt`: hold the task while the reviewer's agent waits at a prompt only the owner
answers, and end when it clears.

    lem seat prompt SLUG reviewer --pane-id TOKEN --said WORDS

It runs in the pair's session of a plan talk, in the background, and reads the reviewer's pane by
its stable token: its visible screen and its program, never a write into it
(`app/sessions/prompt_wait.py`). Its end is `ready`, `gone` or `cleared`; its `say` names the
task, the pane and the prompt, and asks no answer in a session.
"""

import time
from types import MappingProxyType
from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.sessions import here, prompt_wait
from lem.cli import place
from lem.kernel import clock
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope

# seconds between two looks, a guess, as `lem session wait`
EVERY = 10.0
ROLE = "reviewer"
# The line of each end, for the agent that waits and for the owner.
SAID = MappingProxyType(
    {
        "ready": (
            'The reviewer\'s prompt "{words}" is not on its pane now, and {slug} does not hold '
            "for it: read the pane again and take it as at the open."
        ),
        "gone": (
            'The reviewer\'s agent ended at its prompt "{words}", or its pane closed, and {slug} '
            "does not hold for it: open the same seat once more in the reviewer's pane."
        ),
        "cleared": (
            "The hold of {slug} on the reviewer's prompt \"{words}\" is no longer this wait's, "
            "and the task is {status}: the wait lifts nothing."
        ),
    }
)


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem seat prompt`."""

    slug: str
    role: str
    pane_id: str
    said: str
    every: float = EVERY


def run(call: Call) -> Envelope:
    """Wait at the reviewer's pane until its prompt clears, its agent ends, or the hold is no
    longer this wait's."""
    words = checked(call)
    bound = here.bound(place.folder())
    if not bound.caller:
        raise Refusal(
            "no-agterm-session",
            "this command runs in no session of agterm, so it has no reviewer's pane to read",
            "run it in the pair's session of the plan talk",
        )
    asked = prompt_wait.Asked(
        slug=call.slug,
        session=bound.caller,
        token=call.pane_id,
        words=words,
        every=call.every,
    )
    ended = prompt_wait.waited(bound, asked, time.sleep, clock.now)
    return here.enveloped(ended, said_of(ended, words))


def said_of(ended: prompt_wait.Ended, words: str) -> str:
    """The line of the wait's end, which names the task, the pane and the prompt."""
    line = SAID[ended.end]
    return line.format(words=words, slug=ended.task, status=ended.status)


def checked(call: Call) -> str:
    """The prompt's words, one line of text; refused for another role than the reviewer, and
    for a token or words that are empty."""
    if call.role != ROLE:
        raise Refusal(
            "role",
            f"{call.role} is no role whose agent's prompt holds the task: only the reviewer's",
            f"name the role {ROLE}",
        )
    words = call.said.strip()
    if not words or "\n" in words or not call.pane_id.strip():
        raise Refusal(
            "said",
            "--said is the prompt's words, one line of text, and --pane-id the reviewer "
            "pane's stable token",
            "give the words as the pane shows them, and the token mailbox-chat.py status "
            "prints as peerPane",
        )
    return words


COMMAND = click.Command(
    "prompt",
    params=[
        click.Argument(["slug"]),
        click.Argument(["role"]),
        click.Option(
            ["--pane-id"],
            required=True,
            help="the reviewer pane's stable token, its AGTERM_PANE_ID",
        ),
        click.Option(
            ["--said"],
            required=True,
            help="the words of the prompt on the reviewer's screen",
        ),
        click.Option(
            ["--every"],
            type=click.FLOAT,
            default=EVERY,
            hidden=True,
            help="seconds between two looks",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Hold the task while the reviewer's agent waits at a prompt only the owner answers.",
)
