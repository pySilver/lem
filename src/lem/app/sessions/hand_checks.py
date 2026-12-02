"""What a hand-over to a fresh session waits for: a step of a session that holds the task's step
lock (a run of the checks above all); and, after an update of Lem, whether the fresh session would
load the plugin of this app at all. A step that the board server's process holds is no session's
work: the fresh session waits for it with `lem land next SLUG --wait`, as the leaving one would.

Lem cannot see whether a builder or a test run of a session still works, so no check here makes a
second writer impossible: the session that leaves waits for its own work, as the guard's refusal
and `prompts/session.md` tell it, and this is the net for what the lock can show. The step lock
names its holder's process, so a run that died frees it (`store/steps.py`). A span that is open
on the record goes over to the fresh session, which ends it in its order (in the landing, after
the step `lem land next` names); the handoff says that its builder ended, with its commit.
"""

from typing import TYPE_CHECKING

from lem.hooks import versions
from lem.kernel import clock, paths
from lem.kernel.errors import Refusal
from lem.store import places, steps

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here


def at_work(state: Path, slug: str) -> None:
    """Refused, with what to wait for, while a step of a session holds the task's step lock."""
    holder = steps.holder_of(places.task_folder(state, slug) / steps.LOCK)
    if holder is not None and not holder.server:
        raise Refusal(
            "at-work",
            f"the step {holder.step} of {slug} runs, in process {holder.pid} since "
            f"{clock.minute(holder.since)}: a fresh session now would be a second writer",
            "wait until it ends (the session that started a run of the checks hears of its "
            "end), then run this again",
        )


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
