"""The roles that Lem starts Claude Code for with flags of its own, and the words of those flags
that choose the settings, and so the login, each role loads (`seat_command.claude_settings`).

`lem seat run` starts each role in the shape its `shape_of` gives. It starts the merge agent
always, and a worker (the builder, with the investigator and the scout on its seat, the tester,
the writer) on a Codex lead, or on a Claude Code lead when a file of the settings names its seat;
at Lem's default a Claude Code lead starts the worker with its Agent tool, on the lead's own
settings. A fallback on Claude Code that may take a seat starts the same way. A Claude expert of a
Codex lead runs with a reader's flags. The planner and the reviewer talk in a pane, whose line
the harness file holds: a Claude reviewer, or a Claude fallback in its seat, starts with the
`--settings` of the guard Lem ships (`claude-code/second-opinion.md`), and the planner has no
role here.
"""

from typing import TYPE_CHECKING, get_args

import msgspec

from lem.adapters.seat_command import Access, claude_settings
from lem.adapters.seat_profile import Reach
from lem.cli.doctor import seat_needs
from lem.cli.doctor.row import RECOMMENDED, REQUIRED, Need
from lem.cli.seat.run import Role, Shape, seat_role, shape_of
from lem.kernel import paths

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

# The roles of `lem seat run` that a pane's line starts in place of it.
IN_A_PANE = frozenset(("planner", "reviewer"))
ROLES: tuple[Role, ...] = tuple(
    role for role in get_args(Role.__value__) if role not in IN_A_PANE
)
MERGER = "merger"
REVIEWER = "reviewer"
# The settings file the reviewer's pane starts Claude Code with, in Lem's files.
GUARD = ("skills", "lem", "harness", "claude-code", "reviewer-guard.json")
EXPERT = "expert"
READER: Shape = "reader"


class Use(msgspec.Struct, frozen=True, kw_only=True):
    """One role that starts Claude Code with flags of Lem's, what its lost login costs, and the
    words of its flags that choose its settings."""

    role: str
    need: Need
    words: tuple[str, ...]


def stand_in(shape: Shape, folder: Path) -> Access:
    """An access of `shape` on `folder`: its paths change no word that chooses the settings."""
    where = str(folder)
    if shape == "shell":
        return Access(shell=where)
    if shape == READER:
        return Access()
    reach = Reach(worktree=where, git_dir=where, common=where, ref="HEAD", task=where)
    return Access(reach=reach)


def own_seat(needs: seat_needs.Needs, job: str) -> bool:
    """Whether `lem seat run` starts `job`'s own seat on Claude Code."""
    if needs.agents.get(job) != seat_needs.CLAUDE:
        return False
    named = needs.session != seat_needs.CLAUDE or job not in needs.defaults
    return job == MERGER or named


def said_of(role: str) -> str:
    """How a row names `role`: the merge agent by its name, every other role by its word."""
    return "merge agent" if role == MERGER else role


def own_uses(needs: seat_needs.Needs, folder: Path) -> Iterator[Use]:
    """The roles `lem seat run` starts on their own seat on Claude Code, required unless a
    stand-in covers the seat, and those a fallback on Claude Code may take, recommended."""
    for role in ROLES:
        job = seat_role(role)
        words = claude_settings(stand_in(shape_of(role), folder))
        if own_seat(needs, job):
            need = RECOMMENDED if job in needs.covered else REQUIRED
            yield Use(role=said_of(role), need=need, words=words)
        elif needs.fallback == seat_needs.CLAUDE and job in needs.stand_ins:
            said = f"fallback as the {said_of(role)}"
            yield Use(role=said, need=RECOMMENDED, words=words)


def pane_uses(needs: seat_needs.Needs) -> Iterator[Use]:
    """The reviewer in its pane on Claude Code, whose guard file takes the place of a wrapper's
    `--settings`: required unless a stand-in covers its seat, and a Claude fallback that may take
    the seat, recommended."""
    words = ("--settings", str(paths.root().joinpath(*GUARD)))
    if needs.agents.get(REVIEWER) == seat_needs.CLAUDE:
        need = RECOMMENDED if REVIEWER in needs.covered else REQUIRED
        yield Use(role=REVIEWER, need=need, words=words)
    elif needs.fallback == seat_needs.CLAUDE and REVIEWER in needs.stand_ins:
        yield Use(role=f"fallback as the {REVIEWER}", need=RECOMMENDED, words=words)


def uses(needs: seat_needs.Needs, folder: Path) -> tuple[Use, ...]:
    """Each role this project's seats start on Claude Code with Lem's flags (`own_uses`), the
    reviewer's pane (`pane_uses`), and a Claude expert of a Codex lead, recommended."""
    found = (*own_uses(needs, folder), *pane_uses(needs))
    on_codex = needs.session != seat_needs.CLAUDE
    if not on_codex or seat_needs.CLAUDE not in needs.experts:
        return found
    words = claude_settings(stand_in(READER, folder))
    return (*found, Use(role=EXPERT, need=RECOMMENDED, words=words))
