"""The team's file, `.lem/settings.toml` in git: the tables that guard a change, the files a
command builds, and the team's seats (docs/settings.md).

Each table is a frozen struct that refuses a key it does not know, and each field's
description is the fix a refusal of its value names. The values that a nearer file may hold
(`[seats]`, `[naps]`, `[state]`) are `shared.py`'s.
"""

from typing import Annotated, Literal

import msgspec

from lem.settings.shared import Naps, Seats, State
from lem.settings.table import Lines, Table, Words

type Land = Literal["agent", "owner"]
type Careful = Literal["owner", "agent"]
AGENT: Land = "agent"
type History = Literal["squash", "keep"]
type Kind = Literal["linear", "github"]
# A file relative to the root of the checkout, as git names it: not absolute, no `.` or `..`
# part, no empty part, no space at either end.
type BuiltPath = Annotated[
    str,
    msgspec.Meta(
        pattern=r"^(?!/)(?!.*//)(?!(?:.*/)?\.{1,2}(?:/|\Z))(?!.*/\Z)\S(?:.*\S)?\Z"
    ),
]
type Built = dict[BuiltPath, Words]


class Paths(Table, frozen=True, kw_only=True):
    """`[paths]`: the folder of the plans, the name of a plan's file, and the rulings file,
    each relative to the root of the checkout."""

    plans: Annotated[
        Words,
        msgspec.Meta(description='paths.plans: a folder, as plans = "docs/plans"'),
    ] = "docs/plans"
    plan_file: Annotated[
        Words,
        msgspec.Meta(
            description='paths.plan_file: a file name, as plan_file = "YYYY-MM-DD-<slug>.md"'
        ),
    ] = "YYYY-MM-DD-<slug>.md"
    rulings: Annotated[
        Words,
        msgspec.Meta(
            description='paths.rulings: a markdown file, as rulings = "docs/rulings.md"'
        ),
    ] = "docs/rulings.md"


class Branch(Table, frozen=True, kw_only=True):
    """`[branch]`: the base a task starts from and lands on, who merges, who merges a careful
    change, who merges a change whose decision experts of one lab settled, what lands, and the
    branches Lem never touches."""

    base: Annotated[
        Words | None,
        msgspec.Meta(
            description='branch.base: the branch a task starts from and lands on, as base = "main"'
        ),
    ] = None
    land: Annotated[
        Land, msgspec.Meta(description='branch.land: "agent" or "owner", who merges')
    ] = AGENT
    careful: Annotated[
        Careful,
        msgspec.Meta(
            description=(
                'branch.careful: "owner" or "agent", who merges a careful change; "agent" '
                'lets the merge agent merge one it finds right, and land = "owner" wins over it'
            )
        ),
    ] = "owner"
    one_lab: Annotated[
        Land,
        msgspec.Meta(
            description=(
                'branch.one_lab: "agent" or "owner", who merges a change whose decision '
                'experts of one model family settled, one alone too; "agent" keeps it green, '
                '"owner" makes it the owner\'s, and land = "owner" makes each merge the '
                "owner's"
            )
        ),
    ] = AGENT
    history: Annotated[
        History, msgspec.Meta(description='branch.history: "squash" or "keep"')
    ] = "squash"
    protected: Annotated[
        Lines,
        msgspec.Meta(description="branch.protected: the branches Lem lands nothing on"),
    ] = ()


class Checks(Table, frozen=True, kw_only=True):
    """`[checks]`: the whole suite, the tests two tasks cannot run at once, what a new
    worktree needs before its tests run, and the starts of the commands that run a test, which
    the load fence sends through `lem fence` (`hooks/test_runs.py`)."""

    commands: Annotated[
        Lines,
        msgspec.Meta(
            description="checks.commands: the whole suite, a list of commands"
        ),
    ] = ()
    serial: Annotated[
        Lines,
        msgspec.Meta(
            description="checks.serial: the tests two tasks cannot run at once, a list"
        ),
    ] = ()
    setup: Annotated[
        Lines,
        msgspec.Meta(
            description="checks.setup: what a new worktree needs first, a list"
        ),
    ] = ()
    tests: Annotated[
        Lines,
        msgspec.Meta(
            description=(
                "checks.tests: the start of each command that runs the project's tests, a "
                'list, as tests = [".venv/bin/python -I -B tests"]'
            )
        ),
    ] = ()


class Flow(Table, frozen=True, kw_only=True):
    """`[flow]`: what must never go wrong, as sentences in the owner's words."""

    topics: Annotated[
        Lines,
        msgspec.Meta(
            description="flow.topics: a list of sentences in the owner's words"
        ),
    ] = ()


class Tracker(Table, frozen=True, kw_only=True):
    """`[tracker]`: where a task's ask may come from; the table is left out with none."""

    kind: Annotated[
        Kind,
        msgspec.Meta(
            description='tracker.kind: "linear" or "github"; leave [tracker] out with none'
        ),
    ]


class Jev(Table, frozen=True, kw_only=True):
    """`[jev]`: whether the landing sends a finding to the Jev model."""

    findings: Annotated[
        bool, msgspec.Meta(description="jev.findings: true or false")
    ] = True


class Team(Table, frozen=True, kw_only=True):
    """The team's file whole."""

    paths: Paths = Paths()
    branch: Branch = Branch()
    checks: Checks = Checks()
    flow: Flow = Flow()
    seats: Seats = Seats()
    tracker: Tracker | None = None
    naps: Naps = Naps()
    state: State = State()
    jev: Jev = Jev()
    built: Annotated[
        Built,
        msgspec.Meta(
            description="built.PATH: a file relative to the root of the checkout, and the "
            'command that writes it, as "dist/app.js" = "npm run build"'
        ),
    ] = msgspec.field(default_factory=dict)
