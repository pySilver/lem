"""The owner's Inbox note on a refuted proposal whose item file is gone is kept outside the
backlog, and `lem proposals list` gives it with that proposal's notes
(`docs/plans/2026-12-13-under-bar-defects-get-no-file.md`, criterion 5).

The retro of 2026-12-20 proposes three moves: the reviewer passes the first two into one item and
refutes the third, whose `worth: no` item is then gone. The retro is told to the owner's Inbox,
and he replies with a note on the third proposal's verdict line. The import reads the thread, since
the passed proposals' item is undecided (`notes_open.opened`), and the reply is written as
Plannotator 0.29.18 writes it after his words.
"""

import datetime as dt
from pathlib import Path

from fakes.plannotator import FakePlannotator
from lem.addons.proposals import (
    adding,
    heads,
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

RETRO = dt.date(2026, 12, 20)
RAN = dt.datetime(2026, 12, 20, 6, 0, tzinfo=dt.UTC)
JUDGED = dt.date(2026, 12, 21)
SENT = dt.datetime(2026, 12, 21, 7, 30, tzinfo=dt.UTC)
TODAY = dt.date(2026, 12, 22)
THIRD = "retro of 2026-12-20 #3"
NOTE = "keep this one for January"


def proposal(move: str) -> Given:
    """One proposal of the retro about the tests."""
    return Given(
        area="tests",
        move=move,
        body=f"Why: {move.lower()}",
        source="the task gift-note's records",
        where="tests/serve.py",
    )


def retro_judged(state: Path) -> None:
    """The retro of 2026-12-20 with three proposals, the first two passed into one item and
    the third refuted."""
    moves = ("Wait for the port", "Retry the flaky fetch", "Time each fixture")
    run = RunGiven(
        read="the tasks since the last retro", proposals=tuple(map(proposal, moves))
    )
    adding.added(state, "retro", RETRO, run, RAN)
    given = verdicts.VerdictsGiven(
        verdicts=(
            verdicts.VerdictGiven(proposal="retro of 2026-12-20 #1", passed="tests"),
            verdicts.VerdictGiven(proposal="retro of 2026-12-20 #2", passed="tests"),
            verdicts.VerdictGiven(
                proposal=THIRD, refuted="the fixtures are timed already"
            ),
        ),
        titles={"tests": "The tests wait for the port"},
    )
    verdicting.judged(state, given, JUDGED)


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
    retro_judged(state)
    inbox = FakePlannotator()
    told = telling.told(inbox, space.checkout, state, SENT)
    folder = state / reviewer_items.BACKLOG
    (gone,) = heads.refuted_items(item_files.backlog_heads(folder))[THIRD]
    gone.unlink()
    path = Path(told.sent[0].path)
    label = f".lem/state/{told_files.FOLDER}/{path.name}"
    sent, _ = inbox.messages[0]
    inbox.owner_reply(sent.thread_id, reply_on(path.read_text(encoding="utf-8"), label))

    done = noting.imported(state, notes_open.opened(state), inbox, TODAY)

    assert done.problems == ()
    assert done.skipped == ()
    assert len(done.taken) == 1
    (refuted,) = (one for one in listing.listed(state).refuted if one.name == THIRD)
    assert isinstance(refuted, RefutedOne)
    assert [one.text for one in refuted.notes] == [NOTE]
