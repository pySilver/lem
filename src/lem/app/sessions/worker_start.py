"""The seat a worker starts on, and where its model and its effort come from.

A Codex lead starts every worker with `lem seat run`, which takes a default Claude worker's model
and effort from the project's own agent file and the rest from Lem's default seat (`started`). A
Claude Code lead starts a default worker with its Agent tool, which reads the agent file itself
and chooses an effort the file leaves out. `lem seat show` reads the lead's agent from the lead's
newest session line (`lead_agent`), so that it shows the seat the lead's own start gives. For a
here open, and a marked open whose pane has a line of this release's hook, that line is the one
the owner's reply reaches (`reply_line.chosen`), so a probe, an expert, a reviewer or a worker in
the lead's pane never gives its agent. For any other open, or none, a Codex reviewer of a round,
whose line has no seat, is skipped.
"""

from typing import TYPE_CHECKING

from lem.adapters import builder_definition, codex_launch
from lem.app.landing.stand_ins import AGENTS
from lem.app.sessions import log, reply_line
from lem.ports.harness import Seat
from lem.records.base import Frozen
from lem.store import sessions

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.seating import Shown
    from lem.records.sessions import SessionLine


class Origin(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """Where the seat's model and its effort come from: an agent file's path, a place of the
    settings, or the agent, which chooses a part that no place names."""

    model: str
    effort: str


def started(configured: Shown, role: str, tree: Path) -> tuple[Seat, Path | None]:
    """The seat `lem seat run` starts for `role` in `tree` on the configured seat, and the
    project's own agent file of a default Claude worker, whose model and effort it takes."""
    own = builder_definition.own(tree, role, configured.agent, configured.source)
    return builder_definition.selection(own, configured.selected()), own


def lead_agent(folder: Path) -> str:
    """The agent of the newest line a lead of the task wrote (`lead_line`); Claude Code's for
    none."""
    line = lead_line(folder)
    return line.agent if line else "claude"


def lead_line(folder: Path) -> SessionLine | None:
    """The newest session line of the task folder that its lead wrote: the line the owner's
    reply reaches (`reply_line.chosen`) for a here carrier open (`log.carrier`), or a marked one
    whose pane has a line of this release's hook (`reply_line.keyed`); else the newest that no
    review child wrote (`led`). None for no such line."""
    lines = sessions.read(folder)
    opened = log.carrier(log.read(folder))
    if opened is None or opened.launch is None:
        return led(lines)
    own = reply_line.since_open(lines, folder.name, opened.at)
    if opened.launch and not reply_line.keyed(own, opened.session):
        return led(lines)
    return reply_line.chosen(own, opened.session, launch=opened.launch)


def led(lines: tuple[SessionLine, ...]) -> SessionLine | None:
    """The newest of a task's session lines `lines` that no review child wrote (`review_child`),
    for an open of the release before, a marked one with no line of this release's hook, or no
    open; None for no line."""
    newest = reversed(range(len(lines)))
    unreviewed = (index for index in newest if not review_child(lines, index))
    found = next(unreviewed, None)
    return None if found is None else lines[found]


def review_child(lines: tuple[SessionLine, ...], index: int) -> bool:
    """Whether a Codex reviewer of a round wrote `lines[index]`: its runner keeps the lead's
    task and pane, and no `LEM_SEAT` of a Codex lead, so its line is Codex's with no seat in a
    pane where a line of another agent came before it."""
    line = lines[index]
    if line.agent != codex_launch.AGENT or line.seat is not None:
        return False
    return any(other_agent(one, line) for one in lines[:index])


def other_agent(one: SessionLine, line: SessionLine) -> bool:
    """Whether `one` is a line of another agent than `line`'s, in the same pane."""
    return one.pane == line.pane and one.agent != line.agent


def on_default(
    configured: Shown, role: str, tree: Path, lead: str
) -> tuple[Seat, Origin]:
    """A default Claude worker's seat as the lead starts it, and its origin: on Codex the seat
    of `started`; on Claude Code the agent file's own model and effort, which the Agent tool
    takes, with every field of the file."""
    if lead == codex_launch.AGENT:
        took, own = started(configured, role, tree)
        return took, origin_of(took, own, configured.source)
    path = builder_definition.definition(tree, role)
    model, effort = builder_definition.named(path)
    took = Seat(agent=configured.selected().agent, model=model, effort=effort)
    return took, origin_of(took, path, configured.source)


def origin_of(took: Seat, own: Path | None, default: str) -> Origin:
    """Each part from the agent file `own` where it names it, else from the seat's place
    `default`, else from the agent."""
    named = builder_definition.named(own) if own else (None, None)
    model_place, effort_place = (str(own) if given else default for given in named)
    return Origin(
        model=part(took.model, model_place, took.agent),
        effort=part(took.effort, effort_place, took.agent),
    )


def placed(configured: Shown) -> Origin:
    """The origin of a seat a file of the settings or a stand-in names: each part from that
    place, or from the agent where the seat leaves it out."""
    agent = configured.selected().agent
    return Origin(
        model=part(configured.model, configured.source, agent),
        effort=part(configured.effort, configured.source, agent),
    )


def part(given: str | None, place: str, agent: str) -> str:
    """Where one part of a seat comes from: `place` when the seat names it, else its agent."""
    if given is None:
        return f"{AGENTS.get(agent, agent)} chooses it"
    return place
