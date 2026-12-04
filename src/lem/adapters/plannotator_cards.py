"""The Board's cards of the Plannotator port: `plannotator card create|move|say|list ... --json`,
each with `--project` the main checkout, and only once the Inbox runs
(`plannotator_inbox`)."""

from typing import TYPE_CHECKING

from lem.adapters.plannotator_inbox import InboxCalls
from lem.adapters.plannotator_run import decoded
from lem.ports.plannotator_cards import Card, CardList, CardReceipt

if TYPE_CHECKING:
    from lem.ports.plannotator_cards import Column, NewCard

CARD = "plannotator card"


def flagged(*pairs: tuple[str, str | None]) -> tuple[str, ...]:
    """Each flag and its value, for the values that are set."""
    return tuple(
        word for flag, given in pairs if given is not None for word in (flag, given)
    )


class CardCalls(InboxCalls):
    """Make a card, move it, say a line on it, list the cards."""

    def create(self, card: NewCard) -> Card:
        """A card for a task in the checkout's project."""
        given = flagged(
            ("--column", card.column),
            ("--say", card.say),
            ("--thread", card.thread_id),
            ("--key", card.key),
        )
        return self.carded("create", card.title, *given)

    def move(self, card_id: str, column: Column, say: str | None) -> Card:
        """The card in `column`, with the line `say` when there is one."""
        return self.carded("move", card_id, column, *flagged(("--say", say)))

    def say(self, card_id: str, text: str) -> Card:
        """A line of the agent's on the card."""
        return self.carded("say", card_id, text)

    def cards(self) -> CardList:
        """The project's cards."""
        return decoded(self.board("list"), CardList, f"{CARD} list")

    def carded(self, op: str, *args: str) -> Card:
        """The card as `card OP ARGS` gives it."""
        said = self.board(op, *args)
        return decoded(said, CardReceipt, f"{CARD} {op}").card

    def board(self, op: str, *args: str) -> str:
        """The output of `plannotator card OP ARGS --project CHECKOUT --json`."""
        flags = ("--project", str(self.checkout), "--json")
        return self.said("card", op, *args, *flags)
