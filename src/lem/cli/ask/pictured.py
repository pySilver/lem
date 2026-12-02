"""The parts of a question's picture as its page shows them: what was agreed, the case as a
numbered list, the chart, then one callout of what waits for the answer, what the choice
affects (`model/owner/after_yes.py`) and what its next step destroys, and after them the
question's own free words. They go in its `body`, above its options; the runtime draws no key
of its own for them."""

from lem.app.asking import words
from lem.model.owner import after_yes

type Spec = dict[str, object]
# The parts of the callout after what waits, each with its name on the page.
CALLED = (
    ("stakes", "At stake"),
    ("undo", "If the owner says no later"),
    ("irreversible", "Only the owner answers it"),
)
# The keys of a question that are parts of its picture.
PARTS = frozenset(
    ("agreed", "case", "chart", "stopped", "holds", "stakes", "undo", "irreversible")
)


def shown(spec: Spec) -> Spec:
    """The spec with the parts of each question's picture as blocks; the spec itself stays as
    it was."""
    questions = spec.get("questions")
    if isinstance(questions, list):
        each = [told(one) if isinstance(one, dict) else one for one in questions]
        return {**spec, "questions": each}
    return told(spec)


def told(question: Spec) -> Spec:
    """One question with the blocks of its parts first in its `body`, its own free words
    after them; a question with no part as it is."""
    if not PARTS & question.keys():
        return question
    blocks = parts_of(question)
    blocks.extend(callout_of(question))
    blocks.extend(free_of(question))
    rest = dict(question)
    rest.pop("context", None)
    return {**rest, "body": blocks}


def free_of(question: Spec) -> list[object]:
    """The question's own free words: its `context`, then its `body`."""
    own = blocks_of(question.get("context"))
    return own + blocks_of(question.get("body"))


def parts_of(question: Spec) -> list[object]:
    """What was agreed, the case as a numbered list, and the chart."""
    agreed = words.said(question.get("agreed"))
    blocks: list[object] = [f"**Agreed:** {agreed}"] if agreed else []
    case = words.pieces(question.get("case"))
    if case:
        blocks.append(words.numbered(case))
    chart = words.said(question.get("chart"))
    if chart:
        blocks.append({"mermaid": chart})
    return blocks


def callout_of(question: Spec) -> list[object]:
    """The callout of what waits for the answer, what the choice affects, and how a later "no"
    undoes its next step or what that step destroys; or none."""
    line = after_yes.meanwhile(
        words.said(question.get("stopped")), words.pieces(question.get("holds"))
    )
    if line is None:
        return []
    lines = [f"**What waits:** {line}"]
    for key, label in CALLED:
        said = words.said(question.get(key))
        if said:
            lines.append(f"**{label}:** {said}")
    return [{"callout": "\n\n".join(lines), "tone": "warn"}]


def blocks_of(body: object) -> list[object]:
    """Blocks of the question as a list."""
    if body is None:
        return []
    return body if isinstance(body, list) else [body]
