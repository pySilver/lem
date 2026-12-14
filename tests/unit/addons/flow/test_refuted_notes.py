"""A refuted proposal gets no backlog file, and the owner's Inbox note on it is kept outside the
backlog, so that `lem proposals list` gives it with that proposal's reason and notes
(`docs/plans/2026-12-13-under-bar-defects-get-no-file.md`, criterion 5, and
`docs/plans/2026-12-14-no-worth-no-files-are-left.md`, criterion 4).

The retro of 2026-12-20 proposes three moves: the reviewer passes the first two into one item and
refutes the third, "a first-time lesson", which gets no item. The retro is told to the owner's
Inbox, and he replies with a note on the third proposal's verdict line. The import reads the
thread, since the passed proposals' item is undecided (`notes_open.opened`), and the reply is
written as Plannotator 0.29.18 writes it after his words. The judgment of the verdict keeps each
key of the judgment of Lem 0.4.33, the release before, with no item decided against.
"""

import datetime as dt
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from fakes.plannotator import FakePlannotator
from lem.addons.proposals import (
    adding,
    item_files,
    listing,
    notes_open,
    noting,
    telling,
    told_files,
    verdicting,
    verdicts,
)
from lem.addons.proposals.given import Given, RunGiven
from lem.addons.proposals.listed import RefutedOne
from lem.store import reviewer_items
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from lem.addons.proposals.judgment import Judgment

RETRO = dt.date(2026, 12, 20)
RAN = dt.datetime(2026, 12, 20, 6, 0, tzinfo=dt.UTC)
JUDGED = dt.date(2026, 12, 21)
SENT = dt.datetime(2026, 12, 21, 7, 30, tzinfo=dt.UTC)
TODAY = dt.date(2026, 12, 22)
THIRD = "retro of 2026-12-20 #3"
REASON = "a first-time lesson"
NOTE = "keep this one for January"
# The keys of the judgment `lem proposals verdict` gives in Lem 0.4.33, the release before
# (`src/lem/addons/proposals/judgment.py:Judgment` of the tag v0.4.33).
BEFORE_KEYS = frozenset(("day", "refuted", "items", "decided_against"))


def proposal(move: str) -> Given:
    """One proposal of the retro about the tests."""
    return Given(
        area="tests",
        move=move,
        body=f"Why: {move.lower()}",
        source="the task gift-note's records",
        where="tests/serve.py",
    )


def retro_judged(state: Path) -> Judgment:
    """The retro of 2026-12-20 with three proposals, the first two passed into one item and
    the third refuted; the verdict's judgment."""
    moves = (
        "Wait for the port",
        "Retry the flaky fetch",
        "Add a lesson on the plan talk",
    )
    run = RunGiven(
        read="the tasks since the last retro", proposals=tuple(map(proposal, moves))
    )
    adding.added(state, "retro", RETRO, run, RAN)
    given = verdicts.VerdictsGiven(
        verdicts=(
            verdicts.VerdictGiven(proposal="retro of 2026-12-20 #1", passed="tests"),
            verdicts.VerdictGiven(proposal="retro of 2026-12-20 #2", passed="tests"),
            verdicts.VerdictGiven(proposal=THIRD, refuted=REASON),
        ),
        titles={"tests": "The tests wait for the port"},
    )
    return verdicting.judged(state, given, JUDGED)


def reply_on(text: str, label: str) -> str:
    """The owner's reply with his note on the verdict line of the third proposal of the told
    file `text`, attached as `label`."""
    lines = text.splitlines()
    heading = lines.index(told_files.heading_of(THIRD))
    at = next(n for n in range(heading, len(lines)) if lines[n].startswith("Verdict:"))
    words = lines[at].removeprefix("> ")
    note = f'### 1. (line {at + 1}) Feedback on: "{words}"\n> {NOTE}\n'
    return (
        "See my notes.\n\n# Feedback on the attached files\n\n"
        "The following feedback is on the files you attached, one section per file and "
        f"version.\n\n## {label}\n\n"
        f"I've reviewed this document and have 1 piece of feedback:\n\n{note}\n---"
    )


def test_his_note_on_a_refuted_proposal_whose_item_is_gone_is_kept_and_listed(
    tmp_path: Path,
) -> None:
    space = workspace(tmp_path / "shop")
    state = space.state
    judgment = msgspec.json.decode(msgspec.json.encode(retro_judged(state)))
    folder = state / reviewer_items.BACKLOG
    named = [
        path.name
        for path, head in item_files.backlog_heads(folder).items()
        if THIRD in head.proposals
    ]
    assert named == []
    assert judgment.keys() >= BEFORE_KEYS
    assert judgment["decided_against"] == []
    inbox = FakePlannotator()
    told = telling.told(inbox, space.checkout, state, SENT)
    path = Path(told.sent[0].path)
    text = path.read_text(encoding="utf-8")
    section = text.split(told_files.heading_of(THIRD), 1)[1].split("\n## ", 1)[0]
    assert reviewer_items.FROM_CHECKOUT.as_posix() not in section
    label = f".lem/state/{told_files.FOLDER}/{path.name}"
    sent, _ = inbox.messages[0]
    inbox.owner_reply(sent.thread_id, reply_on(text, label))

    done = noting.imported(state, notes_open.opened(state), inbox, TODAY)

    assert done.problems == ()
    assert done.skipped == ()
    assert len(done.taken) == 1
    (refuted,) = (one for one in listing.listed(state).refuted if one.name == THIRD)
    assert isinstance(refuted, RefutedOne)
    assert refuted.reason == REASON
    assert [one.text for one in refuted.notes] == [NOTE]
