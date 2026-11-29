"""The overlay's images: the name a refusal gives a format the board does not take, and the
link of a staged image into the task's media folder, which never replaces a file there."""

import io
from pathlib import Path

import pytest
from starlette.datastructures import Headers, UploadFile

from lem.board.acts import images, staging
from lem.kernel.errors import Refusal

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


def test_a_start_with_no_image_stages_nothing_and_adds_no_line() -> None:
    assert staging.staged(Path("/nowhere"), ()) == staging.NONE
    assert not staging.NONE.line
    assert not staging.linked(staging.NONE, "/nowhere")
