"""A refuted proposal gets no backlog file, and the owner's Inbox note on it is kept outside the
backlog, so that `lem proposals list` gives it with that proposal's reason and notes
(`docs/plans/2026-12-13-under-bar-defects-get-no-file.md`, criterion 5, and
`docs/plans/2026-12-14-no-worth-no-files-are-left.md`, criterion 4).

The retro of 2026-12-20 proposes three moves: the reviewer passes the first two and refutes the
third, "a first-time lesson", which gets no item. A verdict of this release writes no file for the
refuted proposal, its told verdict line names no backlog path, and its judgment keeps each key of
the judgment of Lem 0.4.33, the release before, with no item made or decided against.

The owner's note is read from a told thread of before the review
(`docs/plans/2026-12-13-periodic-review-one-message.md`, decision 16): a pass of this release writes
no item and the review sends no told thread of its own, so `retro_told` writes the day record, the
passed proposals' item, the told file and its receipt in the thread `proposals-retro-2026-12-20-1`
as v0.4.31's verdict and tell wrote them (`docs/plans/2026-12-13-repository-review-one-message.md`,
task 1), with the refuted proposal's `worth: no` item gone. He replies with a note on the third
proposal's verdict line. The import reads the thread, since the passed proposals' item is undecided
(`notes_open.opened`), and the reply is written as Plannotator 0.29.18 writes it after his words.
"""

import datetime as dt
from hashlib import sha256
from typing import TYPE_CHECKING

import msgspec

from fakes.plannotator import FakePlannotator
from lem.addons.proposals import (
    adding,
    days,
    item_files,
    item_text,
    listing,
    names,
    notes_open,
    noting,
    told_files,
    told_plan,
    told_record,
    told_text,
    verdicting,
    verdicts,
)
from lem.addons.proposals.given import Given, RunGiven
from lem.addons.proposals.listed import RefutedOne
from lem.addons.proposals.record import Passed, Proposal, Refuted
from lem.ports.plannotator_inbox import Message
from lem.store import reviewer_items
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

RETRO = dt.date(2026, 12, 20)
RAN = dt.datetime(2026, 12, 20, 6, 0, tzinfo=dt.UTC)
JUDGED = dt.date(2026, 12, 21)
SENT = dt.datetime(2026, 12, 21, 7, 30, tzinfo=dt.UTC)
TODAY = dt.date(2026, 12, 22)
THIRD = "retro of 2026-12-20 #3"
MOVES = ("Wait for the port", "Retry the flaky fetch", "Add a lesson on the plan talk")
REASON = "a first-time lesson"
NOTE = "keep this one for January"
# The keys of the judgment `lem proposals verdict` gives in Lem 0.4.33, the release before
# (`src/lem/addons/proposals/judgment.py:Judgment` of the tag v0.4.33).
BEFORE_KEYS = frozenset(("day", "refuted", "items", "decided_against"))
# v0.4.31's item of the two passes, its file, and the refuted proposal's item, now gone.
TITLE = "The tests wait for the port"
PASSED_ITEM = "the-tests-wait-for-the-port.md"
REFUTED_ITEM = "add-a-lesson-on-the-plan-talk.md"
# The told send of v0.4.31: its file's stem, its own thread, and the head of its file.
STEM = told_files.Stem(kind="retro", day=RETRO, send=1)
THREAD = f"proposals-{STEM.text}"
HEAD = (
    "Each proposal with the reviewer's verdict and the Backlog item it became. The owner's "
    "note on the lines of a proposal comes back to that proposal's item; it starts no task and "
    "drops no item."
)


def proposal(move: str) -> Given:
    """One proposal of the retro about the tests."""
    return Given(
        area="tests",
        move=move,
        body=f"Why: {move.lower()}",
        source="the task gift-note's records",
        where="tests/serve.py",
    )


def retro_added(state: Path) -> None:
    """The retro of 2026-12-20 with its three proposals, none judged."""
    run = RunGiven(
        read="the tasks since the last retro", proposals=tuple(map(proposal, MOVES))
    )
    adding.added(state, "retro", RETRO, run, RAN)


def quoted(text: str) -> str:
    """`text` as v0.4.31's told file quotes it."""
    return "\n".join(f"> {line}".rstrip() for line in text.strip().splitlines())


def section_of(name: str, one: Proposal, verdict: str) -> str:
    """The part of the proposal `one` in v0.4.31's told file, with its verdict `verdict`."""
    parts = (
        told_files.heading_of(name),
        f"Area: `{one.area}`",
        quoted(one.move),
        quoted(one.body),
        "Source:",
        quoted(one.source),
        "Where it would change:",
        quoted(one.where),
        verdict,
    )
    return "\n\n".join(parts)


def told_text_of(proposals: tuple[Proposal, ...]) -> str:
    """v0.4.31's told file of the three proposals: the first two filed in one item, the third
    refuted."""
    filed = (
        f"Verdict: filed on {JUDGED} as an item of `tests`.\n\n"
        f"Item: `{item_files.recorded(PASSED_ITEM)}`."
    )
    refuted = (
        f"Verdict: refuted on {JUDGED}, because:\n\n{quoted(REASON)}\n\n"
        f"Item: `{item_files.recorded(REFUTED_ITEM)}`, decided against."
    )
    verdicts_told = (filed, filed, refuted)
    sections = (
        section_of(names.name_of("retro", RETRO, one.number), one, verdict)
        for one, verdict in zip(proposals, verdicts_told, strict=True)
    )
    parts = (f"# The retro's proposals of {RETRO}\n\n{HEAD}", *sections)
    return "\n\n".join(parts) + "\n"


def retro_told(state: Path, checkout: Path, inbox: FakePlannotator) -> Path:
    """The retro of 2026-12-20 with the first two proposals passed into one item and the third
    refuted, told in a thread of its own, all as v0.4.31 wrote it, and the refuted proposal's
    item gone; its told file."""
    retro_added(state)
    path = days.path_of(state, "retro", RETRO)
    record = days.read(path, "retro")
    assert record is not None
    first, second, third = record.proposals
    folder = state / reviewer_items.BACKLOG
    folder.mkdir(parents=True, exist_ok=True)
    entries = [
        (names.name_of("retro", RETRO, one.number), one) for one in (first, second)
    ]
    passed_text = item_text.passed_text(TITLE, "tests", JUDGED, entries)
    (folder / PASSED_ITEM).write_text(passed_text, encoding="utf-8")
    item = item_files.recorded(PASSED_ITEM)
    passed = tuple(
        Passed(number=one.number, area="tests", item_path=item, day=JUDGED)
        for one in (first, second)
    )
    refuted = (Refuted(number=third.number, reason=REASON, day=JUDGED),)
    days.write(path, msgspec.structs.replace(record, passed=passed, refuted=refuted))
    told = state / told_files.FOLDER / f"{STEM.text}.md"
    told.parent.mkdir(parents=True, exist_ok=True)
    told.write_text(told_text_of(record.proposals), encoding="utf-8")
    named = sha256(str(checkout).encode()).hexdigest()[:12]
    message = Message(
        thread=THREAD,
        body=f"The retro's proposals of {RETRO}, 3 proposals, are in the attached file.",
        subject=f"The retro's proposals of {RETRO}: 3 proposals with the reviewer's verdicts",
        attachments=(str(told),),
        idempotency_key=f"lem-told-{named}-{STEM.text}",
    )
    told_record.write((STEM, told), message, inbox.send(message), SENT)
    return told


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


def test_a_refuted_proposal_gets_no_file_and_its_judgment_reads_in_the_release_before(
    tmp_path: Path,
) -> None:
    state = workspace(tmp_path / "shop").state
    retro_added(state)
    passes = (
        verdicts.VerdictGiven(proposal=name, passed="tests", harm=2, why="a run waits")
        for name in ("retro of 2026-12-20 #1", "retro of 2026-12-20 #2")
    )
    given = verdicts.VerdictsGiven(
        verdicts=(*passes, verdicts.VerdictGiven(proposal=THIRD, refuted=REASON))
    )

    judgment = msgspec.json.decode(
        msgspec.json.encode(verdicting.judged(state, given, JUDGED))
    )

    folder = state / reviewer_items.BACKLOG
    named = [
        path.name
        for path, head in item_files.backlog_heads(folder).items()
        if THIRD in head.proposals
    ]
    assert named == []
    assert judgment.keys() >= BEFORE_KEYS
    assert judgment["items"] == []
    assert judgment["decided_against"] == []
    record = days.read(days.path_of(state, "retro", RETRO), "retro")
    assert record is not None
    line = told_text.verdict_of(record, 3, told_plan.refuted_paths(state))
    assert reviewer_items.FROM_CHECKOUT.as_posix() not in line
    (refuted,) = (one for one in listing.listed(state).refuted if one.name == THIRD)
    assert isinstance(refuted, RefutedOne)
    assert refuted.reason == REASON


def test_his_note_on_a_refuted_proposal_whose_item_is_gone_is_kept_and_listed(
    tmp_path: Path,
) -> None:
    space = workspace(tmp_path / "shop")
    state = space.state
    inbox = FakePlannotator()
    path = retro_told(state, space.checkout, inbox)
    text = path.read_text(encoding="utf-8")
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
