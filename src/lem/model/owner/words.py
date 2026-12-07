"""The owner's words in a reply of his Inbox: a message whose whole text is "go alone", "go alone,
plan only" or "with me", in any case, with or without a full stop at its end
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 3).

Any other text is no word: "go alone please" is his words for the session, and an answer to a
question stays an answer. "busy" and "back", which Lem 0.4.26 took as words on the machine, are
answers like any other text (`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`,
task 3).
"""

from typing import Literal

type Spoken = Literal["go alone", "go alone, plan only", "with me"]
GO_ALONE: Spoken = "go alone"
PLAN_ONLY: Spoken = "go alone, plan only"
WITH_ME: Spoken = "with me"
WORDS: tuple[Spoken, ...] = (GO_ALONE, PLAN_ONLY, WITH_ME)


def word_of(text: str) -> Spoken | None:
    """The word that the whole text `text` is, or None: the case, the spaces around and between
    the words, and one full stop at the end do not count."""
    spaced = " ".join(text.split()).lower()
    said = spaced.removesuffix(".").rstrip()
    return next((word for word in WORDS if word == said), None)
