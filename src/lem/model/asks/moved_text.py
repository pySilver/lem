"""The text of a moved ask (`moved.py`): one message for the task, which asks in the owner's Inbox
what the session asked him (`docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`, task 2).

Under its title and one line that says why the questions are here, each ask it carries follows in
its order, as its stored text gives it: its first heading one level down, the line of its
explainer with the link he opens on his phone, and only the blocks of its questions that still
wait. Then the question of a request or an order hold, in the words of the hold's line, as a
block for his words. The text is read back as the Inbox reads it, and a text with another number
of question blocks than the questions it carries is refused.
"""

import re
from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.asks import explaining, inbox_blocks, reading

if TYPE_CHECKING:
    from lem.records.holds import OwnerHold

TITLE = "# The questions of {0}"
WHY = (
    "These questions waited in the session of {0} while the owner was away from the Mac. The "
    "first answer he gives, here or in the session, is the one Lem takes."
)
HEADING = re.compile(r"^# ", re.MULTILINE)
EXPLAINER = re.compile(rf"^{explaining.PREFIX} .*$", re.MULTILINE)
# The words of the hold's line before its question (`model/task/read_question.py`).
WAITS = "waits for the owner: "
BLOCK = "## {title}\n\n:::question-text\n{question}\n:::\n"
HOLDS = MappingProxyType({"request": "The request of {0}", "order": "The order of {0}"})
# The question of a hold whose line keeps none, as a record of the release before holds it.
ASKED = MappingProxyType(
    {
        "request": "How should Lem read the request of {0}?",
        "order": "Which task should {0} wait for, or no order?",
    }
)


def without_closed(text: str, path: str, numbers: frozenset[int]) -> str:
    """`text`, the stored file `path` of an ask, with each question block whose number is not
    in `numbers` taken out."""
    blocks = reading.read(text, path).blocks
    out = {
        line
        for block in blocks
        if block.number not in numbers
        for line in range(block.first - 1, block.last)
    }
    lines = enumerate(text.split("\n"))
    return "\n".join(line for spot, line in lines if spot not in out)


def demoted(text: str) -> str:
    """`text` with its first heading one level down, under the moved ask's title."""
    return HEADING.sub("## ", text, count=1)


def explainer_moved(text: str, line: str) -> str:
    """`text` with its explainer's line made `line`, which links the page for the Inbox."""
    return EXPLAINER.sub(lambda _: line, text, count=1)


def hold_part(slug: str, hold: OwnerHold) -> str:
    """The question of the hold `hold` of a request or an order of the task `slug`, in the words
    of its line, as a block for the owner's words."""
    _, found, asked = hold.line.partition(WAITS)
    worded = " ".join(asked.split())
    question = worded if found else ASKED[hold.on].format(slug)
    title = HOLDS[hold.on].format(slug)
    return BLOCK.format(title=title, question=question)


def composed(slug: str, parts: tuple[str, ...]) -> str:
    """The moved ask's text: its title, why its questions are here, then each part."""
    head = (TITLE.format(slug), WHY.format(slug))
    body = (part.strip("\n") for part in parts)
    joined = "\n\n".join((*head, *body))
    return f"{joined}\n"


def checked(text: str, path: str, count: int) -> reading.Parsed:
    """The parts of the moved ask `text`, its file `path`; refused when the Inbox would read a
    block of it otherwise than Lem, or when it holds another number of question blocks than
    the `count` questions it carries."""
    parsed = reading.read(text, path)
    fault = inbox_blocks.fault(parsed.inbox, parsed.blocks)
    if fault is None and len(parsed.blocks) == count:
        return parsed
    found = f"holds {len(parsed.blocks)} question blocks for {count} questions"
    said = f"lacks {fault}" if fault else found
    raise Refusal(
        "ask-moved-blocks",
        "the questions of the session could not be written as one message for the Inbox: "
        f"its text {path} {said}",
        "the questions stay in the session, and the owner answers them there",
    )
