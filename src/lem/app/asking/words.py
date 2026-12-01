"""The page's own words of a question, as the card keeps them for the owner's Inbox: its
Markdown, a `mermaid` chart as its fenced source, which the Inbox draws, and one line for any
other block; and a piece of text of the spec, trimmed, or none."""

import re

# What the Inbox says under the words of a page that also shows a block with no words of its
# own: a data chart, a picture, a table, code.
MORE = "The card in the task's session shows more than these words."

type Spec = dict[str, object]
# The fewest backticks of a fence.
FENCE = 3


def holds_of(listed: object) -> tuple[str, ...]:
    """The pieces of work that wait for the answer, each in its words."""
    named = (said(one) for one in listed) if isinstance(listed, list) else ()
    return tuple(one for one in named if one)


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
    return block_words(block)


def block_words(block: object) -> tuple[list[str], bool]:
    """The Markdown of one block that is not text: its own Markdown, or a chart as its
    fenced source, which the Inbox draws; any other block has none."""
    if not isinstance(block, dict):
        return [], True
    if isinstance(block.get("md"), str):
        return words_of(block["md"])
    chart = block.get("mermaid")
    if isinstance(chart, str):
        fence = fence_of(chart)
        return [f"{fence}mermaid\n{chart.strip()}\n{fence}"], False
    return [], True


def fence_of(source: str) -> str:
    """A fence of backticks that no line of `source` can close: one longer than its longest
    run of backticks, and three at least."""
    runs = re.findall("`+", source)
    longest = max((len(run) for run in runs), default=0)
    return "`" * max(FENCE, longest + 1)
