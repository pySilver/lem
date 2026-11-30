"""The overlay's images: the name a refusal gives a format the board does not take, a disk that
refuses an image while the form is read, the state folder a start's images go into, and the
link of a staged image into the task's media folder, which never replaces a file there and
names the cause of one that did not reach it."""

import asyncio
import errno
import io
import os
from pathlib import Path

import pytest
from starlette.datastructures import Headers, UploadFile
from starlette.requests import Request

from lem.board.acts import images, staging
from lem.kernel import files
from lem.kernel.errors import Refusal
from lem.store import tasks

PNG = b"\x89PNG\r\n\x1a\n" + b"a screenshot"
JPEG = b"\xff\xd8\xff\xe0" + b"a photo"


def upload(body: bytes, name: str | None, kind: str | None) -> UploadFile:
    """An upload as Starlette's parser gives it."""
    headers = Headers({"content-type": kind} if kind else {})
    return UploadFile(io.BytesIO(body), size=len(body), filename=name, headers=headers)


@pytest.mark.parametrize(
    ("body", "name", "kind", "said"),
    (
        (b"%PDF-1.7 the notes", "notes.png", "image/png", "PDF"),
        (b"\x00\x00\x00\x18ftypheic....", "IMG_1.HEIC", None, "HEIC"),
        (b"\x00\x00\x00\x18ftypavif....", None, None, "AVIF"),
        (b"some words", "notes.txt", "text/plain", "TXT"),
        (b"<svg/>", "logo", "image/svg+xml", "SVG"),
        (b"bytes", "archive.7z", "application/x-7z-compressed", "7Z"),
        (b"bytes", "data.bin", "application/octet-stream", "BIN"),
        (b"bytes", None, "application/octet-stream", "This file"),
        (b"bytes", "../task.json/<b>", "a/<script>", "This file"),
    ),
)
def test_a_format_the_board_does_not_take_is_named_by_its_bytes_type_or_extension(
    body: bytes, name: str | None, kind: str | None, said: str
) -> None:
    with pytest.raises(Refusal) as refused:
        images.image_of(upload(body, name, kind))
    assert refused.value.why == f"{said} is no image the board takes"
    assert refused.value.fix == "PNG, JPEG, GIF or WebP"


def test_an_image_takes_the_extension_of_its_bytes_and_is_read_again_from_its_start() -> (
    None
):
    found = images.image_of(upload(JPEG, "shot.png", "image/png"))
    assert found.suffix == "jpg"
    assert found.upload.file.read() == JPEG


def test_a_link_never_replaces_a_file_of_the_task_and_says_which_did_not_reach_it(
    tmp_path: Path,
) -> None:
    state = tmp_path / "state"
    shots = (
        images.Image(upload=upload(PNG, "a.png", None), suffix="png"),
        images.Image(upload=upload(JPEG, "b.jpg", None), suffix="jpg"),
    )
    start = staging.staged(state, shots)
    assert start.names == ("image-1.png", "image-2.jpg")
    task = tmp_path / "task"
    (task / "media").mkdir(parents=True)
    (task / "media" / "image-1.png").write_bytes(b"the owner's own file")
    said = staging.linked(start, str(task))
    assert said.startswith("Lem did not save image-1.png in the task's media folder")
    assert (task / "media" / "image-1.png").read_bytes() == b"the owner's own file"
    assert (task / "media" / "image-2.jpg").read_bytes() == JPEG
    staging.dropped(start)
    assert list((state / staging.INCOMING).iterdir()) == []


def test_the_first_images_of_a_state_folder_with_no_marker_leave_it_readable(
    tmp_path: Path,
) -> None:
    state = tmp_path / "state"
    shot = images.Image(upload=upload(PNG, "a.png", None), suffix="png")
    start = staging.staged(state, (shot,))
    assert tasks.every(state) == ()
    staging.dropped(start)
    assert tasks.every(state) == ()


def test_images_are_refused_in_a_state_folder_of_the_lem_before_and_write_nothing(
    tmp_path: Path,
) -> None:
    state = tmp_path / "state"
    state.mkdir()
    (state / "events.jsonl").write_text("{}\n", encoding="utf-8")
    shot = images.Image(upload=upload(PNG, "a.png", None), suffix="png")
    with pytest.raises(Refusal) as refused:
        staging.staged(state, (shot,))
    assert refused.value.code == "old-state"
    assert not (state / staging.INCOMING).exists()


def test_a_full_disk_while_the_parser_spools_an_image_refuses_the_start(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def full(_upload: UploadFile, _data: bytes) -> None:
        raise OSError(errno.ENOSPC, "No space left on device")

    monkeypatch.setattr(UploadFile, "write", full)
    body = (
        b"--b\r\ncontent-disposition: form-data; name=words\r\n\r\nhi\r\n"
        b'--b\r\ncontent-disposition: form-data; name=images; filename="a.png"\r\n'
        b"content-type: image/png\r\n\r\n" + PNG + b"\r\n--b--\r\n"
    )
    with pytest.raises(Refusal) as refused:
        asyncio.run(images.form_of(request_of(body)))
    assert refused.value.code == "images-saved"
    assert refused.value.why.startswith(
        "The images did not save on this Mac (No space left on device)"
    )


def request_of(body: bytes) -> Request:
    """A multipart request of `body`, its boundary `b`, as the server gives it to the act."""
    sent: list[dict[str, object]] = [
        {"type": "http.request", "body": body, "more_body": False}
    ]

    async def receive() -> dict[str, object]:
        return sent.pop(0)

    headers = (
        (b"content-type", b"multipart/form-data; boundary=b"),
        (b"content-length", str(len(body)).encode()),
    )
    scope = {"type": "http", "method": "POST", "headers": list(headers)}
    return Request(scope, receive)


def test_a_link_the_disk_refuses_names_its_cause_and_not_a_file_that_is_there(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    shot = images.Image(upload=upload(PNG, "a.png", None), suffix="png")
    start = staging.staged(tmp_path / "state", (shot,))
    (tmp_path / "task").mkdir()

    def refused(_source: Path, _target: Path) -> None:
        raise OSError(errno.EACCES, "Permission denied")

    monkeypatch.setattr(os, "link", refused)
    said = staging.linked(start, str(tmp_path / "task"))
    assert said == (
        "Lem did not finish the save of image-1.png in the task's media folder "
        "(Permission denied). "
    )
    staging.dropped(start)


def test_a_sync_the_disk_refuses_after_the_links_is_a_line_of_the_note(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    shot = images.Image(upload=upload(PNG, "a.png", None), suffix="png")
    start = staging.staged(tmp_path / "state", (shot,))
    (tmp_path / "task").mkdir()

    def failed(_folder: Path) -> None:
        raise OSError(errno.EIO, "Input/output error")

    monkeypatch.setattr(files, "sync_folder", failed)
    said = staging.linked(start, str(tmp_path / "task"))
    assert said == (
        "Lem did not finish the save of image-1.png in the task's media folder "
        "(Input/output error). "
    )
    staging.dropped(start)


def test_a_start_with_no_image_stages_nothing_and_adds_no_line() -> None:
    assert staging.staged(Path("/nowhere"), ()) == staging.NONE
    assert not staging.NONE.line
    assert not staging.linked(staging.NONE, "/nowhere")
