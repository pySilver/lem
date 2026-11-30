"""A new task from the board, from the owner's words or from a backlog item, with its session;
and the drop of a reviewer's item: what each refuses, and why."""

import errno
import hashlib
from datetime import timedelta
from functools import partial
from typing import TYPE_CHECKING
from urllib.parse import parse_qs, urlsplit

import msgspec
import pytest

from fakes.records import MOMENT
from lem.app.sessions import acts, log
from lem.app.tasks import taken
from lem.board.acts import backlog, child, plugin
from lem.board.acts.notes import NOTES
from lem.kernel import clock, files, locks
from lem.kernel.envelope import Envelope, Refused
from lem.kernel.errors import Refusal
from lem.model.task import claim, holds
from lem.records.journal.task import OwnerAct
from lem.store import places, tasks, workspace
from unit.board.acts.acts import made, opened, read
from unit.board.acts.conftest import ORIGIN

if TYPE_CHECKING:
    from pathlib import Path

    import httpx

    from lem.board.acts.notes import Note
    from lem.records.record import Record
    from lem.records.task import Task
    from unit.board.acts.conftest import Board

WORDS = "Add the gift note to the CSV export, please"
SLUG = "add-the-gift-note-to"
REVIEWER = ".lem/state/backlog/the-export-s-check-fails-by-chance.md"
ITEM = "docs/backlog/the-receipt-reads-its-total-by-row.md"


@pytest.fixture(autouse=True)
def a_session_before(board: Board, monkeypatch: pytest.MonkeyPatch) -> None:
    """A session of the repository opened earlier, whose workspace of agterm a new task's
    session takes; the acts run later."""
    made(board, "earlier-task", status="building", lead="builder")
    opened(board, "earlier-task", MOMENT)
    monkeypatch.setattr(clock, "now", lambda: MOMENT + timedelta(hours=1))


def where_to(answer: httpx.Response) -> tuple[str, Note]:
    """The page the act went to, and its note."""
    assert answer.status_code == 303, answer.text
    address = urlsplit(answer.headers["location"])
    found = NOTES.get(parse_qs(address.query)["note"][0])
    assert found is not None
    return address.path, found


def item(board: Board, path: str) -> None:
    """A backlog item at `path`."""
    (board.checkout / path).parent.mkdir(parents=True, exist_ok=True)
    (board.checkout / path).write_text("# An item\n")


def opens(board: Board, slug: str) -> list[str]:
    """Why each session Lem opened for the task opened."""
    found = log.read(places.task_folder(board.state, slug))
    return [act.why for act in found if isinstance(act, acts.Open)]


def test_his_words_name_the_task_by_their_first_five_plain_words_and_open_its_session(
    board: Board,
) -> None:
    path, note = where_to(board.post("/start", {"words": f"  {WORDS}  "}))
    assert path == f"{board.base}/tasks/{SLUG}"
    assert note.state == "done"
    assert note.said.startswith(f"Lem opened the session {SLUG} in agterm")
    task = read(board, SLUG).task
    assert (task.ask, task.status) == (WORDS, "shaping")
    assert opens(board, SLUG) == ["new"]
    assert board.terminal.openings[-1].workspace == "W-1"
    entries = [
        one.act for one in read(board, SLUG).journal if isinstance(one, OwnerAct)
    ]
    assert entries == ["start"]


def test_the_design_s_address_starts_a_task_too(board: Board) -> None:
    path, note = where_to(board.post("/tasks", {"words": WORDS}))
    assert (path, note.state) == (f"{board.base}/tasks/{SLUG}", "done")


@pytest.mark.parametrize("enabled", (True, False))
def test_start_checks_the_plugin_the_projects_session_will_load(
    board: Board, monkeypatch: pytest.MonkeyPatch, *, enabled: bool
) -> None:
    home = board.home / "claude"
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(home))
    installed = home / "plugins" / "installed_plugins.json"
    installed.parent.mkdir(parents=True)
    plugin = home / "cache" / "lem"
    manifest = plugin / ".claude-plugin" / "plugin.json"
    manifest.parent.mkdir(parents=True)
    manifest.write_text('{"version": "0.1.0"}')
    installed.write_bytes(
        msgspec.json.encode(
            {
                "plugins": {
                    "lem@lem": [
                        {
                            "scope": "project",
                            "projectPath": str(board.checkout),
                            "installPath": str(plugin),
                            "version": "0.1.0",
                        }
                    ]
                }
            }
        )
    )
    (board.checkout / ".claude").mkdir()
    (board.checkout / ".claude" / "settings.local.json").write_bytes(
        msgspec.json.encode({"enabledPlugins": {"lem@lem": enabled}})
    )
    before = tasks.every(board.state)
    openings = tuple(board.terminal.openings)
    path, note = where_to(board.post("/start", {"words": WORDS}))
    if enabled:
        assert (path, note.state) == (f"{board.base}/", "refused")
        assert "claude plugin update lem@lem" in note.said
        assert tasks.every(board.state) == before
        assert tuple(board.terminal.openings) == openings
    else:
        assert (path, note.state) == (f"{board.base}/tasks/{SLUG}", "done")


def test_the_board_uses_the_task_rule_for_the_item_holder(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    item(board, ITEM)
    holder = made(board, "item-task", status="building", backlog_item=ITEM)
    seen: list[str] = []

    def lookup(path: str, every: tuple[Record, ...]) -> Task:
        assert holder in every
        seen.append(path)
        return holder.task

    monkeypatch.setattr(claim, "item_holder", lookup, raising=False)
    path, note = where_to(board.post("/start", {"item": ITEM}))
    assert (path, note.state) == (f"{board.base}/tasks/item-task", "done")
    with pytest.raises(Refusal, match="item-task"):
        claim.claimed(holder, tasks.every(board.state), None)
    assert seen == [ITEM, ITEM]


def test_new_task_opens_even_when_a_later_journal_update_cannot_succeed(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    def busy(*args: object) -> Record:
        raise Refusal("stale", "another write came first", "try again")

    monkeypatch.setattr(tasks, "update", busy)
    path, note = where_to(board.post("/start", {"words": WORDS}))
    assert (path, note.state) == (f"{board.base}/tasks/{SLUG}", "done")
    assert opens(board, SLUG) == ["new"]
    entries = [
        entry for entry in read(board, SLUG).journal if isinstance(entry, OwnerAct)
    ]
    assert [entry.act for entry in entries] == ["start"]


def test_start_rechecks_the_item_after_drop_wins_the_claim(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    item(board, REVIEWER)
    held_during_drop: list[bool] = []

    def ran(checkout: Path, *words: str) -> Envelope:
        lock = places.locks_folder(board.state) / workspace.LOCK
        with locks.tried(lock) as available:
            held_during_drop.append(available is None)
        (checkout / words[-1]).unlink()
        return Envelope(ok=True)

    def after_drop(*args: object) -> None:
        _, note = where_to(board.post("/backlog/drop", {"item": REVIEWER}))
        assert note.state == "done"

    monkeypatch.setattr(child, "ran", ran)
    monkeypatch.setattr(taken, "checked", after_drop)
    path, note = where_to(board.post("/start", {"item": REVIEWER}))
    assert (path, note.state) == (f"{board.base}/backlog", "refused")
    assert all(task.task.backlog_item != REVIEWER for task in tasks.every(board.state))
    assert held_during_drop == [True]


def test_two_starts_of_the_same_item_open_one_task_record_one_act_and_open_one_session(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    item(board, ITEM)
    checked = plugin.checked
    fields = {"item": ITEM}
    first: list[str] = []

    def after_first_start(checkout: Path) -> None:
        monkeypatch.setattr(plugin, "checked", checked)
        path, note = where_to(board.post("/start", fields))
        assert note.state == "done"
        first.append(path)

    monkeypatch.setattr(plugin, "checked", after_first_start)
    path, note = where_to(board.post("/start", fields))
    assert [path] == first
    assert note.state == "done"
    (saved,) = [
        one for one in tasks.every(board.state) if one.task.backlog_item == ITEM
    ]
    entries = [one.act for one in saved.journal if isinstance(one, OwnerAct)]
    assert entries == ["start"]
    assert opens(board, saved.task.slug) == ["new"]


def test_a_slug_that_runs_or_ended_or_no_words_is_refused_with_why(
    board: Board,
) -> None:
    made(board, SLUG, status="building")
    made(board, "fix-the-login", status="landed")
    path, runs = where_to(board.post("/start", {"words": WORDS}))
    assert (path, runs.state) == (f"{board.base}/", "refused")
    assert f"{SLUG} is a task already, and it is building" in runs.said
    _path, ended = where_to(board.post("/start", {"words": "fix the login"}))
    assert "fix-the-login is landed" in ended.said
    _path, empty = where_to(board.post("/start", {"words": "  ¿¡ "}))
    assert "Type a few words" in empty.said


def test_an_item_starts_as_its_stem_and_after_its_task_ended_with_2(
    board: Board,
) -> None:
    item(board, ITEM)
    path, note = where_to(board.post("/start", {"item": ITEM}))
    stem = "the-receipt-reads-its-total-by-row"
    assert (path, note.state) == (f"{board.base}/tasks/{stem}", "done")
    task = read(board, stem).task
    assert (task.ask, task.backlog_item) == (ITEM, ITEM)
    path, held = where_to(board.post("/start", {"item": ITEM}))
    assert (path, held.state) == (f"{board.base}/tasks/{stem}", "done")
    assert held.said == f"This item has a task already: {stem}, shaping."
    ended = partial(holds.moved, status="dropped", line="dropped", now=MOMENT)
    tasks.update(board.state, stem, ended, read(board, stem).revision)
    path, again = where_to(board.post("/start", {"item": ITEM}))
    assert (path, again.state) == (f"{board.base}/tasks/{stem}-2", "done")


def test_his_words_that_name_a_tracked_item_start_a_task_that_holds_it(
    board: Board,
) -> None:
    item(board, ITEM)
    words = f"Reject datetime start and end ({ITEM})"
    path, note = where_to(board.post("/start", {"words": words}))
    assert note.state == "done"
    task = read(board, path.rsplit("/", 1)[-1]).task
    assert (task.ask, task.backlog_item) == (words, ITEM)


def test_an_item_outside_the_backlog_or_gone_starts_nothing(board: Board) -> None:
    path, outside = where_to(board.post("/start", {"item": "README.md"}))
    assert (path, outside.state) == (f"{board.base}/backlog", "refused")
    _path, gone = where_to(board.post("/start", {"item": ITEM}))
    assert "the backlog item" in gone.said.lower()


def dropped_by(monkeypatch: pytest.MonkeyPatch, printed: Envelope) -> list[tuple]:
    """`lem proposals drop` replaced by one that prints `printed`; each call it got."""
    calls: list[tuple] = []

    def ran(checkout: Path, *words: str) -> Envelope:
        calls.append(words)
        return printed

    monkeypatch.setattr(child, "ran", ran)
    return calls


def test_drop_on_a_reviewers_item_runs_the_proposals_drop_and_says_what_keeps_it(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    outcome = msgspec.Raw(b'{"proposals": ["retro of 2026-11-25 #1"]}')
    calls = dropped_by(monkeypatch, Envelope(ok=True, outcome=outcome))
    path, note = where_to(board.post("/backlog/drop", {"item": REVIEWER}))
    assert (path, note.state) == (f"{board.base}/backlog", "done")
    assert "keeps the drop of retro of 2026-11-25 #1" in note.said
    assert calls == [("proposals", "drop", REVIEWER)]


def test_drop_is_refused_for_no_item_an_item_of_the_folder_and_one_a_task_holds(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls = dropped_by(monkeypatch, Envelope(ok=True))
    made(board, "export-check", status="queued", backlog_item=REVIEWER)
    said = [
        where_to(board.post("/backlog/drop", {"item": shown}))[1].said
        for shown in ("", ITEM, REVIEWER)
    ]
    assert said[0].startswith("The drop names no item")
    assert "leaves it on a branch" in said[1]
    assert said[2].startswith("This item has a task already: export-check, queued.")
    assert calls == []


def test_a_refusal_of_the_proposals_drop_is_the_drops_note(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    refusal = Refused(code="not-built", why="proposals drop is not built", fix="later")
    dropped_by(monkeypatch, Envelope(ok=False, refusal=refusal))
    _path, note = where_to(board.post("/backlog/drop", {"item": REVIEWER}))
    assert (note.state, note.said) == (
        "refused",
        "Proposals drop is not built: later.",
    )
    assert note.act == backlog.ACT


# The overlay's form: the owner's words and his images, posted as `multipart/form-data`.
PNG = b"\x89PNG\r\n\x1a\n" + b"a screenshot of the card"
OTHER_PNG = b"\x89PNG\r\n\x1a\n" + b"another screenshot"
WEBP = b"RIFF\x10\x00\x00\x00WEBPVP8 " + b"a photo"
PDF = b"%PDF-1.7\n" + b"the notes"
CUT = "the card cuts its title"
CUT_SLUG = "the-card-cuts-its-title"
# The plan's values, the test's own, so that the cases of the criteria fail on the base on what
# they assert and not at an import: a start stages its images in the state folder's `incoming/`,
# and takes at most ten of them. The size cases make the megabyte small by its dotted name.
INCOMING = "incoming"
IMAGES_MAX = 10
MEGABYTE = "lem.board.acts.images.MEGABYTE"

type Upload = tuple[str, tuple[str, bytes, str]]


def posted(
    board: Board, words: str, *uploads: Upload, path: str = "/start"
) -> httpx.Response:
    """The overlay's form, with `words` and each upload in its `images` field, posted as the
    board's own page posts it."""
    sent = {"origin": ORIGIN, "sec-fetch-site": "same-origin"}
    return board.client.post(
        f"{board.base}{path}",
        data={"words": words, "in": "waits"},
        files=list(uploads) or [("images", ("", b"", "application/octet-stream"))],
        headers=sent,
        follow_redirects=False,
    )


def image(body: bytes, name: str = "image.png", kind: str = "image/png") -> Upload:
    """One file of the `images` field."""
    return ("images", (name, body, kind))


def short(body: bytes) -> str:
    """The first 12 hex digits of the SHA-256 of `body`, as the ask names a file."""
    return hashlib.sha256(body).hexdigest()[:12]


def media_of(board: Board, slug: str) -> dict[str, bytes]:
    """The files of the task's media folder, by name."""
    folder = places.task_folder(board.state, slug) / "media"
    return {one.name: one.read_bytes() for one in sorted(folder.iterdir())}


def incoming(board: Board) -> list[Path]:
    """What the starts left in the state folder's `incoming/`."""
    folder = board.state / INCOMING
    return sorted(folder.rglob("*")) if folder.exists() else []


def test_a_start_with_two_screenshots_saves_each_in_media_and_its_ask_names_them(
    board: Board,
) -> None:
    path, note = where_to(posted(board, CUT, image(PNG), image(WEBP, "p.webp")))
    assert (path, note.state) == (f"{board.base}/tasks/{CUT_SLUG}", "done")
    assert note.said.startswith(f"Lem opened the session {CUT_SLUG}")
    assert media_of(board, CUT_SLUG) == {"image-1.png": PNG, "image-2.webp": WEBP}
    assert read(board, CUT_SLUG).task.ask == (
        f"{CUT}\nThe owner's images, in the task directory: "
        f"media/image-1.png (sha256 {short(PNG)}), "
        f"media/image-2.webp (sha256 {short(WEBP)})."
    )
    assert opens(board, CUT_SLUG) == ["new"]
    assert incoming(board) == []


# The owner's request on three lines, as the form's text area sends it, and the slug the board
# made for the same words on one line before it kept his line breaks.
LINES = ("Fix the export", "- keep the gift note", "- keep the order of the columns")
LINES_SLUG = "fix-the-export-keep-the"


def test_his_words_on_three_lines_keep_each_line_in_the_ask_and_name_the_task_as_before(
    board: Board,
) -> None:
    path, note = where_to(posted(board, "\r\n".join(LINES) + "\r\n"))
    assert (path, note.state) == (f"{board.base}/tasks/{LINES_SLUG}", "done")
    assert read(board, LINES_SLUG).task.ask == "\n".join(LINES)


def test_the_line_of_his_images_comes_after_his_lines_on_a_line_of_its_own(
    board: Board,
) -> None:
    path, note = where_to(posted(board, "\r\n".join(LINES), image(PNG)))
    assert (path, note.state) == (f"{board.base}/tasks/{LINES_SLUG}", "done")
    assert read(board, LINES_SLUG).task.ask.splitlines() == [
        *LINES,
        f"The owner's images, in the task directory: media/image-1.png (sha256 {short(PNG)}).",
    ]


def test_the_name_of_an_image_never_comes_from_the_upload(board: Board) -> None:
    upload = image(PNG, "../task.json", "application/json")
    path, note = where_to(posted(board, CUT, upload))
    assert (path, note.state) == (f"{board.base}/tasks/{CUT_SLUG}", "done")
    assert media_of(board, CUT_SLUG) == {"image-1.png": PNG}
    saved = read(board, CUT_SLUG)
    assert saved.task.ask.startswith(f"{CUT}\n")
    assert saved.task.slug == CUT_SLUG


def test_a_pdf_is_refused_with_its_format_named_and_nothing_starts(
    board: Board,
) -> None:
    before = tasks.every(board.state)
    upload = image(PDF, "notes.pdf", "application/pdf")
    path, note = where_to(posted(board, CUT, image(PNG), upload))
    assert (path, note.state) == (f"{board.base}/waits", "refused")
    assert note.said == "PDF is no image the board takes: PNG, JPEG, GIF or WebP."
    assert tasks.every(board.state) == before
    assert incoming(board) == []


def test_a_start_with_an_image_and_no_words_is_refused_with_the_words_line(
    board: Board,
) -> None:
    before = tasks.every(board.state)
    path, note = where_to(posted(board, "  ¿¡ ", image(PNG)))
    assert (path, note.state) == (f"{board.base}/waits", "refused")
    assert note.said.startswith("Type a few words that say what the task is")
    assert tasks.every(board.state) == before
    assert incoming(board) == []


def test_the_words_are_checked_before_the_format(board: Board) -> None:
    _path, note = where_to(posted(board, "", image(PDF, "notes.pdf")))
    assert note.said.startswith("Type a few words")


def test_an_empty_file_input_is_no_image_and_the_words_start_the_task(
    board: Board,
) -> None:
    path, note = where_to(posted(board, CUT))
    assert (path, note.state) == (f"{board.base}/tasks/{CUT_SLUG}", "done")
    assert read(board, CUT_SLUG).task.ask == CUT
    assert not (places.task_folder(board.state, CUT_SLUG) / "media").exists()


def test_more_than_ten_images_or_one_over_its_size_is_refused(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    many = [image(PNG)] * (IMAGES_MAX + 1)
    _path, count = where_to(posted(board, CUT, *many))
    assert count.said == (
        "A start takes at most 10 images, and this one has 11: remove the ones the task "
        "can do without."
    )
    _path, unread = where_to(posted(board, CUT, *many, image(PNG)))
    assert unread.said.startswith("The board could not read the form of this start")
    monkeypatch.setattr(MEGABYTE, 100)
    _path, size = where_to(posted(board, CUT, image(PNG), image(PNG * 70)))
    assert size.said.startswith("Image 2 is over the 20 MB an image may have")
    assert all(one.task.slug != CUT_SLUG for one in tasks.every(board.state))
    assert incoming(board) == []


def test_a_request_over_its_size_or_with_no_size_is_refused(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(MEGABYTE, 1)
    _path, over = where_to(posted(board, CUT, image(PNG * 3)))
    assert over.said.startswith("This start says no size, or it is over the 64 MB")
    monkeypatch.undo()
    body = b"--b\r\ncontent-disposition: form-data; name=words\r\n\r\nhi\r\n--b--\r\n"
    answer = board.client.post(
        f"{board.base}/start",
        content=iter([body]),
        headers={
            "origin": ORIGIN,
            "sec-fetch-site": "same-origin",
            "content-type": "multipart/form-data; boundary=b",
        },
        follow_redirects=False,
    )
    _path, unsized = where_to(answer)
    assert unsized.said.startswith("This start says no size")
    assert all(one.task.slug != CUT_SLUG for one in tasks.every(board.state))


def test_images_that_did_not_save_refuse_the_start_and_leave_no_folder(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    def full(path: Path, body: bytes) -> None:
        raise OSError(errno.ENOSPC, "No space left on device")

    monkeypatch.setattr(files, "write_whole", full)
    path, note = where_to(posted(board, CUT, image(PNG)))
    assert (path, note.state) == (f"{board.base}/waits", "refused")
    assert note.said.startswith(
        "The images did not save on this Mac (No space left on device)"
    )
    assert all(one.task.slug != CUT_SLUG for one in tasks.every(board.state))
    assert incoming(board) == []


def test_the_same_words_with_other_images_in_the_fetch_are_refused_with_why(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    checked = plugin.checked
    second: list[Note] = []

    def another_start_first(checkout: Path) -> None:
        monkeypatch.setattr(plugin, "checked", checked)
        second.append(where_to(posted(board, CUT, image(OTHER_PNG)))[1])

    monkeypatch.setattr(plugin, "checked", another_start_first)
    path, first = where_to(posted(board, CUT, image(PNG)))
    assert [one.state for one in second] == ["done"]
    assert (path, first.state) == (f"{board.base}/waits", "refused")
    assert "holds other words already" in first.said
    assert media_of(board, CUT_SLUG) == {"image-1.png": OTHER_PNG}
    assert incoming(board) == []


def test_the_same_start_twice_opens_one_task_and_one_session(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    checked = plugin.checked
    second: list[Note] = []

    def the_same_start_first(checkout: Path) -> None:
        monkeypatch.setattr(plugin, "checked", checked)
        second.append(where_to(posted(board, CUT, image(PNG)))[1])

    monkeypatch.setattr(plugin, "checked", the_same_start_first)
    path, first = where_to(posted(board, CUT, image(PNG)))
    assert (path, first.state) == (f"{board.base}/tasks/{CUT_SLUG}", "done")
    assert first.said == f"The task {CUT_SLUG} is on record already."
    assert [one.state for one in second] == ["done"]
    assert media_of(board, CUT_SLUG) == {"image-1.png": PNG}
    assert opens(board, CUT_SLUG) == ["new"]
    assert incoming(board) == []


def query_of(answer: httpx.Response) -> dict[str, list[str]]:
    """The query of the page the act went to."""
    return parse_qs(urlsplit(answer.headers["location"]).query)


def test_a_refused_start_of_the_overlay_goes_back_to_its_view_with_the_overlay_open(
    board: Board,
) -> None:
    """Criteria 11 and 13: a refused start comes back to the view the overlay was opened
    over (`in`), with `new=open`, which opens the overlay with the note and the draft; Tasks,
    which has no `in`, is the workspace's root, and so is a form the parser cannot read."""
    refused = posted(board, "  ¿¡ ", image(PNG))
    assert where_to(refused)[0] == f"{board.base}/waits"
    assert query_of(refused)["new"] == ["open"]
    sent = {"origin": ORIGIN, "sec-fetch-site": "same-origin"}
    for under in ("tasks", "new", "../x"):
        answer = board.client.post(
            f"{board.base}/start",
            data={"words": "  ¿¡ ", "in": under},
            files=[image(PNG)],
            headers=sent,
            follow_redirects=False,
        )
        assert where_to(answer)[0] == f"{board.base}/", under
        assert query_of(answer)["new"] == ["open"], under
    body = b"--b\r\nnot a part\r\n"
    unread = board.client.post(
        f"{board.base}/start",
        content=body,
        headers={
            **sent,
            "content-type": "multipart/form-data; boundary=b",
            "content-length": str(len(body)),
        },
        follow_redirects=False,
    )
    path, note = where_to(unread)
    assert (path, note.state) == (f"{board.base}/", "refused")
    assert query_of(unread)["new"] == ["open"]


def test_a_start_of_the_overlay_opens_the_task_over_the_view_it_came_from(
    board: Board,
) -> None:
    """Criterion 13: the new task's page stands over the view the owner was on."""
    answer = posted(board, CUT, image(PNG))
    assert where_to(answer)[0] == f"{board.base}/tasks/{CUT_SLUG}"
    assert query_of(answer)["in"] == ["waits"]
    assert "new" not in query_of(answer)


def test_a_backlog_start_goes_back_to_the_backlog_with_no_overlay(board: Board) -> None:
    """The backlog's "Start a task" keeps its way back: no overlay of the New task."""
    answer = board.post("/start", {"item": "docs/backlog/not-there.md"})
    assert where_to(answer)[0] == f"{board.base}/backlog"
    assert "new" not in query_of(answer)
