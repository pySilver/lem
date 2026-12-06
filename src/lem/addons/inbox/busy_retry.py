"""The try again of the owner's "busy" at each look of the Inbox: while the machine's word is
"busy" and the Inbox runs, each task that goes alone by it and still owes him a question or an
effect is swept again (`app/owner/busy_repos.py`, `owed`), so a question that the sweep could not
take while the Inbox did not answer is taken at the first look the Inbox answers
(`docs/plans/2026-12-06-busy-line-names-what-was-left.md`, criteria 3 and 4, task 2).

The pass runs after the look of every workspace (`schedule.cycle`), never before one: the
owner's words in the threads of every workspace are taken before any look (`words.py`), so a
"back" in the thread of any workspace is in force before the pass reads the word, and after "back"
it sweeps nothing. It reads no Inbox while the Inbox does not run, as the take of his words reads
none (`words.steps`). A task is swept in no session, as the server takes his word
(`app/tasks/alone_reach.py`, `served`). The sweep's write reads the word again under the task's
lock (`app/tasks/alone_way.py`), so a "back" said while it read his Inbox takes no pick.

A fault in one workspace is reported beside the problem of that workspace's look, with the pass's
name, since the server keeps one line for each workspace, and stops the pass in no other
workspace; a fault of the word's file is the machine's problem. A workspace whose pass has no
fault reports nothing, so it keeps the problem of its own look.
"""

import os
from functools import partial
from typing import TYPE_CHECKING

from lem.addons.inbox import door, workspace
from lem.app.owner import busy_repos
from lem.app.tasks import alone_reach
from lem.kernel import paths
from lem.kernel.errors import Fault, Refusal
from lem.store import busy

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.schedule import Problems, Report, Target
    from lem.records.busy import Busy

STEP = "the owner's busy tried again"


def passed(listed: tuple[Target, ...], looked: Problems, report: Report) -> None:
    """Sweep again, in each workspace of `listed`, each task that still owes the owner something
    while he is busy and the Inbox runs; `report` gets the fault of each workspace that had
    one, beside the line its look reported, which `looked` gives by the order of `listed`."""
    home = paths.home(os.environ)
    try:
        now = busy.read(home)
    except Fault as fault:
        report("*", f"{STEP}: {fault}")
        return
    if now is None or now.word != "busy" or not listed:
        return
    if not door.status().running:
        return
    for target, line in zip(listed, looked, strict=True):
        problem = problem_of(target, now, home)
        if problem is not None:
            report(
                target.name or target.where.checkout.name,
                workspace.joined_line(line, problem),
            )


def problem_of(target: Target, now: Busy, home: Path) -> str | None:
    """Sweep again the workspace of `target` by the "busy" `now`: None when nothing failed,
    else the line of the fault, with the pass's name."""
    checkout = target.where.checkout
    bind = partial(alone_reach.served, environ=os.environ)
    try:
        busy_repos.owed(checkout, bind, now, home)
    except (Fault, Refusal, OSError) as error:
        why = error.why if isinstance(error, Refusal) else str(error)
        return f"{STEP} in {checkout.name}: {why}"
    return None
