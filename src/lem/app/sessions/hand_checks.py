"""What a hand-over to a fresh session waits for: a step of the task that holds its step lock (a
run of the checks above all); a probe of the task that stands; and, after an update of Lem,
whether the fresh session would load the plugin of this app at all.

Lem cannot see whether a builder or a test run of a session still works, so no check here makes a
second writer impossible: the session that leaves waits for its own work, as the guard's refusal
and `prompts/session.md` tell it, and this is the net for what the lock can show. The step lock
names its holder's process, so a run that died frees it (`store/steps.py`). A span that is open
on the record goes over to the fresh session, which ends it in its order (in the landing, after
the step `lem land next` names); the handoff says that its builder ended, with its commit.

A probe (`app/tasks/probes.py`) is the leaving session's to remove, in step 1 of "A change of
phase", before the record moves; this check is the net behind that step, for a session that
skipped it: it is still live, removes the probes, and runs the hand-over again. Its fix names the
whole task: no builder of the session runs any more at that step.
"""

import os
from typing import TYPE_CHECKING

from lem.app.sessions import seating
from lem.app.tasks import probes_gone
from lem.hooks import switch, versions
from lem.kernel import clock, paths
from lem.kernel.errors import Refusal
from lem.store import places, steps

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here


def at_work(state: Path, slug: str) -> None:
    """Refused, with what to wait for, while a step of the task holds its step lock."""
    holder = steps.holder_of(places.task_folder(state, slug) / steps.LOCK)
    if holder is not None:
        raise Refusal(
            "at-work",
            f"the step {holder.step} of {slug} runs, in process {holder.pid} since "
            f"{clock.minute(holder.since)}: a fresh session now would be a second writer",
            "wait until it ends (the session that started a run of the checks hears of its "
            "end), then run this again",
        )


def no_probe(workspace: places.Workspace, slug: str) -> None:
    """Refused, with the names of the probes, while a probe of the task stands: a phase of
    the task never ends with one of its own still there."""
    probes = probes_gone.standing(probes_gone.folder(workspace), slug)
    if probes:
        names = probes_gone.LISTED.join(probe.name for probe in probes)
        stand = "stands" if len(probes) == 1 else "stand"
        raise Refusal(
            probes_gone.CODE,
            f"{names} of {slug} {stand}: a phase of the task never ends with a probe of its "
            "own still there",
            f"lem probe remove {slug}",
        )


def loads_this_release(here: Here, slug: str) -> None:
    """Refused when a session opened now would load a plugin of another release than this
    app's: it would meet the version guard at once, and hand the task over again. Never while
    this app is Lem's own build of `main`, whose guard is silent (`lem.__main__`)."""
    root = paths.root()
    if switch.build_of(str(root), os.environ) is not None:
        return
    agent = seating.seat_of("session", here.where.checkout, here.home).selected().agent
    theirs = here.ports.harness.plugin_release(root, agent)
    mine = versions.version_of(str(root))
    if theirs != mine:
        plugin = (
            versions.codex_update(mine)
            if agent == "codex"
            else f"{versions.PLUGIN_UPDATE} --scope project"
        )
        raise Refusal(
            "update-unfinished",
            f"a fresh session of {slug} would load Lem's plugin {theirs}, and this app is "
            f"Lem {mine}: it would meet the same refusal",
            f"the owner finishes the update (`{versions.APP_UPDATE}`, `{plugin}`), then "
            "this runs again",
        )
