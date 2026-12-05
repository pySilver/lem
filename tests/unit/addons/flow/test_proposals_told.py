"""The night's and the retro's proposals told to the owner's Inbox: one message for each day's
record whose proposals all have a verdict, its file `told/KIND-DAY-N.md` attached, and the line
of that file that names a proposal (the plan of 2026-12-05, task 5; criterion 7, and the file's
form of criterion 8)."""

import datetime as dt
import json
from dataclasses import dataclass
from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.addons.proposals import telling, told_files
from lem.addons.proposals.given import Given
from lem.app.asks import inbox
from lem.cli import lazy
from lem.kernel.errors import Refusal
from unit.addons.flow.runs import add, judge, proposal
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_inbox import Message, Sent

NIGHT = dt.date(2026, 12, 6)
MORNING = dt.datetime(2026, 12, 7, 6, 55, tzinfo=dt.UTC)
JUDGED = dt.date(2026, 12, 7)
NOW = dt.datetime(2026, 12, 7, 7, 30, tzinfo=dt.UTC)
FIRST = "night of 2026-12-06 #1"
SECOND = "night of 2026-12-06 #2"
THIRD = "night of 2026-12-06 #3"


@dataclass
class LostReply(FakePlannotator):
    """An Inbox that takes the first send and loses its reply."""

    lost: bool = True

    def send(self, message: Message) -> Sent:
        sent = super().send(message)
        if self.lost:
            self.lost = False
            raise Refusal(
                "plannotator-inbox",
                "the owner's Inbox did not answer",
                "run lem doctor",
            )
        return sent


def night_of_three(state: Path) -> None:
    """The night of 2026-12-06 with three proposals: the first refuted, the second and the
    third filed in the morning."""
    add(
        state,
        "night",
        [
            proposal("tests", "Wait for the port", "tests/serve.py"),
            proposal("tests", "Retry the flaky fetch", "tests/fetch.py"),
            proposal("board", "Show the row's age", "skills/lem/assets/board.css"),
        ],
        day=NIGHT,
        now=dt.datetime(2026, 12, 6, 23, 0, tzinfo=dt.UTC),
    )
    judge(
        state,
        [
            {"proposal": FIRST, "refuted": "the port waits already"},
            {"proposal": SECOND, "passed": "tests"},
            {"proposal": THIRD, "passed": "board"},
        ],
        {"tests": "The fetch tests retry", "board": "The row shows its age"},
        today=JUDGED,
    )


def section(text: str, name: str) -> str:
    """The part of the told file under the heading of `name`, to the next heading."""
    after = text.split(f"\n{told_files.heading_of(name)}\n", 1)[1]
    return after.split("\n## ", 1)[0]


def test_the_judged_night_reaches_the_inbox_as_one_message_with_its_file(
    tmp_path: Path,
) -> None:
    space = workspace(tmp_path)
    night_of_three(space.state)
    add(space.state, "retro", [], day=JUDGED, now=MORNING)
    fake = FakePlannotator()

    told = telling.told(fake, space.checkout, space.state, NOW)

    assert len(fake.messages) == 1
    sent, message = fake.messages[0]
    path = space.state / "told" / "night-2026-12-06-1.md"
    assert message.attachments == (str(path),)
    assert message.thread == "proposals-night-2026-12-06-1"
    assert message.idempotency_key is not None
    assert message.idempotency_key.endswith("-night-2026-12-06-1")
    assert "3 proposals" in message.body
    text = path.read_text(encoding="utf-8")
    assert told_files.names_in(text) == (FIRST, SECOND, THIRD)
    first = section(text, FIRST)
    assert "Verdict: refuted on 2026-12-07, because:" in first
    assert "> the port waits already" in first
    assert "Item: `.lem/state/backlog/wait-for-the-port.md`, decided against." in first
    for name, item in (
        (SECOND, "the-fetch-tests-retry.md"),
        (THIRD, "the-row-shows-its-age.md"),
    ):
        assert "Verdict: filed on 2026-12-07" in section(text, name)
        assert f"Item: `.lem/state/backlog/{item}`." in section(text, name)
        assert (space.state / "backlog" / item).is_file()
    receipt = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
    assert receipt["proposals"] == [1, 2, 3]
    assert (receipt["message_id"], receipt["thread_id"]) == (
        sent.message_id,
        sent.thread_id,
    )
    assert receipt["thread"] == message.thread
    assert receipt["idempotency_key"] == message.idempotency_key
    assert [one.proposals for one in told.sent] == [(FIRST, SECOND, THIRD)]
    assert [(one.record, one.why) for one in told.held] == [
        ("retro of 2026-12-07", "it holds no proposal")
    ]


def test_a_night_with_no_verdict_yet_waits_and_goes_with_the_first_run_after_it(
    tmp_path: Path,
) -> None:
    space = workspace(tmp_path)
    add(space.state, "night", [proposal("tests", "Wait for the port")], day=NIGHT)
    fake = FakePlannotator()

    waited = telling.told(fake, space.checkout, space.state, NOW)

    assert fake.messages == []
    assert [(one.record, one.why) for one in waited.held] == [
        ("night of 2026-12-06", f"no verdict yet on {FIRST}")
    ]
    assert list((space.state / "told").iterdir()) == []
    judge(
        space.state,
        [{"proposal": FIRST, "passed": "tests"}],
        {"tests": "Tests"},
        today=JUDGED,
    )
    later = telling.told(fake, space.checkout, space.state, NOW)
    assert [one.proposals for one in later.sent] == [(FIRST,)]
    again = telling.told(fake, space.checkout, space.state, NOW)
    assert (again.sent, again.held, len(fake.messages)) == ((), (), 1)


def test_a_proposal_added_to_the_day_later_goes_in_the_next_send_alone(
    tmp_path: Path,
) -> None:
    space = workspace(tmp_path)
    night_of_three(space.state)
    fake = FakePlannotator()
    telling.told(fake, space.checkout, space.state, NOW)
    added: list[Given] = [proposal("docs", "Name the told folder", "docs/settings.md")]
    add(space.state, "night", added, day=NIGHT, now=MORNING)
    fourth = "night of 2026-12-06 #4"
    judge(
        space.state, [{"proposal": fourth, "refuted": "task 7 writes it"}], today=JUDGED
    )

    told = telling.told(fake, space.checkout, space.state, NOW)

    second = space.state / "told" / "night-2026-12-06-2.md"
    assert [one.path for one in told.sent] == [str(second)]
    assert told_files.names_in(second.read_text(encoding="utf-8")) == (fourth,)
    assert second.read_text(encoding="utf-8").startswith(
        "# The night's proposals of 2026-12-06, part 2\n"
    )
    assert len(fake.messages) == 2


def test_a_send_whose_reply_was_lost_goes_again_as_it_is_under_its_key(
    tmp_path: Path,
) -> None:
    space = workspace(tmp_path)
    night_of_three(space.state)
    fake = LostReply()

    with pytest.raises(Refusal) as caught:
        telling.told(fake, space.checkout, space.state, NOW)
    assert caught.value.code == "told-unsent"
    assert (
        "night-2026-12-06-1.md (the owner's Inbox did not answer)" in caught.value.why
    )
    path = space.state / "told" / "night-2026-12-06-1.md"
    first = path.read_text(encoding="utf-8")
    assert not path.with_suffix(".json").exists()

    told = telling.told(fake, space.checkout, space.state, NOW)

    assert [one.replayed for one in told.sent] == [True]
    assert len(fake.messages) == 1
    assert path.read_text(encoding="utf-8") == first
    assert sorted(one.name for one in path.parent.iterdir()) == [
        "night-2026-12-06-1.json",
        "night-2026-12-06-1.md",
    ]


def test_with_no_inbox_that_runs_the_tell_is_refused_and_writes_nothing(
    tmp_path: Path,
) -> None:
    space = workspace(tmp_path)
    night_of_three(space.state)

    with pytest.raises(Refusal) as caught:
        telling.told(
            FakePlannotator(inbox_runs=False), space.checkout, space.state, NOW
        )

    assert caught.value.code == inbox.NO_INBOX
    assert not (space.state / "told").exists()


def test_a_proposal_s_own_headings_are_quoted_and_name_no_proposal(
    tmp_path: Path,
) -> None:
    space = workspace(tmp_path)
    body = f"# Not a heading of the file\n\n{told_files.heading_of(FIRST)}\n\nThe rest."
    given = Given(
        area="tests", move="## Wait for the port", body=body, source="s", where="w"
    )
    add(space.state, "night", [given, proposal("tests", "Two")], day=NIGHT)
    judge(
        space.state,
        [
            {"proposal": FIRST, "passed": "tests"},
            {"proposal": SECOND, "passed": "tests"},
        ],
        {"tests": "Tests"},
        today=JUDGED,
    )
    telling.told(FakePlannotator(), space.checkout, space.state, NOW)

    text = (space.state / "told" / "night-2026-12-06-1.md").read_text(encoding="utf-8")
    lines = text.splitlines()
    assert told_files.names_in(text) == (FIRST, SECOND)
    assert "> ## Wait for the port" in lines
    assert f"> {told_files.heading_of(FIRST)}" in lines
    second = lines.index(told_files.heading_of(SECOND)) + 1
    quoted = lines.index(f"> {told_files.heading_of(FIRST)}") + 1
    assert told_files.proposal_at(text, quoted) == FIRST
    assert told_files.proposal_at(text, second) == SECOND
    assert told_files.proposal_at(text, second + 2) == SECOND


TOLD = """# The night's proposals of 2026-12-06

Each proposal with the reviewer's verdict.

## night of 2026-12-06 #1

> ## night of 2026-12-06 #2

## night of 2026-12-06 #2

> the body
"""


@pytest.mark.parametrize(
    ("line", "named"),
    [
        (1, None),
        (3, None),
        (5, FIRST),
        (6, FIRST),
        (7, FIRST),
        (9, SECOND),
        (11, SECOND),
        (0, None),
        (12, None),
    ],
)
def test_a_line_of_the_told_file_belongs_to_the_nearest_lem_heading_at_or_above_it(
    line: int, named: str | None
) -> None:
    assert told_files.proposal_at(TOLD, line) == named


def test_the_command_tells_through_the_inbox_of_its_checkout(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    space = workspace(tmp_path)
    night_of_three(space.state)
    fake = FakePlannotator()
    monkeypatch.setattr(inbox, "bound", lambda folder, environ: fake)

    code = lazy.main(["--repo", str(space.checkout), "proposals", "tell"])

    printed = json.loads(capsys.readouterr().out)
    assert code == 0, printed
    assert [one["proposals"] for one in printed["result"]["sent"]] == [
        [FIRST, SECOND, THIRD]
    ]
    assert len(fake.messages) == 1
