"""A duty of the board server: the fixed part of a landed task's cleanup, which the server takes
itself, as the plan's step 5 says ("Code takes each fixed step of a landing").

A landed task that the server takes (`clean_taken.takes`: no hold, no tracker ticket, no
feature and no part of one) is cleaned while its record says the cleanup is due
(`phases.settled`, the rule of `lem land next`), with or without its worktree, as `lem land
clean SLUG` cleans it: its worktree, its branch and the forge's copy go, each only as the cleanup
allows and each found done when git no longer holds it, under the same step lock and task lock
as the session's own cleanup, and the record says the server took it. It needs no session and no
agterm. The record says what is due, so a server that starts again takes a cleanup it did not
finish.

One cleanup runs at a time in the workspace, in a thread of its own, as the server's merge does,
since it reads origin and the forge: no other duty waits on it, and an update that finds many
merged tasks cleans them one after the other. A refusal that needs a person or the network goes on
the record and is the task's row of "Waits for you"; every failure waits `memory.RETRY` from the
moment it failed and is tried again, and a fault's traceback goes to the server's log as any
duty's does. The session's own part (the project's steps for a removed worktree, the plan talk's
pair, the nap, its close) stays the session's: the `merged` wake goes to a live session after
the cleanup (`conflict.py`).
"""

import threading
from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import clean_server, clean_taken
from lem.app.owner import releases
from lem.board.duties import seams
from lem.kernel import clock
from lem.store import survey, tasks

if TYPE_CHECKING:
    from lem.board.duties.context import Duty
    from lem.records.landing.merge import Cleaned

NAME = "clean"


def tick(duty: Duty) -> None:
    """Start the cleanup of the first landed task the server takes, while none runs."""
    if duty.kept.cleans():
        return
    records = releases.with_stops(survey.records(duty.state).readable)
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
