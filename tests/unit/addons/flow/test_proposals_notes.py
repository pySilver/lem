"""The owner's notes on the night's told file come back into the proposals' items (the plan of
2026-12-05, task 6; criterion 8): his note "too big, split it" on the line of proposal 2 is in
that proposal's item, `lem proposals list` gives it to the next retro, and the note starts no task
and drops no item. The night's session has long closed: the import reads only the state folder
and the Inbox."""

import datetime as dt
import json
from typing import TYPE_CHECKING

from fakes.plannotator import FakePlannotator
from lem.addons.proposals import (
    days,
    dropping,
    heads,
    note_items,
    notes_open,
    notes_store,
    noting,
    told_files,
)
from lem.app.asks import inbox
from lem.cli import lazy
from lem.store import places, tasks
from unit.addons.flow.told import (
    AGE,
    FETCH,
    PORT,
    SECOND,
    SPLIT,
    THIRD,
    comment,
    line_of,
    noted_on_second,
    reply,
    thread_of,
    told_night,
    words_at,
)
from unit.task.spaces import made, workspace

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

TODAY = dt.date(2026, 12, 8)


def imported(state: Path, threads: FakePlannotator) -> noting.Imported:
    return noting.imported(state, notes_open.opened(state), threads, TODAY)


def item(state: Path, name: str) -> str:
    return (state / "backlog" / name).read_text(encoding="utf-8")


def test_criterion_8_his_note_on_proposal_2_is_on_its_item_and_starts_or_drops_nothing(
    tmp_path: Path,
) -> None:
    space = workspace(tmp_path)
    owners = told_night(space.checkout, space.state)
    before = {path.name: path.read_text() for path in space.state.glob("backlog/*.md")}
    reply_id = noted_on_second(space.state, owners)

    done = imported(space.state, owners)

    assert done.problems == ()
    assert done.skipped == ()
    assert len(done.taken) == 1
    assert done.taken[0].startswith(f"{SECOND}: note 1 of the reply {reply_id}")
    text = item(space.state, FETCH)
    assert text.startswith(before[FETCH].rstrip("\n"))
    assert "\n## The owner's notes\n" in text
    (note,) = note_items.notes_in(text)
    assert (note.proposal, note.reply, note.number, note.text) == (
        SECOND,
        reply_id,
        1,
        SPLIT,
    )
    assert note.line == line_of(space.state, SECOND, "Verdict:")
    assert note.told == "night-2026-12-06-1.md"
    assert note.day == TODAY
    # The note starts no task and drops no item: the item stays undecided.
    assert heads.read(space.state / "backlog" / FETCH).worth == "later"
    assert tasks.every(space.state) == ()
    (found,) = days.every(space.state)
    assert found[2].dropped == ()
    assert item(space.state, AGE) == before[AGE]
    assert item(space.state, PORT) == before[PORT]
    taken = json.loads((space.state / notes_store.RECORD).read_text(encoding="utf-8"))
    assert taken == {"threads": {thread_of(owners): [reply_id]}}


def test_a_reply_is_written_once_even_when_the_record_of_replies_taken_is_lost(
    tmp_path: Path,
) -> None:
    space = workspace(tmp_path)
    owners = told_night(space.checkout, space.state)
    noted_on_second(space.state, owners)
    imported(space.state, owners)
    once = item(space.state, FETCH)

    again = imported(space.state, owners)
    (space.state / notes_store.RECORD).unlink()
    stopped = imported(space.state, owners)

    assert again == noting.Imported()
    assert stopped.taken == ()
    assert stopped.skipped == (
        f"{SECOND}: the note is in .lem/state/backlog/{FETCH} already",
    )
    assert item(space.state, FETCH) == once


def test_two_notes_of_one_reply_on_two_proposals_of_one_item_are_both_kept(
    tmp_path: Path,
) -> None:
    space = workspace(tmp_path)
    owners = told_night(space.checkout, space.state, third="tests")
    second = line_of(space.state, SECOND, "Verdict:")
    third = line_of(space.state, THIRD, "Verdict:")
    body = reply(
        comment(1, second, words_at(space.state, second), SPLIT),
        comment(2, third, words_at(space.state, third), "keep this one"),
    )
    owners.owner_reply(thread_of(owners), body)

    done = imported(space.state, owners)

    assert len(done.taken) == 2
    notes = note_items.notes_in(item(space.state, FETCH))
    assert [(one.proposal, one.number, one.text) for one in notes] == [
        (SECOND, 1, SPLIT),
        (THIRD, 2, "keep this one"),
    ]


def test_a_note_on_the_heading_of_a_proposal_is_on_that_proposal(
    tmp_path: Path,
) -> None:
    space = workspace(tmp_path)
    owners = told_night(space.checkout, space.state)
    heading = line_of(space.state, SECOND, "## ")
    body = reply(comment(1, heading, SECOND, SPLIT))
    owners.owner_reply(thread_of(owners), body)

    imported(space.state, owners)

    (note,) = note_items.notes_in(item(space.state, FETCH))
    assert (note.proposal, note.line) == (SECOND, heading)


def test_a_note_on_a_dropped_or_a_started_item_is_written_nowhere_and_said(
    tmp_path: Path,
) -> None:
    space = workspace(tmp_path)
    owners = told_night(space.checkout, space.state)
    dropping.dropped(space, f".lem/state/backlog/{AGE}", TODAY)
    made(space, "fetch-retry", backlog_item=f".lem/state/backlog/{FETCH}")
    second = line_of(space.state, SECOND, "Verdict:")
    third = line_of(space.state, THIRD, "Verdict:")
    body = reply(
        comment(1, second, words_at(space.state, second), SPLIT),
        comment(2, third, words_at(space.state, third), "keep this one"),
        comment(3, 1, "The night's proposals of 2026-12-06", "thanks"),
    )
    reply_id = owners.owner_reply(thread_of(owners), body)
    before = item(space.state, FETCH)

    done = imported(space.state, owners)

    assert done.taken == ()
    assert done.skipped == (
        (
            f"note 1 of the reply {reply_id}: the task fetch-retry started from the item of "
            f"{SECOND}"
        ),
        f"note 2 of the reply {reply_id}: the item of {THIRD} is gone (dropped, or landed)",
        f"note 3 of the reply {reply_id} is on no proposal of its told file",
    )
    assert item(space.state, FETCH) == before
    assert not (space.state / "backlog" / AGE).exists()


def test_a_reply_in_a_form_lem_does_not_read_is_a_problem_and_is_read_again(
    tmp_path: Path,
) -> None:
    space = workspace(tmp_path)
    owners = told_night(space.checkout, space.state)
    reply_id = owners.owner_reply(
        thread_of(owners), reply("### 1. A note in a new form\n> hm\n")
    )

    done = imported(space.state, owners)

    (problem,) = done.problems
    assert problem.startswith(
        f"the reply {reply_id} in the thread of night-2026-12-06-1.md: the owner's reply "
        "holds a note on an attached file in a form Lem does not read: "
        "'### 1. A note in a new form'"
    )
    assert not (space.state / notes_store.RECORD).exists()
    assert imported(space.state, owners).problems == done.problems


def test_criterion_1_a_reply_lem_cannot_read_holds_back_no_other_reply_of_its_thread(
    tmp_path: Path,
) -> None:
    space = workspace(tmp_path)
    owners = told_night(space.checkout, space.state)
    ruled = comment(1, 14, words_at(space.state, 14), "Split this.\n---\n\n# Why")
    bad = owners.owner_reply(thread_of(owners), reply(ruled))
    good = noted_on_second(space.state, owners)
    before = item(space.state, FETCH)

    done = imported(space.state, owners)

    assert done.skipped == ()
    assert len(done.taken) == 1
    assert done.taken[0].startswith(f"{SECOND}: note 1 of the reply {good}")
    (note,) = note_items.notes_in(item(space.state, FETCH))
    assert (note.proposal, note.reply, note.text) == (SECOND, good, SPLIT)
    (problem,) = done.problems
    assert problem.startswith(
        f"the reply {bad} in the thread of night-2026-12-06-1.md: the owner's reply has a "
        "line '---' with the heading '# Why' under it"
    )
    assert "Lem cannot tell whether his notes end there" in problem
    taken = json.loads((space.state / notes_store.RECORD).read_text(encoding="utf-8"))
    assert taken == {"threads": {thread_of(owners): [good]}}
    written_once = item(space.state, FETCH)
    assert written_once != before

    again = imported(space.state, owners)

    assert (again.taken, again.skipped) == ((), ())
    assert again.problems == done.problems
    assert item(space.state, FETCH) == written_once


def test_no_thread_is_read_once_no_item_of_its_proposals_is_undecided(
    tmp_path: Path,
) -> None:
    space = workspace(tmp_path)
    owners = told_night(space.checkout, space.state)
    assert [one.name for one in notes_open.opened(space.state)] == [
        "night-2026-12-06-1.md"
    ]
    dropping.dropped(space, f".lem/state/backlog/{AGE}", TODAY)
    dropping.dropped(space, f".lem/state/backlog/{FETCH}", TODAY)

    assert notes_open.opened(space.state) == ()
    assert told_files.FOLDER == "told"
    assert len(owners.messages) == 1


def test_the_list_takes_his_note_first_and_gives_it_to_the_retro(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    space = workspace(tmp_path)
    owners = told_night(space.checkout, space.state)
    reply_id = noted_on_second(space.state, owners)
    monkeypatch.setattr(inbox, "bound", lambda folder, environ: owners)

    code = lazy.main(["--repo", str(space.checkout), "proposals", "list"])

    printed = json.loads(capsys.readouterr().out)
    assert code == 0, printed
    listed = printed["result"]
    passed = {one["name"]: one for one in listed["passed"]}
    (note,) = passed[SECOND]["notes"]
    assert (note["text"], note["reply"], note["proposal"]) == (SPLIT, reply_id, SECOND)
    assert passed[THIRD]["notes"] == []
    assert listed["refuted"][0]["notes"] == []
    assert len(listed["notes_read"]["taken"]) == 1
    assert listed["notes_read"]["problems"] == []
    assert listed["undecided"] == []


def test_the_list_with_no_inbox_that_runs_says_so_and_lists_all_the_same(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    space = workspace(tmp_path)
    told_night(space.checkout, space.state)
    stopped = FakePlannotator(inbox_runs=False)
    monkeypatch.setattr(inbox, "bound", lambda folder, environ: stopped)

    code = lazy.main(["--repo", str(space.checkout), "proposals", "list"])

    printed = json.loads(capsys.readouterr().out)
    assert code == 0, printed
    assert printed["result"]["notes_read"]["problems"] == [
        (
            "the owner's Inbox does not run, so the notes of 1 told file(s) wait for the board "
            "server's look when it runs"
        )
    ]
    assert [one["name"] for one in printed["result"]["passed"]] == [SECOND, THIRD]


def test_the_list_with_nothing_told_binds_no_inbox(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    space = workspace(tmp_path)

    def unbound(folder: object, environ: object) -> None:
        raise AssertionError("no Inbox is bound with nothing told")

    monkeypatch.setattr(inbox, "bound", unbound)

    assert lazy.main(["--repo", str(space.checkout), "proposals", "list"]) == 0
    assert places.workspace(space.checkout).state == space.state


def test_an_item_with_his_notes_is_read_and_dropped_as_before(tmp_path: Path) -> None:
    """The readers of an item read only its head and its title, so the notes part changes
    nothing they read; the board shows it as text of the item (`test_backlog_notes.py`)."""
    space = workspace(tmp_path)
    owners = told_night(space.checkout, space.state)
    noted_on_second(space.state, owners)
    imported(space.state, owners)
    path = space.state / "backlog" / FETCH

    head = heads.read(path)
    gone = dropping.dropped(space, f".lem/state/backlog/{FETCH}", TODAY)

    assert (head.worth, head.proposals) == ("later", (SECOND,))
    assert gone.proposals == (SECOND,)
    assert not path.exists()
