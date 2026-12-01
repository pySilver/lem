"""What a hand-over to a fresh session waits for, so that no task has two writers: a step of
the landing that holds the task's step lock (a run of the checks above all), and a builder whose
span is open on the record; and, after an update of Lem, whether the fresh session would load the
plugin of this app at all.

The step lock names its holder's process, so a run that died frees it (`store/steps.py`). A
builder's span is the one mark of a builder that Lem keeps: the session that started it ends it
on the builder's reply, with a command that answers under the version guard too (`lem task span
SLUG task end --of N/M`), so a span left open by a builder that died is ended by that command.
A span of the landing (polish, checks, review) is not read: `lem land` ends it, and no command
of `lem land` answers under the version guard; its run holds the step lock while it runs.
"""

import re
import shlex
from typing import TYPE_CHECKING

from lem.hooks import versions
from lem.kernel import clock, paths
from lem.kernel.errors import Refusal
from lem.store import places, steps

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.records.record import Record
    from lem.records.work import Span

# The spans of a builder that writes in the task's worktree: a task of the plan, the fast
# track's one builder, and a builder of the landing (a repair, a review's fix, a gap's close).
WRITERS = frozenset(("task", "small", "builder"))
OF = re.compile(r"task ([0-9]+) of ([0-9]+)")


def at_work(state: Path, record: Record) -> None:
    """Refused, with what to wait for, while a step of the task holds its step lock or a
    builder's span of it is open."""
    slug = record.task.slug
    holder = steps.holder_of(places.task_folder(state, slug) / steps.LOCK)
    if holder is not None:
        raise Refusal(
            "at-work",
            f"the step {holder.step} of {slug} runs, in process {holder.pid} since "
            f"{clock.minute(holder.since)}: a fresh session now would be a second writer",
            "wait until it ends (the session that started a run of the checks hears of its "
            "end), then run this again",
        )
    working = [
        span for span in record.task.spans if span.end is None and span.name in WRITERS
    ]
    if working:
        ends = "; ".join(end_command(slug, span) for span in working)
        raise Refusal(
            "at-work",
            f"{len(working)} builder span(s) of {slug} are open on its record: a builder "
            "still at work and a fresh session would be two writers",
            f"wait for each builder's reply, or stop it; then end its span ({ends}), and "
            "run this again",
        )


def end_command(slug: str, span: Span) -> str:
    """The command that ends the open span `span` of the task `slug`, in backticks."""
    return f"`lem task span {slug} {end_words(span)}`"


def end_words(span: Span) -> str:
    """The words after `lem task span SLUG` that end the open span `span`."""
    if span.name == "task" and span.job:
        found = OF.fullmatch(span.job)
        if found is not None:
            return f"task end --of {found[1]}/{found[2]}"
    if span.name == "builder" and span.job:
        return f"builder end --job {shlex.quote(span.job)}"
    return f"{span.name} end"


def loads_this_release(here: Here, slug: str) -> None:
    """Refused when a session opened now would load a plugin of another release than this
    app's: it would meet the version guard at once, and hand the task over again."""
    root = paths.root()
    theirs = here.ports.harness.plugin_release(root)
    mine = versions.version_of(str(root))
    if theirs != mine:
        raise Refusal(
            "update-unfinished",
            f"a fresh session of {slug} would load Lem's plugin {theirs}, and this app is "
            f"Lem {mine}: it would meet the same refusal",
            f"the owner finishes the update (`{versions.APP_UPDATE}`, "
            f"`{versions.PLUGIN_UPDATE} --scope project`), then this runs again",
        )
