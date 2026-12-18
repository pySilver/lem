"""Clean landed tasks the board server can take (`clean_taken.takes`). Use the same step and task
locks as `lem land clean`. The record says what remains due across restarts, and a worktree or
branch already gone counts as done.

Run one cleanup per workspace in its own thread so origin and the forge hold up no other duty.
Show a refusal that needs a person or the network on the task's row. Retry failures after
`memory.RETRY` and log a fault's traceback. Wake a live session after cleanup for its own steps
(`conflict.py`).
"""

import threading
from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import clean_server, clean_taken
from lem.board.duties import seams
from lem.kernel import clock
from lem.store import tasks

if TYPE_CHECKING:
    from lem.board.duties.context import Duty
    from lem.records.landing.merge import Cleaned

NAME = "clean"


def tick(duty: Duty) -> None:
    """Start the cleanup of the first landed task the server takes, while none runs."""
    if duty.kept.cleans():
        return
    records = duty.records().readable
    for record in records:
        due = clean_taken.due(duty.state, record)
        if due and started(duty, record.task.slug):
            return


def started(duty: Duty, slug: str) -> bool:
    """Start the task's cleanup in a thread, unless it failed within the retry's wait."""
    if not duty.kept.due((NAME, slug), duty.now):
        return False
    run = threading.Thread(
        target=ran, args=(duty, slug), name=f"clean {slug}", daemon=True
    )
    return duty.kept.start_clean(slug, run)


def ran(duty: Duty, slug: str) -> None:
    """The cleanup, and its end in the server's log; any failure waits the retry from now."""
    key = (NAME, slug)
    done = seams.attempt(partial(clean_server.run, duty.checkout, slug))
    if isinstance(done, seams.Failure):
        failed(duty, slug, done)
        return
    duty.kept.ended(key, clock.now(), ran=True)
    duty.kept.unclean.pop(slug, None)
    landing = tasks.read(duty.state, slug).landing
    cleaned = landing.cleaned if landing else None
    duty.say(f"the server ran `lem land clean {slug}`: {said(cleaned)}")


def failed(duty: Duty, slug: str, done: seams.Failure) -> None:
    """A failed cleanup waits the retry from now; the server's log says it when it is not the
    one it said last for the task, so that a refusal that stays is said once."""
    duty.kept.ended((NAME, slug), clock.now(), ran=False)
    seams.traced(duty.kept, duty.name, NAME, done)
    if duty.kept.unclean.get(slug) == done.said:
        return
    duty.kept.unclean[slug] = done.said
    duty.say(
        f"the server's cleanup of {slug} did not go, and it is tried again in a few "
        f"minutes: {done.said}"
    )


def said(cleaned: Cleaned | None) -> str:
    """What the stored cleanup did, as it is on record: what went, and what stayed."""
    if cleaned is None:
        return "its record holds no result"
    branch = "the branch went" if cleaned.branch_gone else "the branch stays"
    forge = (
        "the forge's copy went"
        if cleaned.forge_branch_gone
        else "the forge's copy stays"
    )
    left = f" ({cleaned.branch_left})" if cleaned.branch_left else ""
    return f"the worktree went, {branch}{left}, {forge}"
