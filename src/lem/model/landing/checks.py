"""`polish` and `checks`: the standard track's polish pass, and the project's commands on the
tip that will be proposed (`landing.md` C, rows 3 and 4).

The checks hold while a passed run covers the tip with the commands as they are now
(`land.gate_holds` on `main`), on the base it ran on: a move of origin's base after the run does
not undo it, outside a round that counts a run only on the new base (`moved_base.py`). What a
run refuses before its first command and after its last is decided here from the facts the step
gathered; the run itself is `app/landing/checks_run.py`.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel import files
from lem.kernel.errors import Refusal
from lem.model.landing import checks_red, moved_base, polish
from lem.model.landing.feature import NO_POLISH
from lem.model.landing.world import Due, Held, Rules, World
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.records.criteria import Criteria
    from lem.records.landing.checks import Checked
    from lem.records.record import Record
    from lem.records.red import Red

STEP = "checks"
POLISH = "polish"
# The characters of a commit that a line for the owner names.
SHORT = 9
MOVED = "the tests of the criteria changed since the checks ran"
UNHEARD = (
    "the run of the criteria's tests on record keeps no branch output: a run of the release "
    "before"
)


def inputs(rules: Rules, plan: str | None = None) -> str:
    """One digest of the commands, serial, setup, source of the commands, and plan path."""
    return files.digest(
        msgspec.json.encode(
            (rules.commands, rules.serial, rules.setup, rules.own_checks, plan)
        )
    )


def polished(record: Record, world: World) -> Held | Due:
    """The polish pass of the standard track: due until one is done for this landing. That
    its last commit is still in the tip is the checks' look before their first command
    (`unpolished`), which gives the pass back when it is not. A feature has none: each of its
    parts had its own."""
    shape = record.task.shape
    if shape is None or shape.track == "small":
        return Held(why="the fast track has no polish pass")
    if world.feature is not None:
        return Held(why=NO_POLISH)
    done = (record.landing or Landing()).polished
    slug = record.task.slug
    if done is None:
        return Due(
            step=POLISH,
            why=f"{slug} takes the standard track, and no polish pass is on record for "
            f"this landing: `lem land polish {slug}` starts it",
        )
    if done.after is None:
        return unfinished(record, done.before)
    after = done.after[:SHORT]
    return Held(why=f"the polish pass is done at {after}")


def unfinished(record: Record, before: str) -> Due:
    """The polish pass that started at `before` and is not done: after its builder, or, when
    its `--done` named tests the base broke, after the landing's repair builder, whose repair
    `--done` checks (`polish.current`)."""
    since, slug = before[:SHORT], record.task.slug
    named = polish.current(record)
    if not named:
        return Due(
            step=POLISH,
            why=f"the polish pass started at {since} and is not done: after its builder, "
            f"`lem land polish {slug} --done` checks what it did",
        )
    tests = (f"criterion {one.criterion}, `{one.command}`" for one in named)
    listed = ", ".join(tests)
    return Due(
        step=POLISH,
        why=f"the polish pass started at {since} and is not done, and the base broke the "
        f"tests its `--done` named ({listed}): after the landing's repair builder, "
        f"`lem land polish {slug} --done` checks the repair",
    )


def holds(record: Record, world: World) -> Held | Due:
    """Whether a passed run covers the tip with the commands as they are now: on the base it
    ran on, except in a round of `preparing` that counts a run only on origin's base as it is
    now (`moved_base.strict`). A run of the criteria's tests on record that kept no branch
    output, a run of the release before, makes the checks due again, so that they run those
    tests again before any review reads that run (`unheard`); so does one that ran on a tip
    the passed checks cover (`covered`) and did not hold (`refuted`), whatever a review said
    of it."""
    landing = record.landing or Landing()
    checked = landing.checked
    if (
        checked is None
        or (checked.tip != world.tip and not world.items_from(checked.tip))
        or (
            landing.phase == "preparing"
            and checked.base != world.base
            and moved_base.strict(record, world.rules.land) is not None
        )
    ):
        return Due(step=STEP, why="no run of the checks covers this tip on its base")
    plan = record.task.plan
    plan_path = plan.path if plan else None
    if checked.inputs != inputs(world.rules, plan_path):
        return Due(
            step=STEP,
            why="the check definitions changed since the run: commands, serial, setup "
            "or the plan path",
        )
    if checked.outcome != "passed":
        return Due(step=STEP, why=f"the checks of this tip are {checked.outcome}")
    why = undone(record.task.criteria, checked, covered(checked, world))
    if why is not None:
        return Due(step=STEP, why=why)
    return Held(why="the checks passed on this tip")


def covered(checked: Checked, world: World) -> frozenset[str]:
    """The tips the passed checks cover: the checked tip, and the tip of now when it only adds
    the items `file` committed after it (`World.items_from`)."""
    tip = world.tip
    if tip is not None and world.items_from(checked.tip):
        return frozenset((checked.tip, tip))
    return frozenset((checked.tip,))


def undone(criteria: Criteria, checked: Checked, tips: frozenset[str]) -> str | None:
    """Why the criteria's tests undo the passed checks: they changed since the checks ran, a
    run of them on a tip the checks cover (`tips`) did not hold (`refuted`), or the run on
    record kept no branch output (`unheard`). None when none of these is so."""
    if checked.criteria_digest != criteria.digest:
        return MOVED
    failed = refuted(criteria.red, tips)
    if failed is not None:
        return failed
    return UNHEARD if unheard(criteria.red) else None


def refuted(red: Red | None, tips: frozenset[str]) -> str | None:
    """Why the run of the criteria's tests on record undoes the passed checks of `tips`: it ran
    on one of them and did not hold, in the words of its check (`checks_red.failed`), which
    name the criterion and its test. The checks run those tests again (`checks_judge.taken`
    takes no run that did not hold), so a run that fails again keeps them red with these
    words. None for a run that holds, and for one of a tip the checks do not cover."""
    if red is None or red.inputs.tip not in tips:
        return None
    refusal = checks_red.failed(red)
    return None if refusal is None else refusal.why


def unheard(red: Red | None) -> bool:
    """Whether the run of the criteria's tests on record kept no branch output for a test: a
    run of the release before. The landing does not take it (`checks_judge.taken`), and its
    checks run the tests again (`holds`), so that the review always reads what each test
    printed on the branch."""
    if red is None:
        return False
    return any(test.branch_output is None for test in red.tests)


def decide(record: Record, world: World) -> Refusal | None:
    """Why the checks may not start: no command to run (`land.checks_ready` on `main`)."""
    if world.rules.commands:
        return None
    slug = record.task.slug
    return Refusal(
        "no-checks",
        "the checks have no command to run, and checks that ran nothing show nothing: the "
        "project has no command in its checks in the main checkout's .lem/settings.toml",
        f"add the commands to checks.commands there, then run `lem land checks {slug}` "
        "again",
    )


def unpolished(record: Record, *, in_tip: bool) -> Refusal | None:
    """Why the checks may not run for want of the polish pass (`land.polish_missing` on
    `main`): its last commit is not in the tip, so the branch was rewritten after the pass by
    something else than `lem land base`. None on the fast track, and while the pass holds."""
    done = (record.landing or Landing()).polished
    if done is None or done.after is None or in_tip:
        return None
    slug, after = record.task.slug, done.after[:SHORT]
    return Refusal(
        "no-polish",
        f"the tip does not hold the polish pass's last commit ({after}): the "
        "branch was rewritten after the pass by something else than `lem land base`",
        f"the pass runs again: `lem land polish {slug}`, its builder, and `--done`",
    )


def moved(before: Criteria, now: Criteria) -> Refusal | None:
    """Why a run of the criteria's tests is not one to keep: the criteria, their tests among
    them, changed since it began (`land.checks_body` on `main` read them again after the
    commands). The contract's own mark (`model/criteria/contract.py`) takes this place once the
    step `criteria` joins."""
    if (before.digest, before.criteria, before.approvals) == (
        now.digest,
        now.criteria,
        now.approvals,
    ):
        return None
    return Refusal(
        "contract-moved",
        "the criteria changed while the checks ran, so their run is not one of the criteria "
        "of now",
        "the checks run again on the criteria of now: lem land next names the step",
    )
