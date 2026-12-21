"""The body of the update's overlay, from what the update of Lem offers this Mac now
(`app/update/offer.py`).

The notes of each release newer than Lem's app, newest first, or, when only an install of its
plugin is behind, one line for each such install; then the commands of the plan in their order,
the installs it leaves, and the confirm "Update to NUMBER", which names the release and the
plan's digest that `lem update` checks at its start. With an app that is no Homebrew keg, or a
list of installs that does not read, the board runs no step: the body gives the commands to run
by hand and no confirm. Each list that did not read is named with why and the owner's next step,
above the steps by hand; when no install that read is behind, the body says that Lem cannot
tell.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.update.offer import Unknown
from lem.board.inputs.update import ByHand, Command, Kept, Note, Offered, Unread

if TYPE_CHECKING:
    from lem.app.update.offer import Offer
    from lem.kernel.envelope import Refused
    from lem.model.update.news import Install
    from lem.model.update.plan import Plan
    from lem.model.update.steps import Hand, Step

NOTHING = Offered(
    head="Lem is up to date",
    said=(
        "Each install of Lem on this Mac that the update takes is at the newest release "
        "the board knows of."
    ),
)
UNKNOWN = Offered(
    head="Lem cannot tell if it is up to date",
    said=(
        "No install of Lem that the board read is behind the newest release it knows of, "
        "but these did not read, so the board cannot tell about the installs they hold:"
    ),
)
RUNS = "The update runs these commands, in this order:"
BY_HAND = "Run these by hand, in this order:"
NO_KEG = (
    "Lem's app on this Mac is not installed with Homebrew, so the board runs no step. "
    f"{BY_HAND}"
)
NO_STEP = "The update has no step to run: each install behind is left as it is."
UNREAD = "The board cannot read every install of Lem, so it runs no step. These did not read:"


def offered(offer: Offer | Unknown | None) -> Offered:
    """The overlay's body for `offer`: None when the update offers nothing, `Unknown` when
    no install that read is behind and a list did not read."""
    if offer is None:
        return NOTHING
    if isinstance(offer, Unknown):
        return replace(UNKNOWN, unread=tuple(map(unread_of, offer.unread)))
    return ready(offer)


def ready(offer: Offer) -> Offered:
    """The overlay's body for an install behind: the notes, then the confirm, or the steps by
    hand when the board runs no step, under each list that did not read."""
    plan = offer.plan
    target = plan.target
    head = Offered(
        head=f"Lem {target} is ready",
        notes=tuple(
            Note(title=one.title, tag=one.tag, body=one.body)
            for one in offer.news.notes
        ),
        behind=tuple(map(behind_line, () if offer.news.notes else offer.news.behind)),
        left=tuple(
            Kept(name=one.name, why=one.why, command=one.command) for one in plan.left
        ),
    )
    if offer.unread:
        unread = tuple(map(unread_of, offer.unread))
        listed = replace(head, said=UNREAD, unread=unread)
        return by_hand(listed, plan, NO_KEG if plan.hand else BY_HAND)
    if plan.hand:
        return by_hand(head, plan, NO_KEG)
    if not plan.steps:
        return replace(head, said=NO_STEP)
    return replace(
        head,
        target=target,
        plan=offer.digest,
        steps_said=RUNS,
        steps=commands(plan),
        confirm=f"Update to {target}",
    )


def unread_of(refused: Refused) -> Unread:
    """A list that did not read: its why and the owner's next step, each a sentence."""
    return Unread(why=sentence(refused.why), fix=sentence(refused.fix))


def sentence(words: str) -> str:
    """`words` as a sentence: a capital first letter and a full stop."""
    said = words.strip().rstrip(".")
    first, rest = said[:1], said[1:]
    return f"{first.upper()}{rest}."


def by_hand(head: Offered, plan: Plan, said: str) -> Offered:
    """The body with the steps to take by hand in place of the confirm: the plan's own steps
    by hand (an app that is no keg), else its commands."""
    hand = tuple(map(hand_of, plan.hand))
    typed = tuple(map(typed_of, plan.steps))
    return replace(head, steps_said=said, hand=hand or typed)


def hand_of(one: Hand) -> ByHand:
    """A step of the plan to take by hand."""
    return ByHand(said=one.said, command=one.command)


def typed_of(step: Step) -> ByHand:
    """A command of the plan, to take by hand in its folder."""
    return ByHand(said=step.name, command=step.typed)


def commands(plan: Plan) -> tuple[Command, ...]:
    """The plan's commands, in their order, each as the owner types it."""
    return tuple(map(command_of, plan.steps))


def command_of(step: Step) -> Command:
    """A command of the plan, as the owner types it."""
    return Command(name=step.name, typed=step.typed)


def behind_line(one: Install) -> str:
    """An install of the plugin behind: `lem@lem for the user is at 0.4.32`."""
    if one.version is None:
        return f"{one.name} is behind, with no release Lem reads"
    return f"{one.name} is at {one.version}"
