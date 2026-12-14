"""A repository's review in the owner's Inbox: one thread, at most 5 questions chosen by harm, no
message when the choice did not change, and the withdrawal of its questions when no finding is
open (`docs/plans/2026-12-13-repository-review-one-message.md`, criteria 2 to 5).

The records are written by the app's own add and verdict (`adding.added`, `verdicting.judged`), as
`lem proposals add` and `lem proposals verdict` write them; the review by the retro's two commands
of step 7, `lem proposals review` (`review_due.reviewed`) and `lem proposals tell`
(`telling.told`), on the fake Inbox. A review goes with an explainer page that names each finding
it asks, as the retro's agent makes it.
"""

import datetime as dt
import shutil
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.addons.proposals import (
    adding,
    review_due,
    review_findings,
    review_sent,
    telling,
    verdicting,
    verdicts,
)
from lem.addons.proposals.given import Given, RunGiven
from lem.kernel.errors import Refusal
from lem.store import reviewer_items
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from lem.addons.proposals.record import Kind

MON = dt.date(2026, 12, 14)
TUE = dt.date(2026, 12, 15)
WED = dt.date(2026, 12, 16)
# The retro's count of builder decisions, as the last line of its run's read.
COUNT = "builder decisions the plan did not take: 7 in 2 tasks (gift-note 4, export 3)"


def at(day: dt.date, hour: int) -> dt.datetime:
    """The moment `hour` o'clock of `day`."""
    return dt.datetime.combine(day, dt.time(hour), tzinfo=dt.UTC)


class Lem:
    """Lem's repository with its state folder, and the fake Inbox of the owner, who answers
    nothing."""

    def __init__(self, tmp_path: Path) -> None:
        space = workspace(tmp_path / "lem")
        self.checkout = space.checkout
        self.state = space.state
        self.pages = tmp_path / "pages"
        self.pages.mkdir()
        self.inbox = FakePlannotator()

    def ran(
        self, kind: Kind, day: dt.date, moves: tuple[str, ...], *, count: bool = False
    ) -> tuple[str, ...]:
        """A run of `kind` on `day` that proposes `moves`, its read ending with the retro's
        count when `count`; the names its proposals get."""
        read = f"the tasks since the last {kind}\n{COUNT}" if count else "the code"
        given = tuple(
            Given(
                area="tests",
                move=move,
                body=f"Why: {move.lower()}",
                source="the records",
                where="tests/serve.py",
            )
            for move in moves
        )
        hour = 6 if kind == "retro" else 3
        added = adding.added(
            self.state, kind, day, RunGiven(read=read, proposals=given), at(day, hour)
        )
        return tuple(added.names)

    def judged(
        self,
        day: dt.date,
        harms: dict[str, int],
        fixed: tuple[str, ...] = (),
        refuted: tuple[str, ...] = (),
    ) -> None:
        """The judge on `day`: it passes each proposal of `harms` with its harm, refutes each
        of `refuted`, and closes each open finding of `fixed` as fixed on the code."""
        passes = tuple(
            verdicts.VerdictGiven(
                proposal=name, passed="tests", harm=harm, why=f"{name} costs a run"
            )
            for name, harm in harms.items()
        )
        refutes = tuple(
            verdicts.VerdictGiven(proposal=name, refuted="the code holds it already")
            for name in refuted
        )
        given = verdicts.VerdictsGiven(
            verdicts=(*passes, *refutes),
            fixed=tuple(
                verdicts.FixedGiven(proposal=name, reason="the code holds it now")
                for name in fixed
            ),
        )
        verdicting.judged(self.state, given, day)

    def reviewed(self, day: dt.date) -> review_due.Reviewed:
        """`lem proposals review` of the retro on `day`."""
        return review_due.reviewed(self.state, self.checkout, day)

    def page_of(self, due: review_due.Reviewed) -> str | None:
        """The explainer page of the findings `due` prints when a review is due, which names
        each; its path, or None when no review is due."""
        if due.due != review_sent.REVIEW:
            return None
        names = "".join(f"<li>{one.name}</li>" for one in due.findings)
        path = self.pages / f"page-{due.entry.number if due.entry else 0}.html"
        path.write_text(f"<html><body><ul>{names}</ul></body></html>", "utf-8")
        return str(path)

    def told(self, day: dt.date) -> telling.Telling:
        """Step 7 of the retro on `day`: `lem proposals review`, then one `lem proposals
        tell`, with the explainer page of the findings it prints when a review is due."""
        page = self.page_of(self.reviewed(day))
        return telling.told(self.inbox, self.checkout, self.state, at(day, 7), page)

    def states(self) -> list[tuple[int, str, str]]:
        """Each entry of the review thread: its number, kind and state."""
        entries = review_sent.read(self.state).entries
        return [(one.number, one.kind, one.state) for one in entries]


def monday(lem: Lem) -> tuple[str, ...]:
    """Monday's retro: 4 proposals, which the judge passes with the harms 4, 3, 2 and 1, and
    its review, which the owner does not answer; their names."""
    found = lem.ran("retro", MON, ("Wait", "Retry", "Time", "Name"))
    lem.judged(MON, dict(zip(found, (4, 3, 2, 1), strict=True)))
    told = lem.told(MON)
    assert told.went == "review", told
    return found


def test_a_night_and_a_retro_of_one_day_give_one_review_in_one_thread(
    tmp_path: Path,
) -> None:
    lem = Lem(tmp_path)
    (night,) = lem.ran("night", MON, ("Wait for the port",))
    (retro,) = lem.ran("retro", MON, ("Retry the fetch",), count=True)
    lem.judged(MON, {night: 3, retro: 2})

    told = lem.told(MON)

    assert told.went == "review"
    ((sent, message),) = lem.inbox.messages
    assert message.thread == review_sent.THREAD
    assert set(told.asked) == {night, retro}
    attached = {Path(one).name for one in message.attachments}
    assert {"night-2026-12-14-1.md", "retro-2026-12-14-1.md"} <= attached
    assert len(sent.questions) == 2


def test_the_review_asks_the_5_most_harmful_open_findings_and_the_sixth_stays_unasked(
    tmp_path: Path,
) -> None:
    lem = Lem(tmp_path)
    mon = monday(lem)
    tue = lem.ran("night", TUE, ("Pin", "Cache", "Split"))
    lem.judged(TUE, dict(zip(tue, (5, 1, 2), strict=True)), fixed=(mon[1],))

    due = lem.reviewed(TUE)

    assert due.due == "review"
    asked = [one.name for one in due.findings]
    assert asked == [tue[0], mon[0], mon[2], tue[2], mon[3]]
    unasked = {one.name for one in review_findings.open_of(lem.state)} - set(asked)
    assert unasked == {tue[1]}
    backlog = lem.state / reviewer_items.BACKLOG
    assert not backlog.exists() or not any(backlog.iterdir())


def test_a_new_choice_replaces_the_review_and_the_same_choice_sends_nothing(
    tmp_path: Path,
) -> None:
    lem = Lem(tmp_path)
    mon = monday(lem)
    (monday_sent, _) = lem.inbox.messages[0]
    tue = lem.ran("night", TUE, ("Pin", "Cache", "Split"))
    lem.judged(TUE, dict(zip(tue, (5, 1, 2), strict=True)), fixed=(mon[1],))

    lem.told(TUE)

    tuesday_sent, tuesday = lem.inbox.messages[1]
    assert tuesday_sent.thread_id == monday_sent.thread_id
    prompts = [one.prompt for one in tuesday_sent.questions]
    assert len(prompts) == 5
    assert all(one.startswith("The review of 2026-12-15: ") for one in prompts), prompts
    replaced = {
        each.strip()
        for line in tuesday.body.splitlines()
        if line.startswith("Replaces: ")
        for each in line.removeprefix("Replaces: ").split(",")
    }
    old = {f"{monday_sent.message_id}/{one.key}" for one in monday_sent.questions}
    assert replaced == old
    assert lem.states() == [(1, "review", "replaced"), (2, "review", "sent")]
    sends = len(lem.inbox.sends)

    again = lem.told(TUE)
    wednesday = lem.told(WED)

    assert (again.went, wednesday.went) == ("nothing", "nothing")
    assert len(lem.inbox.sends) == sends


def test_with_no_finding_open_the_count_goes_and_withdraws_the_review_s_questions(
    tmp_path: Path,
) -> None:
    lem = Lem(tmp_path)
    mon = monday(lem)
    (monday_sent, _) = lem.inbox.messages[0]
    (tue,) = lem.ran("retro", TUE, ("Log the port",), count=True)
    lem.judged(TUE, {}, fixed=mon, refuted=(tue,))

    told = lem.told(TUE)

    assert told.went == "withdraw"
    assert len(lem.inbox.messages) == 2
    sent, message = lem.inbox.messages[1]
    assert message.supersedes == (monday_sent.message_id,)
    assert sent.questions == ()
    assert COUNT in message.body
    assert lem.states() == [(1, "review", "withdrawn"), (2, "withdraw", "sent")]


def test_a_review_narrowed_to_the_questions_of_the_current_one_is_set_aside_unsent(
    tmp_path: Path,
) -> None:
    """Decision 10 of `docs/plans/2026-12-14-scan-review-in-lem-home.md`: Monday's review asks
    one finding; Tuesday's choice asks it and a second, and the judge closes the second while
    the agent makes the page. The tell leaves the second out, keeps the question Monday's
    review asks already, and sends nothing in its place."""
    lem = Lem(tmp_path)
    (wait,) = lem.ran("retro", MON, ("Wait",))
    lem.judged(MON, {wait: 3})
    assert lem.told(MON).went == "review"
    pin, cache = lem.ran("night", TUE, ("Pin", "Cache"))
    lem.judged(TUE, {pin: 2}, refuted=(cache,))
    due = lem.reviewed(TUE)
    assert {one.name for one in due.findings} == {wait, pin}
    page = lem.page_of(due)
    (late,) = lem.ran("night", TUE, ("Split",))
    lem.judged(TUE, {}, fixed=(pin,), refuted=(late,))
    sends = len(lem.inbox.sends)

    with pytest.raises(Refusal) as refused:
        telling.told(lem.inbox, lem.checkout, lem.state, at(TUE, 7), page)

    assert refused.value.code == "review-set-aside"
    assert len(lem.inbox.sends) == sends
    assert lem.states() == [(1, "review", "sent"), (2, "review", "set aside")]
    assert lem.reviewed(TUE).due == "nothing"


def test_a_new_state_folder_sends_its_first_message_under_a_key_the_old_one_did_not_use(
    tmp_path: Path,
) -> None:
    """The old state folder sent its review as message 1; the folder is removed and made
    again, as `lem uninstall` with its all choice and an install leave it, and the new
    folder's message 1 goes under a key of its own, which the Inbox takes."""
    lem = Lem(tmp_path)
    monday(lem)
    old = review_sent.read(lem.state).of(1).key
    shutil.rmtree(lem.state)
    workspace(lem.checkout)
    (tue,) = lem.ran("retro", TUE, ("Log the port",))
    lem.judged(TUE, {tue: 2})

    told = lem.told(TUE)

    assert told.went == "review"
    new = review_sent.read(lem.state).of(1).key
    assert new != old
    assert [message.idempotency_key for _, message in lem.inbox.messages] == [old, new]
