"""`lem task split` after the owner kept the task as one pull request
(`docs/plans/2026-12-12-split-refuses-after-one-pull-request.md`): his Yes to the criteria in his
Inbox with the note "One pull request", logged as his decision on the split with his reply as its
proof, refuses the lead's split that follows its own decision, and makes no part, no branch and no
change of the task (criterion 1); and of his words on the split, the newest by the moment he gave
it counts, not the one the log holds last (criterion 2).

Criterion 1's case runs each command in this process with his Inbox a fake
(`unit/owner/word_world.py`), so its task is that world's; criterion 2's splits in a real
repository with origin, as `test_split.py` does, since its split runs on the code before the
change."""

import re
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.app.tasks import ports
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.decisions import Taken
from lem.records.owner_word import OwnerWord
from lem.store import places, tasks
from unit.asks import world
from unit.owner.word_world import launched, shaped
from unit.task.test_split import (
    FEATURE,
    GROUPED,
    SHAPE,
    building_now,
    changed,
    feature,
    grouped_file,
    personas_read,
    read,
    refused,
)

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

ONE = "one pull request"
THE_SPLIT = "the split"
TWO_PARTS = "two parts: search-box, saved-filters"
PARTS = ("search-box", "saved-filters")


def named(why: str, number: int) -> bool:
    """Whether the refusal's `why` names decision `number` and the choice of one pull
    request."""
    return re.search(rf"\b{number}\b", why) is not None and ONE in why.casefold()


# Criterion 1: his Inbox Yes with the note "One pull request", then the lead's split. The
# session logs his choice as the label or as the whole sentence of his note, end mark and all
# (`stages/interview.md`); the proof takes both, and so must the split's guard.


@pytest.mark.parametrize("chose", [ONE, "One pull request."])
def test_criterion_1_his_inbox_yes_with_one_pull_request_refuses_the_leads_split(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    chose: str,
) -> None:
    slug = world.SLUG
    made = shaped(tmp_path, monkeypatch)
    world.criteria_task(made.checkout, GROUPED, shape=SHAPE)
    launched(made)
    personas_read(made.checkout, slug, GROUPED)
    ask = world.past_criteria_ask(
        made.checkout, made.inbox, world.criteria_named(made.checkout)
    )
    receipt = ask.receipt
    criteria = ask.criteria
    assert receipt is not None and criteria is not None
    made.inbox.clock = receipt.at
    answer = ThreadAnswer(selected=("Yes",), note="One pull request")
    reply = made.inbox.owner_answers(
        receipt.thread_id, {f"{receipt.message_id}/q-1": answer}, "Yes"
    )
    his = (
        *("decisions", "log", slug, "--by", "owner", "--what", THE_SPLIT),
        *("--chose", chose, "--why", "One pull request", "--reply", reply),
    )
    said = made.run(capsys, *his)
    assert said["ok"] is True, said
    approve = (
        *("criteria", "approve", slug, "--shown", criteria.shown),
        *("--question", criteria.question, "--source", "inbox", "--reply", reply),
    )
    said = made.run(capsys, *approve)
    assert said["ok"] is True, said
    tasks.update(made.state, slug, building_now, made.record().revision)
    lead = (
        *("decisions", "log", slug, "--by", "lead", "--what", THE_SPLIT),
        *("--chose", TWO_PARTS, "--why", "the plan needs nine tasks"),
    )
    said = made.run(capsys, *lead)
    assert said["ok"] is True, said
    (owner,) = [
        one
        for one in made.record().task.decisions
        if isinstance(one, Taken) and one.by == "owner"
    ]
    before = made.raw()
    path = made.checkout / "criteria-split.md"
    path.write_text(GROUPED, encoding="utf-8")
    said = made.run(capsys, "task", "split", slug, "--file", str(path))
    assert (said["code"], said["ok"]) == (1, False), said
    refusal = said["refusal"]
    assert refusal["code"] == "split", refusal
    assert named(refusal["why"], owner.id), refusal
    assert made.raw() == before
    for part in PARTS:
        assert not places.task_folder(made.state, part).exists()
    git = ports.bound(places.workspace(made.checkout)).git
    branch = f"feature/{slug}"
    assert branch not in git.heads(made.checkout)
    assert git.remote_head(made.checkout, branch) is None


# Criterion 2: his "one pull request" of 12:00 logged as decision 3, his earlier "two parts" of
# 11:00 logged after it as decision 9; his newest word is decision 3.

ELEVEN = datetime(2026, 12, 12, 11, 0, tzinfo=UTC)
NOON = datetime(2026, 12, 12, 12, 0, tzinfo=UTC)


def his_word(number: int, chose: str, said: datetime, logged: datetime) -> Taken:
    """His decision `number` on the split, `chose`, which he typed at `said` and a session
    logged at `logged`."""
    proof = OwnerWord(source="typed", quote=chose, message=chose, at=said)
    return Taken(
        id=number,
        at=logged,
        what=THE_SPLIT,
        chose=chose,
        why="the owner's word",
        by="owner",
        proof=proof,
    )


def logged_late(found: Record) -> Record:
    """His "one pull request" of 12:00 as decision 3, then his earlier "two parts" of 11:00 as
    decision 9."""
    decisions = (
        *found.task.decisions,
        his_word(3, ONE, NOON, NOON + timedelta(minutes=5)),
        his_word(9, TWO_PARTS, ELEVEN, NOON + timedelta(minutes=30)),
    )
    return replace(found, task=replace(found.task, decisions=decisions))


def test_criterion_2_his_newest_word_by_its_moment_refuses_the_split(
    tmp_path: Path,
) -> None:
    where = feature(tmp_path, GROUPED)
    changed(where, logged_late)
    before = read(where, FEATURE).revision
    found = refused(where, grouped_file(where))
    assert found.code == "split", found
    assert named(found.why, 3), found.why
    after = read(where, FEATURE)
    assert after.revision == before
    assert (after.task.status, after.task.after) == ("building", ())
    for part in PARTS:
        assert not places.task_folder(where.state, part).exists()
