"""Whether an ask opens a page at the Mac or is one line in the terminal, told from the parts of
its file, never from the session's word (`docs/plans/2026-12-04-questions-on-plannotator.md`,
"The kind: a page or a line"); and whether a task is past the owner's yes, where a page must
hold the whole picture.

A line is a file of one block and nothing else that draws: a `:::question` whose choices are
exactly a bare `Yes` and a bare `No`, or one `:::question-text`; and no picture, no drawn fence,
no table. Every other file is a page: more than one block, a choice with a description or a
picture, any choice but a bare `Yes` and `No`, a picture or a chart. An ask put with an explainer
is a page whatever its file holds (`asked_kind`): a line says only its prompt in the session, so
the explainer the owner asked for would not reach him
(`docs/plans/2026-12-12-explainers-for-criteria-and-merge-only.md`, decision 4).
"""

from typing import TYPE_CHECKING

from lem.records.holds import OwnerHold

if TYPE_CHECKING:
    from lem.model.asks.blocks import Read
    from lem.model.asks.reading import Parsed
    from lem.records.asks import Kind
    from lem.records.task import Task

# The fences the Inbox and a page draw (`plannotator inbox --help`, "Fenced blocks in `body`
# that draw", 0.29.17), and Graphviz by its other name.
DRAWN = frozenset(("mermaid", "dot", "graphviz", "html", "svg"))
YES_NO = ("No", "Yes")
# The waits of the shape: a task under one of them is not past the owner's yes, whatever it
# approved before (a change of the criteria waits for his yes again).
SHAPE = frozenset(("interview", "criteria"))


def draws(parsed: Parsed) -> bool:
    """Whether the file holds a picture, a table or a fence that draws."""
    drawn = any(word in DRAWN for word in parsed.fences)
    return drawn or parsed.table or bool(parsed.pictures)


def bare_yes_no(block: Read) -> bool:
    """Whether the block is one pick of a bare `Yes` and a bare `No`."""
    labels = tuple(sorted(choice.label for choice in block.choices))
    described = any(choice.described for choice in block.choices)
    return block.block == "question" and labels == YES_NO and not described


def kind_of(parsed: Parsed) -> Kind:
    """`line` for one bare yes or no, or one question in words, with nothing that draws;
    `page` for every other file."""
    if len(parsed.blocks) != 1 or draws(parsed):
        return "page"
    block = parsed.blocks[0]
    plain = block.block == "question-text" or bare_yes_no(block)
    return "line" if plain else "page"


def asked_kind(parsed: Parsed, *, explainer: str | None) -> Kind:
    """The kind of an ask of the file `parsed` that names the explainer `explainer`: a page
    when it names one, else the file's kind (`kind_of`)."""
    return kind_of(parsed) if explainer is None else "page"


def past_yes(task: Task) -> bool:
    """Whether the task is past the owner's yes: an approval of its criteria on record, out of
    the shape, and no wait of the shape on it (`model/owner/after_yes.py` of Lem 0.4.19)."""
    hold = task.hold
    shaping = task.status == "shaping" or (
        isinstance(hold, OwnerHold) and hold.on in SHAPE
    )
    return bool(task.criteria.approvals) and not shaping
