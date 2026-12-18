"""A withdrawal that Plannotator refused for the owner's unsent pick.

Plannotator 0.29.42 refuses a plain `supersedes` of a question the owner picked and did not send,
and gives the id that replaces it on purpose (`model/asks/unsent_picks.py`). When the look's wait
of the question's key no longer stands (`rules.stands`: the task merged, its merge waits at a new
commit, its words changed), the server sends the withdrawal once more as that replace
(`payload.replacing`), and the question leaves his Inbox with his pick. When the wait still
stands (only its session changed, or its pull request now conflicts at the same commit), the
question stays with his pick: the entry keeps its own wait, which his reply wakes, and the look's
wait goes into `Entry.held`, so the next look keeps it and sends nothing more (`rules.action`). A
merge question kept on a conflict gets the conflict's note under it in the same call, under a key
of its own (`payload.held_note`); `held` is written only after the note's receipt, so a note that
fails goes again at the next look.

The server keeps no replace: each look sends the first withdrawal and builds the replace again
from the refusal it gets. A replace refused "since you asked" (his pick moved the question's
revision) needs no undo: the next look gets a fresh pick refusal, or the withdrawal goes. After a
lost receipt of a replace that went, the next look's withdrawal finds no open question and posts,
so the thread gets a second withdrawal message once
(`docs/plans/2026-12-18-unsent-pick-blocks-withdrawal.md`, decision 11).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.addons.inbox import payload, rules
from lem.kernel.errors import Refusal
from lem.model.asks import unsent_picks

if TYPE_CHECKING:
    from lem.addons.inbox.delivery import Delivery
    from lem.addons.inbox.messages import Payload
    from lem.addons.inbox.records import Entry, Look, Wait


def ended(
    delivery: Delivery, entry: Entry, look: Look, sent: Payload, why: str
) -> bool:
    """Whether the withdrawal `sent` of `entry`, refused with the words `why`, ended its
    question after all: True when a replace on purpose went; False, with no problem, when the
    owner's pick keeps the question on a wait that still stands; False, with the problem, for
    any other refusal, and for a failed replace or note."""
    found = unsent_picks.read(why, sent.supersedes)
    if found is None:
        delivery.problem(why)
        return False
    wait = rules.waiting(look, entry.wait.key)
    if wait is not None and rules.stands(entry.wait, wait):
        kept(delivery, entry, wait)
        return False
    try:
        delivery.service.send(payload.replacing(sent, found.refs), entry.wait.session)
    except Refusal as error:
        delivery.problem(error.why)
        return False
    return True


def kept(delivery: Delivery, entry: Entry, wait: Wait) -> None:
    """Keep the question of `entry` with the owner's pick, and its look's wait `wait` in
    `held`; for a merge question whose pull request now conflicts, after the conflict's note
    went under it."""
    if rules.conflicted(entry.wait, wait):
        try:
            noted(delivery, entry, wait)
        except Refusal as error:
            delivery.problem(error.why)
            return
    delivery.update(entry, replace(entry, held=wait))


def noted(delivery: Delivery, entry: Entry, wait: Wait) -> None:
    """Send the note of `wait`, as the server prepares it, under the question of `entry`."""
    note = delivery.prepare(wait).payload
    if note is None:
        return
    delivery.service.send(payload.held_note(entry, note, wait), wait.session)
