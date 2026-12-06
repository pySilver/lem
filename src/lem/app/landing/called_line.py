"""The one line of a merge review after which the merge waits for the owner's word, whose one place
is his Inbox (`docs/plans/2026-12-05-one-question-one-place.md`, criterion 4): the whole tip the
read covers, why the merge is his, the board's address of the task's thread, and that he may type
his answer in the session. `lem land merge-review` says it when it records the read."""

from typing import TYPE_CHECKING, NamedTuple

from lem.model.landing import merge_asked
from lem.model.owner import inbox_line
from lem.records.landing.propose import MergeRead

if TYPE_CHECKING:
    from lem.model.landing.world import Due

# The words a due merge of the owner's opens its why with (`model/landing/merge.py`, `due`).
HIS = "the owner merges it: "


class Reply(NamedTuple):
    """The merge agent's reply as the command gives it: its file, or that it gave none, and
    the board's address of the task's thread for the line of a read that calls the owner."""

    text: str | None = None
    no_answer: bool = False
    link: str | None = None


def on_his_word(due: Due) -> bool:
    """Whether the due step is the merge on the owner's word: not his standing merge, which
    the board's server carries out."""
    return due.step == "merge" and due.by == merge_asked.OWNER and not due.standing


def called(slug: str, link: str | None, outcome: object, due: Due) -> str | None:
    """The line of the read `outcome` when the merge `due` after it waits for the owner's
    word, or None."""
    if not on_his_word(due) or not isinstance(outcome, MergeRead):
        return None
    why = due.why.removeprefix(HIS)
    what = f"The merge of {slug} at {outcome.tip} waits for the owner: {why}"
    return inbox_line.line(what, slug, link)
