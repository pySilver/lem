"""The merge question in the owner's Inbox with the pictures of the task's `media/` folder: each
Before and After pair as the Inbox's `Where:`, `Before:` and `After:` lines inside the question
block, the other pictures under it, the merge agent's review attached (criterion 1); a `Missing:`
line with why for each part the Inbox would not show or take, and the question still goes,
also after the Inbox refused one attachment, while a lost reply keeps the first payload and key
(criterion 4); the same parts around the note of a merge with no live session; and no message
for a merge that the merge agent makes alone (criterion 3)."""

import json
import math
import struct
import zlib
from typing import TYPE_CHECKING

import httpx
import msgspec

from fakes import inbox, records
from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.addons.inbox import checked, client, prepare, rules, source, store
from lem.addons.inbox.delivery import Delivery
from lem.addons.inbox.messages import Door
from lem.addons.inbox.records import Look
from lem.app.sessions.here import Here
from lem.kernel import clock
from lem.model.owner import waiting
from lem.model.owner.looks import Look as TaskLook
from lem.model.owner.looks import MergeBasis, Row, Session
from lem.records.landing.propose import MergeRead, Proposed
from lem.records.landing.record import Landing, Pull
from lem.store import guard, places, tasks
from unit.owner.looked import opened, proposed, read

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.messages import Payload

# The explainer page is off in these cases (`branch.explainer = false`): its own are in
# `test_inbox_explainer.py`.
NO_PAGE = MergeBasis(explainer=False)

OPEN = Door(
    running=True, url="http://127.0.0.1:19080", tailnet_url="https://phone.test.invalid"
)
NOW = clock.now()
LATER = NOW + rules.HOLD
SLUG = "board-row-shows-age"
TIP = "b" * 40
BASE = "a" * 40
REVIEW = "merge-review-1.md"
BOARD = "https://board.test.invalid"
CHANGED = "changed while it was read."


def here_of(tmp_path: Path) -> Here:
    """A workspace whose task `board-row-shows-age` is open, with the merge agent's review."""
    state = tmp_path / ".lem" / "state"
    guard.writable(state)
    git = ModelGit(checkout=tmp_path)
    tasks.create(state, records.record(SLUG, status="open"))
    called = Here(
        where=places.Workspace(checkout=tmp_path, lem=state.parent, state=state),
        ports=fake_ports(git, LocalForge(remote=git)),
    )
    (called.folder(SLUG) / REVIEW).write_text(
        "Verdict: call. The row's colors are a look of the owner's.", encoding="utf-8"
    )
    return called


def merge_of(*, live: bool = True, review: str = REVIEW) -> source.RowFacts:
    """The merge of `board-row-shows-age` that the merge agent calls the owner on; `live` False
    is a merge with no live session."""
    call = MergeRead(
        tip=TIP,
        base=BASE,
        base_tree=BASE,
        verdict="call",
        why="The row's colors are a look of the owner's.",
        review=review,
        at=NOW,
    )
    landing = Landing(
        phase="open",
        proposed=Proposed(tip=TIP, base=BASE, at=NOW, green=True, who_acts="owner"),
        reads=(call,),
        pull=Pull(number=7, title="Row age", url="https://forge.test.invalid/pull/7"),
    )
    record = msgspec.structs.replace(
        records.record(SLUG, status="open"), landing=landing
    )
    return source.RowFacts(
        row=Row(kind="merge", key=f"merge:{SLUG}", task=SLUG, since=NOW),
        look=TaskLook(
            record=record, session=Session(live=live, since=NOW), basis=NO_PAGE
        ),
        claude="first" if live else None,
        now=LATER,
    )


def drawn(path: Path, size: tuple[int, int] = (4, 3)) -> Path:
    """A small black picture at `path`, of the kind its suffix names: a BMP for `.bmp`, else a
    PNG. The test writes its bytes itself, so that its cases start where Pillow is not
    installed and fail on the merge message alone."""
    width, height = size
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".bmp":
        path.write_bytes(bitmap(width, height))
    else:
        path.write_bytes(png(width, height, bytes(height * (1 + 3 * width))))
    return path


def header_only(path: Path, width: int, height: int) -> Path:
    """A PNG whose header names `width` × `height` pixels, with almost no pixel data: a size
    that only the header tells."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png(width, height, b""))
    return path


def png(width: int, height: int, rows: bytes) -> bytes:
    """A PNG of `width` × `height` pixels, 8-bit RGB, whose pixel data is `rows`."""
    head = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    chunks = (
        chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")
    )
    return b"\x89PNG\r\n\x1a\n" + chunks


def bitmap(width: int, height: int) -> bytes:
    """A BMP of `width` × `height` black pixels, 24 bits, each row padded to 4 bytes."""
    pixels = bytes((3 * width + 3) // 4 * 4 * height)
    info = struct.pack(
        "<IiiHHIIiiII", 40, width, height, 1, 24, 0, len(pixels), 0, 0, 0, 0
    )
    start = 14 + len(info)
    head = struct.pack("<2sIHHI", b"BM", start + len(pixels), 0, 0, start)
    return head + info + pixels


def chunk(kind: bytes, data: bytes) -> bytes:
    """One chunk of a PNG: its length, its kind, its data and their check."""
    check = struct.pack(">I", zlib.crc32(kind + data))
    return struct.pack(">I", len(data)) + kind + data + check


def drafted(called: Here, found: source.RowFacts) -> Payload:
    """The payload of the merge's message."""
    wait = source.wait_of(found)
    assert wait is not None
    entry = prepare.prepare(called, BOARD, (found,), wait)
    assert entry.payload is not None
    return entry.payload


def block_of(body: str) -> str:
    """The question block of `body`."""
    start = body.index(":::question\n")
    return body[start : body.index("\n:::", start) + len("\n:::")]


def test_criterion_1_the_pair_is_inside_the_question_and_the_other_picture_under_it(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    folder = called.folder(SLUG).resolve()
    before = drawn(folder / "media" / "row-before.png")
    after = drawn(folder / "media" / "row-after.png")
    legend = drawn(folder / "media" / "legend.png")
    sent = drafted(called, merge_of())
    words = sent.body
    block = block_of(words)
    assert block.startswith(f":::question\nMerge {SLUG} at commit {TIP}?\n\n")
    assert words.startswith(f"Attached: the merge agent's review, `{REVIEW}`.\n\n")
    assert sent.attachments == (str(folder / REVIEW),)
    pair = (
        "Where: media/row\n"
        f"Before: ![row-before.png]({before})\n"
        f"After: ![row-after.png]({after})"
    )
    assert f"{pair}\n\n- [ ] Merge\n- [ ] Not now\n:::" in block
    under = words[words.index(block) + len(block) :]
    assert under.startswith(f"\n\n![legend.png]({legend})\n\n[Open the task")
    assert "Missing" not in words


def test_the_message_takes_the_inboxs_eight_kinds_the_board_its_own(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    folder = called.folder(SLUG).resolve()
    drawn(folder / "media" / "row-before.png")
    drawn(folder / "media" / "row-after.bmp")
    legend = folder / "media" / "legend.svg"
    legend.write_text("<svg xmlns='http://www.w3.org/2000/svg'/>", encoding="utf-8")
    (folder / "media" / "notes.pdf").write_bytes(b"%PDF-1.4")
    (folder / "media" / ".hidden.png").write_bytes(b"")
    words = drafted(called, merge_of()).body
    assert "After: ![row-after.bmp](" in block_of(words)
    assert f"![legend.svg]({legend})" in words
    assert "notes.pdf" not in words and ".hidden" not in words


def test_64_pictures_go_as_32_pairs_in_their_order_in_one_question(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    folder = called.folder(SLUG).resolve()
    names = [f"view-{number:02d}" for number in range(32)]
    for name in names:
        drawn(folder / "media" / f"{name}-before.png")
        drawn(folder / "media" / f"{name}-after.png")
    block = block_of(drafted(called, merge_of()).body)
    wheres = [line for line in block.split("\n") if line.startswith("Where: ")]
    assert wheres == [f"Where: media/{name}" for name in names]
    assert block.count("Before: ![") == block.count("After: ![") == 32
    assert "Missing" not in block


def test_criterion_4_a_picture_the_inbox_would_not_show_is_a_missing_line_in_its_place(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    folder = called.folder(SLUG).resolve()
    shots = folder / "media"
    before = drawn(shots / "row-before.png")
    heavy = drawn(shots / "row-after.png")
    with heavy.open("r+b") as grown:
        grown.truncate(checked.LARGEST_BYTES + 400 * 1024)
    header_only(shots / "wide.png", 10_000, 5_001)
    (shots / "folder.png").mkdir()
    legend = drawn(shots / "legend.png")
    sent = drafted(called, merge_of())
    words = sent.body
    block = block_of(words)
    assert (
        "Where: media/row\n"
        f"Before: ![row-before.png]({before})\n"
        "Missing: media/row-after.png, because it is 10.4 MB and the Inbox shows a picture "
        "of 10 MB at most.\n\n- [ ] Merge"
    ) in block
    under = words[words.index(block) + len(block) :]
    assert "Missing: media/folder.png, because it is not a regular file." in under
    assert (
        "Missing: media/wide.png, because it is 10000 × 5001 pixels, 50.1 megapixels, and "
        "the Inbox shows a picture of 50 megapixels at most."
    ) in under
    assert f"![legend.png]({legend})" in under
    assert sent.attachments == (str(folder / REVIEW),)


def test_a_picture_of_exactly_50_megapixels_and_10_mb_still_shows(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    folder = called.folder(SLUG).resolve()
    wide = header_only(folder / "media" / "wide.png", 10_000, 5_000)
    with wide.open("r+b") as grown:
        grown.truncate(checked.LARGEST_BYTES)
    assert f"![wide.png]({wide})" in drafted(called, merge_of()).body


def test_a_picture_path_with_a_space_is_percent_encoded(tmp_path: Path) -> None:
    called = here_of(tmp_path / "my work")
    folder = called.folder(SLUG).resolve()
    drawn(folder / "media" / "a (1).png")
    words = drafted(called, merge_of()).body
    encoded = str(folder).replace(" ", "%20")
    assert f"![a (1).png]({encoded}/media/a%20%281%29.png)" in words


def test_criterion_4_an_attachment_the_inbox_refuses_is_a_missing_line_and_not_attached(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    folder = called.folder(SLUG)
    (folder / "review.env").write_text("Verdict: call.", encoding="utf-8")
    (folder / "reviews").mkdir()
    cases = {
        "review.env": "it has a .env name, which the Inbox never attaches",
        "reviews": "it is a folder, which the Inbox does not attach",
        "../outside.md": "it is outside the task's folder",
        "gone.md": "it is not in the task's folder",
    }
    for name, why in cases.items():
        sent = drafted(called, merge_of(review=name))
        line = f"Missing: the merge agent's review, `{name}`, because {why}."
        assert sent.body.startswith(f"{line}\n\n:::question\n"), name
        assert sent.attachments == (), name


def test_criterion_4_the_inboxs_refusal_of_an_attachment_sends_without_it_and_a_lost_reply_keeps_the_payload(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    folder = called.folder(SLUG).resolve()
    drawn(folder / "media" / "row-after.png")
    found = merge_of()
    wait = source.wait_of(found)
    assert wait is not None
    state = tmp_path / "inbox-state"
    guard.writable(state)
    sends: list[dict[str, object]] = []
    review = str(folder / REVIEW)

    def request(sent: httpx.Request) -> httpx.Response:
        arguments = json.loads(sent.content)["params"]["arguments"]
        sends.append(arguments)
        if len(sends) == 1:
            raise httpx.ReadTimeout("the reply was lost")
        if arguments.get("attachments"):
            refusal = f"validation_error: attachments[0]: {review}: {CHANGED}"
            result = {"isError": True, "content": [{"type": "text", "text": refusal}]}
            return httpx.Response(
                200, json={"jsonrpc": "2.0", "id": 1, "result": result}
            )
        receipt = {"message_id": "msg_1", "url": "/thread/1"}
        return httpx.Response(
            200,
            json={"jsonrpc": "2.0", "id": 1, "result": {"structuredContent": receipt}},
        )

    look = Look(now=LATER, door=OPEN, waits=(wait,))
    with httpx.Client(transport=httpx.MockTransport(inbox.answering(request))) as http:
        service = client.Inbox(opened=OPEN, cwd=tmp_path, http=http, until=math.inf)

        def delivery() -> Delivery:
            return Delivery(
                state=state,
                now=LATER,
                service=service,
                wake=lambda task: True,
                prepare=lambda one: prepare.prepare(called, BOARD, (found,), one),
                saved=store.read(state),
            )

        lost = delivery().run(look, {SLUG: "first"})
        assert lost.problem and lost.entries[0].payload is not None
        first = lost.entries[0]
        done = delivery().run(look, {SLUG: "first"})
    assert sends[1] == sends[0]
    assert sends[0]["attachments"] == [review]
    third = sends[2]
    assert "attachments" not in third
    assert third["idempotency_key"] != first.key
    assert (
        f"Missing: the merge agent's review, `{REVIEW}`, because the owner's Inbox refused "
        f"it: {review}: {CHANGED}"
    ) in str(third["body"])
    assert "Attached: the merge agent's review" not in str(third["body"])
    assert "After: ![row-after.png](" in str(third["body"])
    assert done.problem is None
    assert done.entries[0].sent is not None and done.entries[0].payload is None
    assert done.entries[0].key == third["idempotency_key"]


def test_a_merge_with_no_live_session_gets_its_review_and_pictures_around_its_note(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    folder = called.folder(SLUG).resolve()
    after = drawn(folder / "media" / "row-after.png")
    legend = drawn(folder / "media" / "legend.png")
    found = merge_of(live=False)
    wait = source.wait_of(found)
    assert wait is not None and wait.session is None
    sent = drafted(called, found)
    words = sent.body
    assert ":::question" not in words
    assert words.startswith(f"Attached: the merge agent's review, `{REVIEW}`.\n\n")
    assert (
        f"Where: media/row\nBefore: none\nAfter: ![row-after.png]({after})\n\n"
        f"![legend.png]({legend})"
    ) in words
    assert sent.attachments == (str(folder / REVIEW),)


def test_criterion_3_a_merge_the_merge_agent_makes_alone_sends_no_inbox_message() -> (
    None
):
    alone = opened(SLUG, proposed=proposed(), reads=(read("merge"),))
    rows = waiting.rows((alone,), now=LATER)
    assert source.eligible_rows(rows) == ()
    acts = rules.decide(Look(now=LATER, door=OPEN, waits=()), ())
    assert acts.send == ()
    called = opened(SLUG, proposed=proposed(who="owner"), reads=(read("call"),))
    kinds = [
        row.kind for row in source.eligible_rows(waiting.rows((called,), now=LATER))
    ]
    assert kinds == ["merge"]
