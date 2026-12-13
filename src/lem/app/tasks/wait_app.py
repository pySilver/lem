"""The hold of a task whose session cannot go on without a command that only its plugin's newer
release has (the plan live-sessions-take-a-new-release-without-a-stop, task 1; criterion 9).

A session whose plugin is newer than the app runs every command the app has, and a command the
app lacks ends as Click's usage error with the older app's line (`cli/older_app.py`), which writes
no hold. When the task cannot go on without that command, its session runs `lem task wait-app
SLUG`: the task takes the existing hold of a release (`model/landing/waits_for.of_release`), for
the app's release, whose `why` names the app and the plugin behind it and whose `fix` names the
owner's update of the app. The board shows its row in Waits for you as for any block, the guard
watches the task not, and the read of the record on the newer app lifts it
(`store/release_wait.lifted`), after which the board's server wakes the task's session once with
`lem: SLUG lifted`: the owner's update alone lets the task go on in the same session, and the
session takes the refused command again.

It refuses when the session named no plugin, or when the app is not behind it, so that no hold
stands on a session that can go on. Over the owner's hold on a plan's read
(`model/task/plan_read.py`), whose build command, after his "build", is the one that needs the
newer word, it puts the hold of the release in its place; over every other hold it refuses, and
the hold stays as it is (`waits_for.put` keeps a hold that stands).
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.hooks import reloads, versions
from lem.kernel import clock, paths, release
from lem.kernel.errors import Refusal
from lem.model.landing import waits_for
from lem.model.task import plan_read
from lem.records.base import Frozen
from lem.records.holds import Hold
from lem.store import places, tasks

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.records.base import Moment
    from lem.records.record import Record
    from lem.records.task import Task

# What lifts the hold: the owner's update of the app, then the refused command again.
UPDATED = (
    f"the owner runs `{versions.APP_UPDATE}`; the newer app lifts the hold, and the task's "
    "session takes the refused command again"
)


class Waits(Frozen, frozen=True, kw_only=True):
    """The task that waits for the owner's update of the app: its slug and its hold."""

    slug: str
    hold: Hold | None


def behind(environ: Mapping[str, str]) -> str:
    """The words of an app behind the plugin the session of `environ` runs now
    (`reloads.plugin_now`: `LEM_PLUGIN_ROOT`, or the newer one a reload loaded since), of its
    agent `LEM_AGENT`, Claude Code when unset; refused when the session named no plugin, or
    when the app is not behind it."""
    plugin = reloads.plugin_now(environ)
    agent = environ.get("LEM_AGENT", "claude")
    app = str(paths.root())
    if not plugin or versions.half_behind(plugin, app, agent=agent) != versions.APP:
        raise Refusal(
            "app-not-behind",
            "Lem's app is not behind the plugin this session loaded, so the session can go on "
            "with every command the plugin's texts call",
            "take the step again; when its command refuses, do what its line says",
        )
    theirs = versions.version_of(plugin, versions.manifest_of(agent))
    return versions.APP_BEHIND.format(app=versions.version_of(app), plugin=theirs)


def held(record: Record, *, why: str, now: Moment) -> Record:
    """The record with the hold of a release after the app's release, for `why`, in place of
    the owner's hold on a plan's read; refused over any other hold."""
    task = record.task
    refused = other_hold(task)
    if refused is not None:
        raise refused
    hold = waits_for.of_release(
        task.slug, running=release.running(), why=why, now=now, fix=UPDATED
    )
    cleared = replace(record, task=replace(task, hold=None))
    return waits_for.put(cleared, hold)


def other_hold(task: Task) -> Refusal | None:
    """The refusal of a hold that stands on `task` and is no plan's read, which stays; None
    for no hold or a plan's read."""
    hold = task.hold
    if hold is None or plan_read.waits(task):
        return None
    kind = str(hold.__struct_config__.tag)
    return Refusal(
        "held",
        f"{task.slug} is held ({kind}), and that hold stays: the task waits for it first",
        f"lem task show {task.slug} says what holds it; the session marks itself waiting "
        "and says the line of the older app",
    )


def waits(workspace: places.Workspace, slug: str, environ: Mapping[str, str]) -> Waits:
    """Hold the task `slug` for the owner's update of the app, which the session of
    `environ` is behind; refused when it is not, and over a hold that stands but a plan's
    read."""
    why = behind(environ)
    change = partial(held, why=why, now=clock.now())
    record = tasks.applied(workspace.state, slug, change)
    return Waits(slug=slug, hold=record.task.hold)
