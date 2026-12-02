"""The page's own words of a question, as the card keeps them for the owner's Inbox: its
Markdown, and one line for any other block; a piece of text of the spec, trimmed, or none, and a
list of such pieces; and the parts of a card's picture that each must be one line.
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.app.asking.shape import Prompt

# What the Inbox says under the words of a page that also shows a block with no words of its
# own: a data chart, a picture, a table, code.
MORE = "The card in the task's session shows more than these words."

type Spec = dict[str, object]


def pieces(listed: object) -> tuple[str, ...]:
    """A list of the spec as its pieces of text, each trimmed, the empty ones left out: the
    steps of a case, the pieces of work that wait for an answer."""
    named = (said(one) for one in listed) if isinstance(listed, list) else ()
    return tuple(one for one in named if one)


def parts(prompt: Prompt) -> list[str]:
    """Each part of a card's picture that must be one line: the prompt, what was agreed, each
    step of the case, what waits, how a "no" undoes the next step or what it destroys, and each
    option's label, gray line and reason; not the chart, which is fenced whole."""
    lines = [prompt.prompt, *prompt.case, *prompt.holds]
    named = (
        prompt.agreed,
        prompt.stopped,
        prompt.stakes,
        prompt.undo,
        prompt.irreversible,
    )
    lines.extend(one for one in named if one)
    for option in prompt.options:
        said_of = (option.label, option.subtitle, option.why)
        lines.extend(one for one in said_of if one)
    return lines


def numbered(steps: tuple[str, ...]) -> str:
    """The steps as a numbered list of Markdown, one line each."""
    lines = []
    for at, step in enumerate(steps, 1):
        lines.append(f"{at}. {step}")
    return "\n".join(lines)


def one_line(text: str) -> bool:
    """Whether `text` holds no line break: no line feed, no carriage return, and no other
    character that `str.splitlines` breaks at."""
    return not text or text.splitlines() == [text]


def said(words: object) -> str | None:
    """Words of the spec, or None for none."""
    return words.strip() if isinstance(words, str) and words.strip() else None


def context_of(wire: Spec, shared: object) -> str | None:
    """The words the page shows with the question: its hint, the context it shares with the
    other questions, and its own; a block with no words of its own is named once."""
    own = [wire.get("context"), wire.get("body")]
    shown, more = words_of([wire.get("hint"), shared, *own])
    if more:
        shown.append(MORE)
    return "\n\n".join(shown) or None


def words_of(block: object) -> tuple[list[str], bool]:
    """The Markdown of one block or a list of blocks, and whether a block had none."""
    if block is None:
        return [], False
    if isinstance(block, str):
        return ([block.strip()] if block.strip() else []), False
    if isinstance(block, list):
        found: list[str] = []
        more = False
        for one in block:
            words, other = words_of(one)
            found.extend(words)
            more = more or other
        return found, more
    if isinstance(block, dict) and isinstance(block.get("md"), str):
        return words_of(block["md"])
    return [], True
