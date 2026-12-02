"""The names the question runtime gives to the questions and options of a checked spec, with
the page's own words around each question (`words.py`), which the owner's Inbox shows with it,
and what waits for its answer."""

import msgspec

from lem.app.asking import words
from lem.app.asking.shape import Card, Mode, Option, Prompt

type Spec = dict[str, object]


def metadata(spec: Spec, page: str, session: str) -> Card:
    """The card as its session and the Inbox may answer it, and the board shows it."""
    return Card(page=page, session=session, prompts=prompts_of(spec))


def prompts_of(spec: Spec) -> tuple[Prompt, ...]:
    """Each question of the spec, as the card will show it."""
    questions = spec.get("questions")
    title = str(spec.get("title") or "")
    if isinstance(questions, list):
        return tuple(
            prompt_of(question, f"q{index}", title, spec.get("context"))
            for index, question in enumerate(questions, 1)
        )
    return (prompt_of(spec, "answer", title, None),)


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
            "context": words.context_of(wire, shared),
            "agreed": words.said(wire.get("agreed")),
            "case": words.pieces(wire.get("case")),
            "chart": words.said(wire.get("chart")),
            "stopped": words.said(wire.get("stopped")),
            "holds": words.pieces(wire.get("holds")),
            "stakes": words.said(wire.get("stakes")),
            "undo": words.said(wire.get("undo")),
            "irreversible": words.said(wire.get("irreversible")),
        },
        Prompt,
    )


def mode_of(wire: Spec, choices: tuple[Option, ...]) -> Mode:
    """The mode set by the spec, or the one inferred by the page."""
    given = wire.get("mode")
    if given in ("single", "multi", "text", "tune"):
        return msgspec.convert(given, Mode)
    if wire.get("controls") is not None:
        return "tune"
    return "single" if choices else "text"


def option_of(wire: str | Spec, index: int) -> Option:
    """An option of the given name and label, or the page's own id, with its gray line,
    whether the page recommends it, and the reason it gives for that."""
    if isinstance(wire, str):
        return Option(id=wire, label=wire)
    named = str(wire.get("id") or f"o{index}")
    recommended = wire.get("recommended")
    return Option(
        id=named,
        label=str(wire.get("label") or named),
        subtitle=words.said(wire.get("subtitle")),
        recommended=bool(recommended),
        why=words.said(recommended),
    )


def choices_of(wire: Spec) -> tuple[Option, ...]:
    """The card's choices in display order."""
    listed = wire.get("options")
    if not isinstance(listed, list):
        return ()
    numbered = enumerate(listed, 1)
    return tuple(option_of(option, index) for index, option in numbered)
