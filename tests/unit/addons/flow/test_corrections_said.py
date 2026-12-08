"""`lem corrections said`: the owner's words in this repository since a moment, from each channel,
each once, with its channel, its moment and where it came from (`addons/corrections/said.py`).

The repository of `said_world.py` holds his words of 2026-12-07 on every channel: typed in a
session, notes in Plannotator, a reply in the Inbox, answers on question pages. A scheduled
prompt, Lem's first message of a session it opened, and words of another repository are not
his words here. A place he does not use gives no entries; a place the read could not read gives
one line of `problems`.
"""

import os
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import TYPE_CHECKING

import msgspec

from fakes.command import lem
from lem.adapters.claude_said import ClaudeSaid
from lem.adapters.plannotator_inbox import InboxCalls
from lem.adapters.plannotator_notes import PlannotatorNotes
from lem.addons.corrections import said
from lem.addons.corrections.said_pages import pages_heard
from lem.kernel.errors import Fault
from lem.ports.plannotator_list import MOST_ROWS, ThreadRow
from lem.ports.said import Heard, Said
from lem.store import tasks
from unit.addons.flow import said_world
from unit.addons.flow.said_world import (
    INBOX_REPLY,
    LAUNCH,
    SCHEDULED,
    SINCE,
    TALK,
    TYPED,
)
from unit.plannotator.stand_in import status_of
from unit.task.spaces import refusal, result

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_messages import Threads
    from lem.ports.plannotator_threads import Thread
    from lem.records.base import Moment

SINCE_MOMENT = datetime(2026, 12, 7, tzinfo=UTC)


def placed(entry: dict[str, object]) -> tuple[object, ...]:
    """An entry as a case reads it: its channel, moment, words and where it came from."""
    where = {
        key: entry[key]
        for key in ("session", "document", "thread", "task")
        if key in entry
    }
    return (entry["channel"], entry["at"], entry["text"], where)


def test_said_lists_each_word_of_the_owner_once_with_its_channel_moment_and_place(
    tmp_path: Path,
) -> None:
    found = said_world.everywhere(tmp_path)
    environ = {**os.environ, **found.environ(os.environ["PATH"])}

    ran = lem("corrections", "said", "--since", SINCE, cwd=found.checkout, env=environ)

    read = result(ran)
    assert (read["since"], read["problems"]) == (SINCE, [])
    assert [placed(entry) for entry in read["entries"]] == [
        (
            "typed",
            "2026-12-07T09:30:00Z",
            "land it",
            {"session": "s-main", "task": "gift-note"},
        ),
        (
            "page",
            "2026-12-07T09:45:00Z",
            "Merge now?\nThe owner chose: Merge\nbefore noon",
            {"task": "gift-note"},
        ),
        (
            "page",
            "2026-12-07T09:45:00Z",
            "Are the criteria right?\nThe owner chose: Yes, the criteria hold",
            {"task": "gift-note"},
        ),
        ("typed", "2026-12-07T10:00:00Z", TYPED, {"session": "s-main"}),
        (
            "inbox",
            "2026-12-07T10:47:30.302000Z",
            INBOX_REPLY,
            {"thread": "Lem: release 0.4.26"},
        ),
        (
            "page",
            "2026-12-07T11:00:00Z",
            "You leave the Mac. What should happen?\nThe owner chose: It waits\nand tell me",
            {"session": "s-main"},
        ),
        (
            "page",
            "2026-12-07T12:30:00Z",
            "Which word starts a task?\nThe owner chose: --auto",
            {"session": "s-main"},
        ),
        (
            "notes",
            "2026-12-07T12:48:29.559000Z",
            "Too many commands",
            {"document": "docs/index.md"},
        ),
        ("notes", "2026-12-07T12:48:29.559000Z", "", {"document": "docs/install.md"}),
        ("typed", "2026-12-07T13:10:00Z", "keep the hour", {"session": "s-main"}),
        (
            "notes",
            "2026-12-07T15:00:00Z",
            "Shorter, please",
            {"document": "docs/plans/p.md"},
        ),
    ]


def test_a_scheduled_prompt_lems_first_messages_and_other_repositories_words_are_not_listed(
    tmp_path: Path,
) -> None:
    found = said_world.world(tmp_path)
    said_world.sessions(found)

    heard = ClaudeSaid(checkout=found.checkout, environ=found.environ()).heard(
        SINCE_MOMENT
    )

    typed = [entry.text for entry in heard.entries if entry.channel == "typed"]
    assert sorted(typed) == sorted([TYPED, "land it", "keep the hour"])
    for other in (
        SCHEDULED,
        LAUNCH,
        TALK,
        "old words",
        "words of another repository",
        "words of a nested clone",
    ):
        assert other not in typed
    assert heard.problems == ()


def test_a_message_the_owner_sends_while_a_turn_runs_is_listed_once_as_typed(
    tmp_path: Path,
) -> None:
    found = said_world.world(tmp_path)
    checkout = found.checkout
    picture = {"type": "image", "source": {"type": "base64", "data": "iVBO"}}
    found.transcript(
        checkout,
        "s-main",
        said_world.prompt(TYPED, said_world.at("13:30:00"), checkout),
        said_world.queued(
            "too much typing, lets to `--auto`", said_world.at("13:33:02"), checkout
        ),
        said_world.queued(
            [{"type": "text", "text": "It looks weird [Image #1]"}, picture],
            said_world.at("13:34:00"),
            checkout,
        ),
        said_world.queued(
            "<task-notification>b1 done</task-notification>",
            said_world.at("13:35:00"),
            checkout,
            "task-notification",
        ),
        said_world.queued(
            "[Subagent hand-back] the report",
            said_world.at("13:36:00"),
            checkout,
            "peer",
        ),
        said_world.queued(
            "words of another repository",
            said_world.at("13:37:00"),
            said_world.repository(found.root / "other"),
        ),
    )

    heard = ClaudeSaid(checkout=found.checkout, environ=found.environ()).heard(
        SINCE_MOMENT
    )

    assert [(one.channel, one.at, one.text, one.session) for one in heard.entries] == [
        ("typed", datetime(2026, 12, 7, 13, 30, tzinfo=UTC), TYPED, "s-main"),
        (
            "typed",
            datetime(2026, 12, 7, 13, 33, 2, tzinfo=UTC),
            "too much typing, lets to `--auto`",
            "s-main",
        ),
        (
            "typed",
            datetime(2026, 12, 7, 13, 34, tzinfo=UTC),
            "It looks weird [Image #1]",
            "s-main",
        ),
    ]
    assert heard.problems == ()


def test_a_deletion_note_keeps_its_kind_and_the_quoted_words_and_holds_no_words_of_the_document(
    tmp_path: Path,
) -> None:
    found = said_world.world(tmp_path)
    said_world.notes(found)
    found.plays()

    heard = PlannotatorNotes(checkout=found.checkout, environ=found.environ()).notes(
        SINCE_MOMENT
    )

    deletion = [entry for entry in heard.entries if entry.kind == "DELETION"]
    assert [(one.text, one.quote, one.document) for one in deletion] == [
        ("", "task picker to open a task board", "docs/install.md")
    ]
    # Another repository's document, an older page, an answer on Lem's own page and a note on
    # an agent's message are none of these notes; a project of another name still is.
    assert sorted(entry.text for entry in heard.entries) == [
        "",
        "Shorter, please",
        "Too many commands",
    ]


def test_the_notes_of_one_bundle_are_each_listed_though_they_share_its_moment() -> None:
    at = datetime(2026, 12, 7, 12, 48, tzinfo=UTC)

    def note(kind: str, text: str, quote: str) -> Said:
        return Said(
            channel="notes",
            at=at,
            text=text,
            document="docs/install.md",
            kind=kind,
            quote=quote,
        )

    bundle = (
        note("DELETION", "", "first passage"),
        note("DELETION", "", "second passage"),
        note("COMMENT", "why?", "a"),
        note("COMMENT", "why?", "b"),
    )

    assert said.once((Heard(entries=bundle),)) == list(bundle)


def test_a_page_answer_first_held_before_the_window_is_not_listed_at_a_later_read(
    tmp_path: Path,
) -> None:
    found = said_world.world(tmp_path)
    said_world.sessions(found)

    heard = ClaudeSaid(checkout=found.checkout, environ=found.environ()).heard(
        datetime(2026, 12, 7, 11, 3, tzinfo=UTC)
    )

    pages = [entry.text for entry in heard.entries if entry.channel == "page"]
    assert pages == ["Which word starts a task?\nThe owner chose: --auto"]


def test_lems_own_page_answers_come_from_the_task_records_once_and_the_inbox_and_typed_ones_do_not(
    tmp_path: Path,
) -> None:
    found = said_world.world(tmp_path)
    said_world.pages(found)

    heard = pages_heard(tasks.every(found.where.state), SINCE_MOMENT)

    assert [entry.text for entry in heard] == [
        "Merge now?\nThe owner chose: Merge\nbefore noon",
        "Are the criteria right?\nThe owner chose: Yes, the criteria hold",
    ]
    assert (
        pages_heard(tasks.every(found.where.state), datetime(2026, 12, 8, tzinfo=UTC))
        == ()
    )


@dataclass
class Listed:
    """An Inbox whose list gives `rows` and no thread with a message."""

    rows: tuple[ThreadRow, ...]
    read: list[str] = field(default_factory=list)

    def listed(self, limit: int) -> tuple[ThreadRow, ...]:
        return self.rows[:limit]

    def thread(self, thread_id: str) -> Thread:
        self.read.append(thread_id)
        raise AssertionError(f"no thread is read here, and {thread_id} was")


def rows(count: int, oldest: Moment) -> tuple[ThreadRow, ...]:
    """`count` threads with no words of the owner, the oldest with activity at `oldest`."""
    newer = datetime(2026, 12, 7, 12, tzinfo=UTC)
    return tuple(
        ThreadRow(
            thread_id=f"t{n}",
            thread_name=None,
            last_person_message_id=None,
            last_at=newer if n < count - 1 else oldest,
        )
        for n in range(count)
    )


def spoken(found: said_world.World, threads: Threads) -> said.Spoken:
    """The read of the world with the Inbox `threads`."""
    environ = found.environ()
    readers = said.Readers(
        sessions=ClaudeSaid(checkout=found.checkout, environ=environ),
        notes=PlannotatorNotes(checkout=found.checkout, environ=environ),
        threads=threads,
        records=lambda: tasks.every(found.where.state),
    )
    return said.spoken(readers, SINCE_MOMENT)


def test_a_note_on_the_owners_answer_on_the_criteria_page_is_listed_once_as_a_note(
    tmp_path: Path,
) -> None:
    found = said_world.world(tmp_path)
    said_world.pages(found)
    found.plays(list={"threads": []})
    folder = found.checkout / ".lem/state/tasks/gift-note/ask"

    def answer(page: str, prompt: str, note: str | None) -> dict[str, object]:
        given: dict[str, object] = {"key": "q-1", "prompt": prompt, "selected": ["Yes"]}
        if note:
            given["note"] = note
        return {
            "ts": "2026-12-07T09:44:00.000Z",
            "target": {"filePath": str(folder / page / "page-1/page.md")},
            "annotations": [
                {
                    "type": "COMMENT",
                    "text": "Answer: Yes",
                    "originalText": prompt,
                    "questionAnswer": given,
                }
            ],
        }

    criteria = "Approve the criteria of gift-note?"
    found.index(
        "lem",
        answer("q3", criteria, "say 45 minutes"),
        answer("q4", criteria, None),
        answer("q1", "Merge now?", "before noon"),
    )

    read = spoken(found, InboxCalls(checkout=found.checkout, environ=found.environ()))

    assert [(one.channel, one.text, one.document) for one in read.entries] == [
        (
            "notes",
            "say 45 minutes",
            ".lem/state/tasks/gift-note/ask/q3/page-1/page.md",
        ),
        ("page", "Merge now?\nThe owner chose: Merge\nbefore noon", None),
        (
            "page",
            "Are the criteria right?\nThe owner chose: Yes, the criteria hold",
            None,
        ),
    ]
    assert read.problems == ()


def test_a_note_with_no_pick_on_lems_own_page_which_no_record_holds_is_listed_as_a_note(
    tmp_path: Path,
) -> None:
    found = said_world.world(tmp_path)
    found.plays()
    page = found.checkout / ".lem/state/tasks/gift-note/ask/q1/page-1/page.md"

    def answer(prompt: str, given: dict[str, object]) -> dict[str, object]:
        # The form of the owner's index of 2026-12-07: a note with no pick has
        # `"selected": []`, and the annotation's own text starts "Note:" or "Answer:".
        return {
            "type": "COMMENT",
            "text": "Note: written by Plannotator",
            "originalText": prompt,
            "questionAnswer": {"key": "q-1", "prompt": prompt, **given},
        }

    found.index(
        "lem",
        {
            "ts": "2026-12-07T14:00:00.000Z",
            "target": {"filePath": str(page)},
            "annotations": [
                answer(
                    "Which file?",
                    {"kind": "single", "selected": [], "note": "only for the CSV"},
                ),
                answer(
                    "Which order?",
                    {"kind": "single", "selected": [], "text": "by date, not by name"},
                ),
                answer("Why?", {"kind": "text", "selected": [], "text": "it is late"}),
                answer(
                    "Merge now?",
                    {"kind": "single", "selected": ["Merge"], "note": "before noon"},
                ),
            ],
        },
    )

    heard = PlannotatorNotes(checkout=found.checkout, environ=found.environ()).notes(
        SINCE_MOMENT
    )

    # The page takes no answer from a note with no pick, nor from his words with no pick on
    # a choice question (`model/asks/page_read.py`): no record holds them. A pick and his
    # words for a question in words are the record's, which `pages_heard` lists.
    assert [(one.text, one.quote) for one in heard.entries] == [
        ("only for the CSV", "Which file?"),
        ("by date, not by name", "Which order?"),
    ]
    assert heard.problems == ()


def test_a_full_inbox_list_whose_oldest_thread_is_in_the_window_says_that_older_replies_may_be_missed(
    tmp_path: Path,
) -> None:
    found = said_world.world(tmp_path)
    found.plays()
    in_window = datetime(2026, 12, 7, 1, tzinfo=UTC)

    full = spoken(found, Listed(rows(MOST_ROWS, in_window)))

    assert full.entries == ()
    assert full.problems == (
        (
            "inbox: the list gave 100 threads, the most the Inbox gives, and the oldest of them "
            "still has activity since 2026-12-07T00:00:00+00:00: older threads may hold replies of "
            "the owner that this read did not reach"
        ),
    )
    before = datetime(2026, 12, 6, 23, tzinfo=UTC)
    assert spoken(found, Listed(rows(MOST_ROWS, before))).problems == ()
    assert spoken(found, Listed(rows(MOST_ROWS - 1, in_window))).problems == ()


def test_a_row_marked_as_the_callers_tag_is_one_problem_since_the_list_names_no_caller(
    tmp_path: Path,
) -> None:
    found = said_world.world(tmp_path)
    found.plays()
    words = datetime(2026, 12, 7, 10, tzinfo=UTC)
    row = ThreadRow(
        thread_id="t0",
        thread_name="Lem: release 0.4.26",
        last_person_message_id="m1",
        last_at=words,
        last_person_at=words,
        tagged_you=True,
    )

    read = spoken(found, Listed((row,)))

    assert read.entries == ()
    assert read.problems == (
        (
            "inbox: 1 threads with words of the owner in the window came marked as a tag of "
            "the caller, though the list names none, so their project is not known and they "
            "were not read: Plannotator names the caller by a variable Lem does not clear"
        ),
    )


def test_a_reader_that_cannot_read_its_source_is_one_problem_and_the_others_still_answer(
    tmp_path: Path,
) -> None:
    found = said_world.world(tmp_path)
    said_world.sessions(found)
    (tmp_path / "bin").mkdir()
    environ = {"CLAUDE_CONFIG_DIR": str(found.claude), "PATH": str(tmp_path / "bin")}
    readers = said.Readers(
        sessions=ClaudeSaid(checkout=found.checkout, environ=environ),
        notes=PlannotatorNotes(checkout=found.checkout, environ=environ),
        threads=InboxCalls(checkout=found.checkout, environ=environ),
        records=lambda: tasks.every(found.where.state),
    )

    read = said.spoken(readers, SINCE_MOMENT)

    assert [entry.text for entry in read.entries if entry.channel == "typed"] == [
        "land it",
        TYPED,
        "keep the hour",
    ]
    assert [line.split(":")[0] for line in read.problems] == ["notes", "inbox"]
    assert all("plannotator is not on PATH" in line for line in read.problems)


def test_an_inbox_that_does_not_run_is_one_problem_that_names_it(
    tmp_path: Path,
) -> None:
    found = said_world.world(tmp_path)
    found.plays(**{"status": status_of("stopped"), "status-code": 1})

    read = spoken(found, InboxCalls(checkout=found.checkout, environ=found.environ()))

    assert read.entries == ()
    assert len(read.problems) == 1
    assert read.problems[0].startswith("inbox: the Plannotator Inbox does not run")


def test_a_place_the_owner_does_not_use_gives_no_entries_and_no_problem(
    tmp_path: Path,
) -> None:
    found = said_world.world(tmp_path)
    found.plays(list={"threads": []})

    read = spoken(found, InboxCalls(checkout=found.checkout, environ=found.environ()))

    assert (read.entries, read.problems) == ((), ())


def test_a_reader_whose_source_faults_is_one_problem() -> None:
    class Broken:
        def heard(self, since: Moment | None) -> Heard:
            raise Fault("the transcripts folder moved")

    assert said.guarded("typed and page", lambda: Broken().heard(None)).problems == (
        "typed and page: the transcripts folder moved",
    )


def test_the_command_prints_the_keys_the_retro_reads() -> None:
    printed = tuple(field.encode_name for field in msgspec.structs.fields(said.Spoken))
    assert printed == ("since", "entries", "problems")


def test_a_since_that_names_no_moment_with_its_zone_is_refused(tmp_path: Path) -> None:
    found = said_world.world(tmp_path)

    for given in ("yesterday", "2026-12-07T00:00:00"):
        ran = lem("corrections", "said", "--since", given, cwd=found.checkout)
        assert refusal(ran)["code"] == "since"
