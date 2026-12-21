"""The breaker, the ladder's counts and the decision number, one case for each input of their
rules (C103 to C109 of the merged list of 2026-12-08, part 2, keys `breaker` and `ladder`, and
C109 alone).

Each case trips a breaker or logs a decision through the command's own function
(`breaker.tripped`, `log.logged`), and gives what the record holds after it: the refusal's code,
or `taken`, and the decisions, holds and waits as they stand. The proposal's wait is read through
`propose.decide`, with a landing record that passes every other gate.
"""

import threading
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.app.decisions import breaker, listing, log, stopping
from lem.app.decisions.writing import updated
from lem.kernel.errors import Refusal
from lem.model.decisions.log import Logged
from lem.model.landing import propose
from lem.records.decisions import Answered, Breaker, Taken
from lem.records.holds import BreakerHold
from lem.store import places, tasks
from unit.asks import world as asks_world
from unit.criteria import world
from unit.criteria.world import TAKEN, outcome
from unit.landing import proposals, worlds

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.app.decisions.writing import Change
    from lem.app.wiring import Ports
    from lem.records.record import Record
    from lem.records.task import Status

PROPOSED = "proposed"
DOCUMENT = (Path(__file__).parents[1] / "addons/outside/breaker-20.md").read_text(
    encoding="utf-8"
)
LEAD = Logged(
    what="Two notes on one order", chose="both", why="nobody loses one", by="lead"
)
WORDS = "keep both notes"
# An important decision's story: a case in numbered steps, how it was had, and its cause.
STORY = (
    "1. Order 1042 has two notes.\n2. The export keeps one.",
    "derived",
    "An order has one cell for its note.",
)
BRIEF = "2026-12-02-100000-store"
REDIS = "Redis"
POSTGRES = "Postgres"
# Two personas of two model families: the `PERSONA, FAMILY` of a vote `PERSONA, FAMILY=OPTION`.
BUYER = "the buyer, opus"
CLERK = "the clerk, sol"
# How long a thread of C109 waits for the other at the barrier, or to end: for a machine under
# load, not a measurement.
LIMIT = 60

type Case = Callable[[Path], tuple[object, ...]]


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    found = world.workspace(tmp_path / "shop")
    world.task(found, status="building")
    return found


def ports_of(checkout: Path) -> Ports:
    """The ports of a case, over a model git and a local forge."""
    git = ModelGit(checkout=checkout)
    return fake_ports(git, LocalForge(remote=git))


def deciding(checkout: Path, asked: Logged) -> Callable[[], object]:
    """`lem decisions log SLUG` of the decision `asked`, with no chart."""
    return partial(
        log.logged, ports_of(checkout), checkout, world.SLUG, asked, log.Given()
    )


def tripping(checkout: Path) -> Callable[[], object]:
    """`lem decisions breaker SLUG --cause irreversible --irreversible data`, its document and
    its handoff written in the task's folder and its page made, as the agent that stops does."""
    folder = places.task_folder(checkout / places.STATE, world.SLUG)
    (folder / stopping.DOCUMENT).write_text(DOCUMENT, encoding="utf-8")
    (folder / "handoff.md").write_text("## Settled\n\n- the export\n", encoding="utf-8")
    page = asks_world.explainer(checkout, world.SLUG, "breaker")
    asked = stopping.Asked(cause="irreversible", kind="data", explainer=page.name)
    return partial(breaker.tripped, ports_of(checkout), checkout, world.SLUG, asked)


def tripped(checkout: Path) -> Breaker:
    """The breaker the case trips."""
    made = tripping(checkout)()
    assert isinstance(made, Breaker)
    return made


def help_of(number: int = 1) -> Logged:
    """His help on breaker `number`, in his words."""
    return replace(LEAD, by="owner", breaker=number, words=WORDS)


def helping(checkout: Path, number: int = 1) -> Callable[[], object]:
    """`lem decisions log SLUG --by owner --breaker NUMBER --words WORDS`."""
    return deciding(checkout, help_of(number))


def ended(checkout: Path, status: Status) -> None:
    """The task, ended with `status`."""
    updated(
        checkout / places.STATE,
        world.SLUG,
        lambda found: replace(found, task=replace(found.task, status=status)),
    )


def numbers(checkout: Path) -> tuple[int, ...]:
    """The numbers of the task's decisions and breakers on record."""
    return tuple(one.id for one in world.read(checkout).task.decisions)


def waiting(checkout: Path) -> tuple[int, ...]:
    """The numbers of the breakers that wait for the owner's help."""
    return tuple(
        one.breaker.id for one in listing.waiting(checkout, world.SLUG).waiting
    )


def kept_under_its_number(checkout: Path) -> tuple[object, ...]:
    """C103: a breaker after a decision keeps its document under its own number, and puts one
    hold on the task."""
    log.logged(ports_of(checkout), checkout, world.SLUG, LEAD, log.Given())
    made = tripped(checkout)
    folder = places.task_folder(checkout / places.STATE, world.SLUG)
    kept = (folder / made.document).read_text(encoding="utf-8")
    hold = world.read(checkout).task.hold
    return (
        made.id,
        made.document,
        kept == DOCUMENT,
        (folder / stopping.DOCUMENT).exists(),
        hold == BreakerHold(number=made.id, since=made.at),
        waiting(checkout),
    )


def second_breaker(checkout: Path) -> tuple[object, ...]:
    """C103: a second breaker while the first one waits."""
    tripped(checkout)
    return outcome(tripping(checkout)), numbers(checkout)


def on_an_ended_task(act: str, status: Status) -> Case:
    """C103: a breaker, a decision or a help (`act`) on a task that ended with `status`; the
    help is on a breaker that waited when the task ended."""

    def case(checkout: Path) -> tuple[object, ...]:
        if act == "help":
            tripped(checkout)
        before = numbers(checkout)
        ended(checkout, status)
        acts = {
            "breaker": partial(tripping, checkout),
            "decision": partial(deciding, checkout, LEAD),
            "help": partial(helping, checkout),
        }
        code = outcome(acts[act]())
        return code, numbers(checkout) == before

    return case


def proposal_of(record: Record) -> str:
    """The code of the proposal's refusal, or `proposed`, for a task at its proposal that passes
    every other gate and has the decisions and the hold of `record`."""
    task = record.task
    landing = proposals.full(decisions=task.decisions, hold=task.hold)
    found = propose.decide(landing, worlds.world(), proposals.FACTS, "Fix the login")
    return found.code if isinstance(found, Refusal) else PROPOSED


def proposal_while_it_holds(checkout: Path) -> tuple[object, ...]:
    """C104: the proposal while the breaker holds the task."""
    tripped(checkout)
    return (proposal_of(world.read(checkout)),)


def proposal_after_his_help(checkout: Path) -> tuple[object, ...]:
    """C104: the same proposal after his help on the breaker."""
    tripped(checkout)
    helping(checkout)()
    return (proposal_of(world.read(checkout)),)


def lead_names_the_breaker(checkout: Path) -> tuple[object, ...]:
    """C104: a decision of the lead that names the breaker does not clear it."""
    made = tripped(checkout)
    code = outcome(deciding(checkout, replace(LEAD, breaker=made.id)))
    return code, numbers(checkout), waiting(checkout)


def his_help(checkout: Path) -> tuple[object, ...]:
    """C104: his help ends the hold and the wait."""
    made = tripped(checkout)
    helped = log.logged(
        ports_of(checkout), checkout, world.SLUG, help_of(made.id), log.Given()
    )
    hold = world.read(checkout).task.hold
    return helped.breaker, hold, waiting(checkout)


def second_help(checkout: Path) -> tuple[object, ...]:
    """C104: a second help on the same breaker."""
    tripped(checkout)
    helping(checkout)()
    return outcome(helping(checkout)), numbers(checkout)


BREAKER = [
    pytest.param(
        kept_under_its_number,
        (2, "breaker-2.md", True, False, True, (2,)),
        id="C103-document-under-its-number-and-one-hold",
    ),
    pytest.param(
        second_breaker,
        ("breaker-waits", (1,)),
        id="C103-second-breaker-while-one-waits",
    ),
    *(
        pytest.param(
            on_an_ended_task(act, status),
            ("ended", True),
            id=f"C103-{act}-on-a-{status}-task",
        )
        for status in ("dropped", "landed")
        for act in ("breaker", "decision", "help")
    ),
    pytest.param(
        proposal_while_it_holds, ("breaker",), id="C104-proposal-while-it-holds"
    ),
    pytest.param(
        proposal_after_his_help, (PROPOSED,), id="C104-proposal-after-his-help"
    ),
    pytest.param(
        lead_names_the_breaker,
        ("decision-form", (1,), (1,)),
        id="C104-lead-decision-names-the-breaker",
    ),
    pytest.param(his_help, (1, None, ()), id="C104-his-help-ends-hold-and-wait"),
    pytest.param(
        second_help, ("no-breaker", (1, 2)), id="C104-second-help-on-one-breaker"
    ),
]


@pytest.mark.parametrize(("case", "expected"), BREAKER)
def test_breaker(checkout: Path, case: Case, expected: tuple[object, ...]) -> None:
    assert case(checkout) == expected


def by_the_personas(*votes: str) -> Case:
    """C106: a decision of the personas with `votes`, for `both`."""

    def case(checkout: Path) -> tuple[object, ...]:
        asked = replace(LEAD, by="personas", votes=votes)
        return outcome(deciding(checkout, asked)), numbers(checkout)

    return case


def answers(checkout: Path) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """The model family of each answer of the task's decisions on record, and the experts
    each names as its advisers."""
    decisions = [
        one for one in world.read(checkout).task.decisions if isinstance(one, Taken)
    ]
    families = tuple(answer.family for one in decisions for answer in one.answered)
    return families, tuple(name for one in decisions for name in one.advisers)


def by_the_experts(*picks: str, chose: str = REDIS, brief: str | None = BRIEF) -> Case:
    """C107: a decision of the experts of `brief` that chose `chose`, one answer of each family
    for each pick of `picks`: with no pick, a brief whose record holds no answer; with no
    brief, `--by experts` with no `--experts`."""

    def case(checkout: Path) -> tuple[object, ...]:
        answered = tuple(
            Answered(family=family, pick=pick)
            for family, pick in zip(("claude", "codex"), picks, strict=False)
        )
        asked = experts(chose, answered, brief)
        code = outcome(deciding(checkout, asked))
        return code, numbers(checkout), answers(checkout)

    return case


def experts(
    chose: str, answered: tuple[Answered, ...], brief: str | None = BRIEF
) -> Logged:
    """A decision of the experts of `brief`, its question and options, with its story."""
    return replace(
        LEAD,
        what="Which store?",
        chose=chose,
        by="experts",
        options=(REDIS, POSTGRES),
        answered=answered,
        brief=brief,
        story=STORY,
    )


def brief_used_twice(checkout: Path) -> tuple[object, ...]:
    """C108: a second decision of the experts' brief that fed one already."""
    agree = (
        Answered(family="claude", pick=REDIS),
        Answered(family="codex", pick=REDIS),
    )
    log.logged(
        ports_of(checkout), checkout, world.SLUG, experts(REDIS, agree), log.Given()
    )
    again = deciding(checkout, replace(experts(REDIS, agree), what="Which cache?"))
    return outcome(again), numbers(checkout)


LADDER = [
    pytest.param(
        by_the_personas(f"{BUYER}=both"), ("not-settled", ()), id="C106-one-vote"
    ),
    pytest.param(
        by_the_personas(f"{BUYER}=both", f"{CLERK}=one"),
        ("not-settled", ()),
        id="C106-a-split",
    ),
    pytest.param(
        by_the_personas(f"{BUYER}=both", f"{CLERK}=both"),
        (TAKEN, (1,)),
        id="C106-two-personas-agree",
    ),
    pytest.param(
        by_the_experts(REDIS, POSTGRES),
        ("decision-form", (), ((), ())),
        id="C107-experts-split",
    ),
    pytest.param(
        by_the_experts(REDIS, REDIS, chose=POSTGRES),
        ("decision-form", (), ((), ())),
        id="C107-chose-not-the-one-pick",
    ),
    pytest.param(
        by_the_experts(REDIS, REDIS),
        (TAKEN, (1,), (("claude", "codex"), ("fable", "astra"))),
        id="C107-experts-agree",
    ),
    # 1. A lead logs "criterion 2" --by experts with its story and no --experts.
    # 2. Lem refuses it, and the task keeps no decision.
    pytest.param(
        by_the_experts(brief=None),
        ("decision-form", (), ((), ())),
        id="C107-experts-no-brief",
    ),
    # 1. A lead logs --by experts --experts FOLDER, and FOLDER's record holds no answer yet.
    # 2. Lem refuses it, and the task keeps no decision.
    pytest.param(
        by_the_experts(),
        ("decision-form", (), ((), ())),
        id="C107-experts-brief-no-answer",
    ),
    pytest.param(brief_used_twice, ("decision-form", (1,)), id="C108-brief-used-twice"),
]


@pytest.mark.parametrize(("case", "expected"), LADDER)
def test_ladder(checkout: Path, case: Case, expected: tuple[object, ...]) -> None:
    assert case(checkout) == expected


def test_two_decisions_written_at_one_moment_get_two_numbers_and_both_stay(
    checkout: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """C109: both threads read the record of one revision before either writes, so one write
    is refused as stale and made again."""
    update = tasks.update
    calls: list[str] = []
    met = threading.Barrier(2, timeout=LIMIT)
    counting = threading.Lock()

    def meeting(state: Path, slug: str, change: Change, expect: int) -> Record:
        name = threading.current_thread().name
        with counting:
            first = name not in calls
            calls.append(name)
        if first:
            met.wait()
        return update(state, slug, change, expect)

    monkeypatch.setattr(tasks, "update", meeting)
    asked = {
        "one": replace(LEAD, what="The note's cell", chose="one cell"),
        "two": replace(LEAD, what="The note's order", chose="newest first"),
    }
    given: dict[str, int] = {}

    def write(name: str) -> None:
        made = log.logged(
            ports_of(checkout), checkout, world.SLUG, asked[name], log.Given()
        )
        given[name] = made.id

    threads = [
        threading.Thread(target=write, args=(name,), name=name) for name in asked
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=LIMIT)
    decisions = world.read(checkout).task.decisions
    on_record = {
        one.id: (one.what, one.chose) for one in decisions if isinstance(one, Taken)
    }
    found = {name: on_record.get(number) for name, number in given.items()}
    expected = {name: (one.what, one.chose) for name, one in asked.items()}
    assert (sorted(on_record), found, len(calls)) == ([1, 2], expected, 3)
