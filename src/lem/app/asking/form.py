"""The names the question runtime gives to the questions and options of a checked spec, and the
page's own words around each question, which the owner's Inbox shows with it."""

import msgspec

from lem.app.asking.shape import Card, Mode, Option, Prompt

type Spec = dict[str, object]

# What the Inbox says under the words of a page that also shows a block with no words of its
# own: a chart, a picture, a table, code.
MORE = "The card in the task's session shows more than these words."


def metadata(spec: Spec, page: str, session: str) -> Card:
    """The card as its session and the Inbox may answer it, and the board shows it."""
    questions = spec.get("questions")
    title = str(spec.get("title") or "")
    if isinstance(questions, list):
        prompts = tuple(
            prompt_of(question, f"q{index}", title, spec.get("context"))
            for index, question in enumerate(questions, 1)
        )
    else:
        prompts = (prompt_of(spec, "answer", title, None),)
    return Card(page=page, session=session, prompts=prompts)


def prompt_of(wire: Spec, default: str, title: str, shared: object) -> Prompt:
    """One question, as the card will show it."""
    choices = choices_of(wire)
    named = wire.get("id") or default
    return msgspec.convert(
        {
            "id": named,
            "prompt": wire.get("prompt") or title,
            "mode": mode_of(wire, choices),
            "options": choices,
            "optional": wire.get("optional", False),
            "minimum": wire.get("min", 0),
            "maximum": wire.get("max"),
            "context": context_of(wire, shared),
        },
        Prompt,
    )


def context_of(wire: Spec, shared: object) -> str | None:
    """The words the page shows with the question: its hint, the context it shares with the
    other questions, and its own; a block with no words of its own is named once."""
    own = [wire.get("context"), wire.get("body")]
    said, more = words_of([wire.get("hint"), shared, *own])
    if more:
        said.append(MORE)
    return "\n\n".join(said) or None


def words_of(block: object) -> tuple[list[str], bool]:
    """The Markdown of one block or a list of blocks, and whether a block had none."""
    if block is None:
        return [], False
    if isinstance(block, str):
        return ([block.strip()] if block.strip() else []), False
    if isinstance(block, list):
        said: list[str] = []
        more = False
        for one in block:
            words, other = words_of(one)
            said.extend(words)
            more = more or other
        return said, more
    if isinstance(block, dict) and isinstance(block.get("md"), str):
        return words_of(block["md"])
    return [], True


def mode_of(wire: Spec, choices: tuple[Option, ...]) -> Mode:
    """The mode set by the spec, or the one inferred by the page."""
    given = wire.get("mode")
    if given in ("single", "multi", "text", "tune"):
        return msgspec.convert(given, Mode)
    if wire.get("controls") is not None:
        return "tune"
    return "single" if choices else "text"


def option_of(wire: str | Spec, index: int) -> Option:
    """An option of the given name and label, or the page's own id, with its gray line and
    whether the page recommends it."""
    if isinstance(wire, str):
        return Option(id=wire, label=wire)
    named = str(wire.get("id") or f"o{index}")
    subtitle = wire.get("subtitle")
    return Option(
        id=named,
        label=str(wire.get("label") or named),
        subtitle=subtitle if isinstance(subtitle, str) and subtitle else None,
        recommended=bool(wire.get("recommended")),
    )


def choices_of(wire: Spec) -> tuple[Option, ...]:
    """The card's choices in display order."""
    listed = wire.get("options")
    if not isinstance(listed, list):
        return ()
    numbered = enumerate(listed, 1)
    return tuple(option_of(option, index) for index, option in numbered)
