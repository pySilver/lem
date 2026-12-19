"""The read's one question (`stages/request.md`, step 1) as the hold `request` keeps it, and the
question on the order as the hold `order` keeps it: the question itself on the hold's line, after
the wait's own words, so that his row of "Waits for you", his Inbox, a session that takes the task
up and a move of the talk to his Inbox (`model/asks/moved.py`) show it and ask it again; and the
refusal of the request's wait with no question, or of a question with neither wait."""

from lem.kernel.errors import Refusal

ASKED = "request"


def line_of(waits: str, question: str | None) -> str:
    """The hold's line: the wait's words `waits`, then the question on one line."""
    if not question:
        return waits
    asked = " ".join(question.split())
    return f"{waits}: {asked}"


def refusal(wait: str | None, question: str | None, *, order: bool) -> Refusal | None:
    """The read's one question needs its words, and only its wait, or the wait of an order
    that names no task (`order`), takes them."""
    asks = wait == ASKED
    words = bool(question and question.strip())
    if words and order:
        return None
    if asks and not words:
        return Refusal(
            "no-question",
            "--wait request records the read's one question, and none was given",
            '--question "YOUR GUESS FIRST, THEN THE QUESTION, ON ONE LINE"',
        )
    if words and not asks:
        return Refusal(
            "question",
            "--question gives the words of the read's one question, which only --wait "
            "request asks, or of the question on an --order that names no task with --after",
            "give --wait request with it, or --order with no --after, or leave it out",
        )
    return None
