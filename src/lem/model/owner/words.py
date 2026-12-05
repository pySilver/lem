"""The owner's five words in a reply of his Inbox: a message whose whole text is "go alone", "go
alone, plan only", "with me", "busy" or "back", in any case, with or without a full stop at its
end (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 3).

Any other text is no word: "go alone please" is his words for the session, and an answer to a
question stays an answer.
"""

from typing import Literal

type Spoken = Literal["go alone", "go alone, plan only", "with me", "busy", "back"]
GO_ALONE: Spoken = "go alone"
PLAN_ONLY: Spoken = "go alone, plan only"
WITH_ME: Spoken = "with me"
BUSY: Spoken = "busy"
BACK: Spoken = "back"
WORDS: tuple[Spoken, ...] = (GO_ALONE, PLAN_ONLY, WITH_ME, BUSY, BACK)
# The words on the machine; the others are words on the task.
MACHINE: tuple[Spoken, ...] = (BUSY, BACK)


def word_of(text: str) -> Spoken | None:
    """The word that the whole text `text` is, or None: the case, the spaces around and between
    the words, and one full stop at the end do not count."""
    spaced = " ".join(text.split()).lower()
    said = spaced.removesuffix(".").rstrip()
    return next((word for word in WORDS if word == said), None)
