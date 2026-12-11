"""The planner's seat for the plan talk's pair (`lem seat show SLUG planner`), with the line the
pair's pane runs when the seat is Codex.

A lead opens the pair with `agtermctl session new ... --command` and the line of its defender
(`skills/lem/harness/claude-code/plan-talk.md`, step 1). A Claude Code defender's line is that
text's own. A Codex defender's line is Lem's one interactive Codex line (`codex_launch`), the
same function that gives a Codex lead's, so that it starts off the shared daemon too, which the
mailbox recipe refuses: on its seat's model and effort, its first prompt the task's
`talk-brief.md`.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.adapters import codex_launch
from lem.app.sessions import seating, seats

if TYPE_CHECKING:
    from lem.app.sessions.here import Here

# The brief of the pair's defender, in the task's folder (`stages/plan.md`, step 4).
TALK_BRIEF = "talk-brief.md"


class PairShown(seating.Shown, frozen=True, kw_only=True, omit_defaults=False):
    """The planner's seat in use, and the line the pair's pane runs for a Codex defender; None
    for a Claude Code defender, whose line `plan-talk.md` gives."""

    command: str | None


def planner_seat(here: Here, slug: str) -> PairShown:
    """The planner's seat in the task: the fallback while it stands in, else the settings';
    with the Codex defender's line when its agent is Codex."""
    seat = seats.shown(here, slug, "planner")
    command = None
    if seat.agent == codex_launch.AGENT:
        brief = here.folder(slug) / TALK_BRIEF
        command = codex_launch.line(seat.selected(), brief)
    return PairShown(**msgspec.structs.asdict(seat), command=command)
