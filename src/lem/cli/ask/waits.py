"""What waits for a question's answer, as the page shows it: the line of whether the task goes on
(`model/owner/after_yes.py`) and what the choice affects, one callout at the end of the
question's own words, above its options. The runtime draws no key of its own for it."""

from lem.app.asking import words
from lem.model.owner import after_yes

type Spec = dict[str, object]


def shown(spec: Spec) -> Spec:
    """The spec with the callout of what waits added to each question that says it; the spec
    itself stays as it was."""
    questions = spec.get("questions")
    if isinstance(questions, list):
        each = [told(one) if isinstance(one, dict) else one for one in questions]
        return {**spec, "questions": each}
    return told(spec)


def told(question: Spec) -> Spec:
    """One question with its callout at the end of its `body`, or as it is."""
    holds = words.holds_of(question.get("holds"))
    line = after_yes.meanwhile(words.said(question.get("stopped")), holds)
    if line is None:
        return question
    lines = [f"**Meanwhile:** {line}."]
    stakes = words.said(question.get("stakes"))
    if stakes:
        lines.append(f"**At stake:** {stakes}")
    callout = {"callout": "\n\n".join(lines), "tone": "warn"}
    return {**question, "body": [*blocks_of(question.get("body")), callout]}


def blocks_of(body: object) -> list[object]:
    """The question's own blocks as a list."""
    if body is None:
        return []
    return body if isinstance(body, list) else [body]
