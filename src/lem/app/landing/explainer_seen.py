"""What `lem land explainer` reads (`explainer_page.py`): the task's look as the board server
reads who merges, whether Claude Code loads the skill, the task's folder, and now."""

import os
from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.landing import explainer_files
from lem.app.owner import merge_bases, merge_look
from lem.app.sessions.here import Here
from lem.app.tasks import ports
from lem.kernel import clock, paths
from lem.model.owner.looks import Look
from lem.records.base import Frozen, Moment
from lem.store import places, survey, tasks

if TYPE_CHECKING:
    from lem.settings.load import Loaded


class Seen(Frozen, frozen=True, kw_only=True):
    """What the command reads: the task's look, as the board server reads who merges, whether
    Claude Code loads the skill in the workspace, the task's folder, and now."""

    look: Look
    skill: bool
    folder: Path
    now: Moment


def here_of(folder: Path) -> Here:
    """The workspace of `folder` with its ports, and no terminal asked."""
    workspace = places.workspace(folder)
    return Here(
        where=workspace, ports=ports.bound(workspace), home=paths.home(os.environ)
    )


def look_of(here: Here, slug: str, loaded: Loaded) -> Look:
    """The task's look, with the merge basis the server reads: every record, for the front of
    the merge line, and the settings of `loaded`."""
    record = tasks.read(here.where.state, slug)
    bases = merge_bases.gathered(
        here,
        loaded.settings.branch,
        survey.records(here.where.state).readable,
        own_land=loaded.own_land,
    )
    return merge_look.look(record, bases.for_task(record))


def seen_of(folder: Path, slug: str) -> Seen:
    """What the command reads for the task `slug` of the workspace of `folder`."""
    here = here_of(folder)
    loaded = merge_look.loaded_of(here)
    return Seen(
        look=look_of(here, slug, loaded),
        skill=explainer_files.skill_found(here.where.checkout),
        folder=here.folder(slug),
        now=clock.now(),
    )
