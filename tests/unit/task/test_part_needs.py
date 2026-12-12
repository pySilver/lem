"""Each part of a split names the parts it needs (`docs/plans/2026-12-12-split-names-what-each-
part-needs.md`, task 1): a heading's mark `(after SLUG, ...)` queues the part after those parts
only (criteria 1 and 3), a mark that names no part above its heading is refused before any
record (criterion 4), the mark is no word of the part's ask (criterion 5), a marked heading in
the owner's own approval is his order and a heading a lead gave or an approval without him is
not (criterion 8), and a split run again over parts made before reads the wait that a newer
approval of his adds, and its fix keeps his order (criterion 8).

Each case calls the rules of the split with the criteria as the owner's page holds them, parsed
as `lem task split` parses its file, and checks the parts and the records they give."""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import record
from lem.kernel.errors import Refusal
from lem.model.criteria import digest
from lem.model.criteria.read import sheet_of
from lem.model.task import part_carry, part_criteria, part_record, parts
from lem.records.approvals import Approval
from lem.records.criteria import Criteria
from lem.records.task import Shape

if TYPE_CHECKING:
    from lem.records.approvals import ApprovedBy
    from lem.records.criterion import Criterion
    from lem.records.task import Task

FEATURE = "saved-items"
NOW = datetime(2026, 12, 12, 10, 0, tzinfo=UTC)
SHAPE = Shape(type="feat", why="a new feature", track="full", then="lead")
SIZE = "Size: full, because the server, the iOS app and the Android app save items."
SAVE = "### save-endpoint: the server saves an item"
IOS = "### ios-save-button: the iOS app saves the item it shows"
ANDROID = "### android-saved-list: the Android app lists the saved items"
SHARE = "### share-link: a saved item gets a link to share"
INDEPENDENT = " (independent)"
AFTER_SAVE = " (after save-endpoint)"
# One criterion under each heading, in the order of the headings.
TEXTS = (
    "The server saves an item: a POST of item 7 answers 201, and item 7 is saved.",
    "The iOS app saves the item it shows: a tap on Save of item 7 saves item 7.",
    "The Android app lists the saved items: items 7 and 9 saved show 2 rows.",
    "A saved item gets a link to share: item 7 saved gets a link that opens item 7.",
)


def criteria_of(*headings: str) -> tuple[Criterion, ...]:
    """The criteria of a page with one criterion of TEXTS under each heading, in order."""
    rows = ["## Acceptance criteria", "", SIZE, ""]
    for number, heading in enumerate(headings, start=1):
        rows += [heading, "", f"{number}. {TEXTS[number - 1]}", ""]
    return sheet_of("\n".join(rows), "criteria.md").criteria


def flat(criteria: tuple[Criterion, ...]) -> tuple[Criterion, ...]:
    """The same criteria under no heading: a page the owner approved with no part's heading."""
    return tuple(replace(criterion, part=None) for criterion in criteria)


def approval_of(
    criteria: tuple[Criterion, ...], by: ApprovedBy, number: int = 1
) -> Approval:
    """An approval of `criteria`, given by `by`."""
    return Approval(
        number=number,
        at=NOW,
        by=by,
        size="full",
        why=SIZE,
        digest=digest.of_texts("full", criteria),
        criteria=criteria,
    )


def feature_of(own: tuple[Criterion, ...], *approvals: Approval) -> Task:
    """The feature, building, with its own criteria `own` and the approvals given."""
    criteria = Criteria(
        size="full",
        why=SIZE,
        criteria=own,
        digest=digest.of_tests("full", own),
        approvals=approvals,
    )
    return record(
        FEATURE,
        ask="items can be saved",
        status="building",
        shape=SHAPE,
        criteria=criteria,
    ).task


def tasks_of(feature: Task, found: tuple[parts.Part, ...]) -> tuple[Task, ...]:
    """The task of each part, as the split writes it from the feature's newest approval."""
    approval = feature.criteria.approvals[-1]
    return tuple(
        part_record.part_task(
            feature, part, part_carry.carried(feature, approval, part.criteria), NOW
        )
        for part in found
    )


def owners(*headings: str) -> tuple[Task, ...]:
    """The task of each part of the owner's yes to criteria under `headings`."""
    criteria = criteria_of(*headings)
    feature = feature_of(criteria, approval_of(criteria, "owner"))
    return tasks_of(feature, parts.parts_of(FEATURE, criteria))


# Criterion 1: a part waits only for the part its mark names


def test_a_part_after_save_endpoint_is_queued_after_it_only() -> None:
    found = owners(SAVE + INDEPENDENT, IOS + AFTER_SAVE, ANDROID + AFTER_SAVE)
    assert [(task.slug, task.status, task.after) for task in found] == [
        ("save-endpoint", "shaping", ()),
        ("ios-save-button", "queued", ("save-endpoint",)),
        ("android-saved-list", "queued", ("save-endpoint",)),
    ]


# Criterion 3: a part that names two parts waits for both


def test_a_part_that_names_two_parts_waits_for_both() -> None:
    criteria = criteria_of(
        SAVE + INDEPENDENT,
        IOS + AFTER_SAVE,
        ANDROID + INDEPENDENT,
        SHARE + " (after save-endpoint, ios-save-button)",
    )
    found = parts.parts_of(FEATURE, criteria)
    assert [(part.slug, part.after) for part in found] == [
        ("save-endpoint", ()),
        ("ios-save-button", ("save-endpoint",)),
        ("android-saved-list", ()),
        ("share-link", ("save-endpoint", "ios-save-button")),
    ]


# Criterion 4: a mark that names no part above its heading is refused


@pytest.mark.parametrize(
    ("headings", "named"),
    [
        pytest.param(
            (
                SAVE + INDEPENDENT,
                IOS + " (after android-saved-list)",
                ANDROID + AFTER_SAVE,
            ),
            "android-saved-list",
            id="a-part-below",
        ),
        pytest.param(
            (SAVE + INDEPENDENT, IOS + " (after web-save-button)"),
            "web-save-button",
            id="no-part-of-the-split",
        ),
        pytest.param(
            (SAVE + INDEPENDENT, IOS + " (after ios-save-button)"),
            "ios-save-button",
            id="the-part-itself",
        ),
    ],
)
def test_a_mark_that_names_no_part_above_is_refused(
    headings: tuple[str, ...], named: str
) -> None:
    with pytest.raises(Refusal) as refused:
        parts.parts_of(FEATURE, criteria_of(*headings))
    found = refused.value
    assert (found.code, "ios-save-button" in found.why, named in found.why) == (
        "split",
        True,
        True,
    )


# Criterion 5: the mark is no word of the part's ask


def test_a_parts_ask_is_its_heading_without_the_mark() -> None:
    found = owners(SAVE + INDEPENDENT, IOS + AFTER_SAVE)
    assert [task.ask for task in found] == [
        "the server saves an item",
        "the iOS app saves the item it shows",
    ]


# Criterion 8: a marked heading in his own approval is his order; a lead's heading is not


def test_a_marked_heading_is_his_order_only_in_his_own_approval() -> None:
    headed = criteria_of(SAVE + INDEPENDENT, IOS + AFTER_SAVE)
    his = owners(SAVE + INDEPENDENT, IOS + AFTER_SAVE)[1]
    alone = feature_of(headed, approval_of(headed, "alone"))
    without_him = tasks_of(alone, parts.parts_of(FEATURE, headed))[1]
    leads = feature_of(headed, approval_of(flat(headed), "owner"))
    over_his_flat_yes = tasks_of(leads, parts.parts_of(FEATURE, headed))[1]
    assert [
        (task.after, task.order is not None)
        for task in (his, without_him, over_his_flat_yes)
    ] == [
        (("save-endpoint",), True),
        (("save-endpoint",), False),
        (("save-endpoint",), False),
    ]


# Criterion 8, a split run again: a newer approval of his that adds a mark reaches a part made
# before, and the read its fix gives keeps his order


def test_a_split_again_refuses_a_made_part_that_lacks_the_wait_of_his_newer_approval() -> (
    None
):
    first = criteria_of(SAVE, IOS + INDEPENDENT, ANDROID + INDEPENDENT)
    newer = criteria_of(SAVE, IOS + INDEPENDENT, ANDROID + " (after ios-save-button)")
    then = feature_of(first, approval_of(first, "owner"))
    made = tuple(
        part_record.part_record(
            then,
            part,
            part_carry.carried(then, then.criteria.approvals[-1], part.criteria),
            NOW,
        )
        for part in parts.parts_of(FEATURE, first)
    )
    assert [one.task.after for one in made] == [(), (), ()]
    now = feature_of(first, approval_of(first, "owner"), approval_of(newer, "owner", 2))
    with pytest.raises(Refusal) as refused:
        part_criteria.stale(made, now)
    found = refused.value
    ordered = parts.parts_of(FEATURE, newer)[2]
    order = part_carry.order_of(now, ordered)
    assert (
        found.code,
        "android-saved-list" in found.why,
        "ios-save-button" in found.fix,
        order is not None and order in found.fix,
    ) == ("split-moved", True, True, True)
