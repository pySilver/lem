"""Which agent each job of the project's settings runs on, and what each part of an agent costs
when it is missing.

A part is required while one seat that needs it has no stand-in that can start on this machine:
`seats.standing_in` names the fallback that would take the seat at its failure, and that
fallback runs on another agent, whose own program is on the PATH. A fallback on the same agent
meets the same missing part, and the task's session has no stand-in at all. A part whose every
seat a stand-in covers is recommended; a part no seat needs has no row. The experts and the
fallback are seats a task can do without, so their agent alone is only recommended. The
brainstorm counts by where its seat comes from: at Lem's default it needs nothing, so a Mac
with only Codex needs no Claude Code for it; named by a file of the settings, its agent needs
what its job needs, as any other job's. The rule that lets Codex run `lem` is required
whatever the stand-in (`active.py`), and also for a Codex fallback of a brainstorm that counts,
whose companion runs `lem` as the seat's own does (`Needs.runs_lem`).
"""

from typing import TYPE_CHECKING, Literal, get_args

import msgspec

from lem.adapters.claude_checkouts import main_checkout
from lem.app.sessions import seats
from lem.app.sessions.seating import Shown
from lem.cli.doctor.row import RECOMMENDED, REQUIRED, Need
from lem.settings.load import settings_of
from lem.settings.places import DEFAULT
from lem.settings.seats import split

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look
    from lem.settings.load import Loaded
    from lem.settings.shared import Seats

type Job = Literal[
    "session",
    "planner",
    "builder",
    "tester",
    "writer",
    "reviewer",
    "merger",
    "brainstorm",
]
JOBS: tuple[Job, ...] = get_args(Job.__value__)
EVERY_JOB: frozenset[Job] = frozenset(JOBS)
SESSION: Job = "session"
PLANNER: Job = "planner"
BRAINSTORM: Job = "brainstorm"
# The jobs that count only while a file of the settings names their seat: the brainstorm, an
# optional step of the interview, needs no agent of its own at Lem's default.
NAMED_ONLY: frozenset[Job] = frozenset((BRAINSTORM,))
# The jobs that run `lem` themselves, so that Codex needs the developer's rule for them: the
# brainstorm's agent runs `lem ask page` and `lem decisions log` (`lem-brainstorm`, 4 and 5).
RUNS_LEM: frozenset[Job] = frozenset(
    (SESSION, PLANNER, "builder", "tester", "writer", BRAINSTORM)
)
# The jobs that run in an agterm pane with Lem's plugin and its hooks: the lead and the
# defender of the plan talk. A worker, the merge agent and an expert start with `codex exec`,
# plugins and hooks off. The brainstorm's companion runs in a pane, but its brief reads
# `lem-brainstorm` from the folder `lem version` names (`stages/brainstorm.md`, step 2), and
# the proof of the owner's pick reads its thread itself.
IN_A_PANE: frozenset[Job] = frozenset((SESSION, PLANNER))
# The jobs that get agterm's pane mail: the lead and the two agents of the plan talk. The
# brainstorm's companion gets none: the owner answers it in its own pane.
GETS_MAIL: frozenset[Job] = frozenset((SESSION, PLANNER, "reviewer"))
CLAUDE = "claude"
CODEX = "codex"


class Needs(msgspec.Struct, frozen=True, kw_only=True):
    """The agent of each job that counts, the jobs whose stand-in can start on this machine,
    the agents of the experts and the fallback, the jobs whose seat is Lem's default, the
    agent of the fallback, None when it is off, the agents of the experts alone, and the jobs
    whose seat the fallback may take, on whatever machine."""

    agents: dict[str, str]
    covered: frozenset[str] = frozenset()
    optional: frozenset[str] = frozenset()
    defaults: frozenset[str] = frozenset()
    fallback: str | None = None
    experts: frozenset[str] = frozenset()
    stand_ins: frozenset[str] = frozenset()

    @property
    def session(self) -> str:
        """The agent of the task's session."""
        return self.agents[SESSION]

    def need(self, agent: str, jobs: frozenset[Job] = EVERY_JOB) -> Need | None:
        """Required while one of `jobs` on `agent` has no stand-in, recommended when a
        stand-in covers each, None when none of them is on `agent`."""
        using = self.on(agent, jobs)
        if not using:
            return None
        return RECOMMENDED if self.covered.issuperset(using) else REQUIRED

    def runs_lem(self, agent: str) -> bool:
        """Whether an agent on `agent` runs `lem` itself: a job of `RUNS_LEM` sits on it, or the
        fallback on it stands in for a brainstorm that counts, whose companion runs `lem
        decisions log` and `lem ask took` as the seat's own does.
        """
        standing_in = BRAINSTORM in self.agents and self.fallback == agent
        return standing_in or bool(self.on(agent, RUNS_LEM))

    def on(self, agent: str, jobs: frozenset[Job] = EVERY_JOB) -> tuple[Job, ...]:
        """The jobs of `jobs` that sit on `agent`, in Lem's order."""
        listed = (job for job in JOBS if job in jobs)
        return tuple(job for job in listed if self.agents.get(job) == agent)

    def by_default(self, agent: str) -> tuple[str, ...]:
        """The jobs on `agent` whose seat no file of the settings names, in Lem's order."""
        return tuple(
            job
            for job in JOBS
            if job in self.defaults and self.agents.get(job) == agent
        )


# The jobs that count at Lem's own seats.
AT_DEFAULT = tuple(job for job in JOBS if job not in NAMED_ONLY)
# Lem's own seats, for a check whose settings do not read: every job that counts at Lem's
# default, on Claude Code.
LEMS = Needs(agents=dict.fromkeys(AT_DEFAULT, CLAUDE), defaults=frozenset(AT_DEFAULT))


def needs(look: Look) -> Needs:
    """The needs of the seats the settings of the call's repository name."""
    loaded = settings_of(main_checkout(look.folder), look.environ)
    return needs_of(look, loaded)


def needs_of(look: Look, loaded: Loaded) -> Needs:
    """The needs of the seats `loaded` names, with this machine's programs."""
    given = loaded.settings.seats
    counted = tuple(job for job in JOBS if counts(job, loaded))
    agents: dict[str, str] = {job: split(getattr(given, job)).agent for job in counted}
    fallback = fallback_of(given)
    covered = (
        job
        for job in counted
        if job != SESSION
        and stands_in(look, job, getattr(given, job), agents[job], fallback)
    )
    return Needs(
        agents=agents,
        covered=frozenset(covered),
        optional=frozenset(
            split(seat).agent for seat in (*given.experts, given.fallback) if seat
        ),
        defaults=frozenset(
            job for job in counted if loaded.sources[f"seats.{job}"] == DEFAULT
        ),
        fallback=fallback.agent,
        experts=frozenset(split(seat).agent for seat in given.experts),
        stand_ins=frozenset(
            job
            for job in counted
            if job != SESSION
            and seats.standing_in(job, getattr(given, job), fallback) is not None
        ),
    )


def counts(job: Job, loaded: Loaded) -> bool:
    """Whether `job` needs its agent: every job but the brainstorm, and the brainstorm while a
    file of the settings names its seat."""
    return job not in NAMED_ONLY or loaded.sources[f"seats.{job}"] != DEFAULT


def fallback_of(given: Seats) -> Shown:
    """The fallback as a stage opens it; `seat` false when it is off."""
    if given.fallback is False:
        return Shown(agent=None, model=None, effort=None, seat=False, source="")
    seat = split(given.fallback)
    return Shown(
        agent=seat.agent,
        model=seat.model,
        effort=seat.effort,
        seat=given.fallback,
        source="",
    )


def stands_in(look: Look, job: Job, line: str, agent: str, fallback: Shown) -> bool:
    """Whether the fallback stands in for `job`'s seat `line` on another agent than `agent`,
    whose program is on this machine."""
    took = seats.standing_in(job, line, fallback)
    if took is None:
        return False
    other = split(took).agent
    return other != agent and look.which(other) is not None
