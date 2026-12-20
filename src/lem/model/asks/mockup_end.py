"""The end of a version's ask: the owner's answer to "Is the mockup right?" on a version of the
mockup (`Ask.mockup`), read by its own rule.

The ask has one `:::question` block with three options, "Change it", "It is right" and "Cancel
the task" (`form_fault`). He answers it only on its card in the Inbox, with one pick and his
notes in the same reply (`answer`): a pick of "It is right" or "Cancel the task" is that answer,
with any notes beside it, and "Change it" is that answer with his notes. "Change it" with no
note names nothing to change, so it answers nothing (`missing`), and neither do his words with
no pick nor a skip: Lem reads no option from his words by itself. The Inbox closed the card at
such an answer, so the take withdraws its question and marks the ask `put_again`, and the version
is to be put again until a later ask shows it (`again`), whatever restart comes between.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import picked

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.model.asks.answer_lines import Said
    from lem.model.asks.reading import Parsed
    from lem.records.asks import Ask

CHANGE = "Change it"
RIGHT = "It is right"
CANCEL = "Cancel the task"
OPTIONS = frozenset((CHANGE, RIGHT, CANCEL))
FORM = (
    "one `:::question` block whose options are `Change it`, `It is right` and `Cancel the task`, "
    "the three answers of a version of the mockup"
)
# Where he answers a version, as Lem's lines say it.
CARD = (
    f'he answers a version only on its card in the Inbox: one pick, "{CHANGE}", "{RIGHT}" or '
    f'"{CANCEL}", with his notes in the same reply'
)
# The line of a version's card on what counts (`stages/mockup.md`, step 3), and the one before it.
NOTE_LINE = "Only your reply on this card counts. “Change it” needs a note."
OLD_LINE = "Only your reply on this card counts. Pick one answer."
# What the session does with a version whose card a take withdrew, as Lem's lines say it.
AGAIN = (
    "put the version again with lem ask put {slug} --file FILE --mockup {mockup}, its ask file "
    f"with the line `{NOTE_LINE}` in place of `{OLD_LINE}` when it lacks it (on ask-words, cut "
    "other words of the ask as its fix says, and put it again), and tell him in one line that "
    f"{CARD}"
)


def form_fault(parsed: Parsed) -> str | None:
    """What the ask of a version, `parsed`, lacks of its one form (`FORM`), or None."""
    if len(parsed.blocks) != 1:
        return FORM
    block = parsed.blocks[0]
    labels = {picked.spaced(choice.label) for choice in block.choices}
    return None if block.block == "question" and labels == OPTIONS else FORM


def noted(notes: Iterable[str | None]) -> str | None:
    """His notes as one note, each apart from the next by a blank line; None with none."""
    kept = [one.strip() for one in notes if one and one.strip()]
    return "\n\n".join(kept) or None


def is_change(pick: picked.Pick) -> bool:
    """Whether `pick` is "Change it", its spaces aside, as the form's check compares labels."""
    return tuple(map(picked.spaced, pick.picked)) == (CHANGE,)


def answer(
    pick: picked.Pick | None, said: Said, words: str | None
) -> picked.Pick | None:
    """His answer on the version's card: his `pick`, read from the answer `said` the Inbox
    holds, with his notes in the same reply as its note, those of the answer's box first, then
    his own `words` in the reply that sent it; None when it answers nothing (`missing`)."""
    if pick is None:
        return None
    note = noted((said.text, said.note, words))
    if is_change(pick) and note is None:
        return None
    return replace(pick, note=note)


def missing(said: Said, pick: picked.Pick | None) -> str:
    """Why his answer `said` on the version's card, read as `pick`, answers nothing."""
    if said.skipped:
        return "he skipped it"
    if pick is None:
        words = said.other or said.text or ""
        return f"his words {words!r} pick no option"
    return f'"{CHANGE}" with no note names nothing to change'


def is_version(ask: Ask) -> bool:
    """Whether `ask` shows a version of the mockup to judge: it names one, and it is not the
    criteria's ask, which names the approved one (`Ask.criteria`)."""
    return ask.mockup is not None and ask.criteria is None


def again(ask: Ask, later: Iterable[Ask]) -> str | None:
    """The version `ask` shows when a take withdrew its card for an answer that answered nothing
    (`Ask.put_again`) and no ask of `later`, those after it, shows that version; else None."""
    if not (is_version(ask) and ask.put_again):
        return None
    shown = {one.mockup for one in later if is_version(one)}
    return None if ask.mockup in shown else ask.mockup


def attached(ask: Ask) -> tuple[str, ...]:
    """The version an ask of the Inbox attaches, by its path in the task's folder, whose top
    holds it; none for an ask of no version."""
    return () if ask.mockup is None else (ask.mockup,)
