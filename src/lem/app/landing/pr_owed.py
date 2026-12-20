"""The line of an open pull request whose review does not cover its later test run
(`review_owed.owed`), written into its text in place of its green at once after the run of the
criteria's tests on its tip is on record (`checks_judge.criteria_run`), through the forge's edit
of a text that `propose_push.asked` makes too. The proposal on record does not change, so the
merge agent is not called for the line; the round's new proposal writes the text again. A forge
that does not answer is a fault of the step (`Unanswered`), as at the proposal: the run stays
on record, and the next run of the checks, which takes it, tries the edit again.
"""

from typing import TYPE_CHECKING

from lem.app import publication
from lem.app.landing.pr_head import GREEN
from lem.model.landing import review_owed
from lem.store import tasks

if TYPE_CHECKING:
    from lem.app.landing import frame

# The verdict that takes the place of the green, in the form of the head's not green.
NOT_GREEN = f"**Not green.**\n\n- {review_owed.REASON}"


def told(context: frame.Context) -> None:
    """Edit the open pull request's text of the task of `context` to say the line in place of
    its green, when the run on record makes the read owed; nothing otherwise, also when the
    text says no green (the line is there already, or the proposal was not green)."""
    pull = context.world.pull
    if pull is None or pull.state != "open":
        return
    if pull.head != context.world.tip:
        return
    record = tasks.read(context.workspace.state, context.record.task.slug)
    if not review_owed.owed(record, context.world):
        return
    body = owed_text(pull.body)
    if body is not None:
        publication.check_edit(pull.body, body)
        context.ports.forge.update_pull(pull.number, None, body)


def owed_text(body: str) -> str | None:
    """The text `body` with the line in place of its green; None when it says no green."""
    if GREEN not in body:
        return None
    return body.replace(GREEN, NOT_GREEN, 1)
