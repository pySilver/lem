"""`lem task open --image PATH`: the owner's pictures of a task that starts in a session go into
its `media/` folder, and its ask names each with a digest of its bytes; a path Lem cannot read
opens no task, the same open again is a retry, and other bytes under a picture's name stay."""

from typing import TYPE_CHECKING

import pytest

from fakes.command import lem
from lem.app.tasks import open as opening
from lem.app.tasks.opening import Asked
from lem.kernel import files
from lem.kernel.errors import Refusal
from unit.task.spaces import read, refusal, result, workspace

if TYPE_CHECKING:
    from pathlib import Path

PNG = b"\x89PNG\r\n\x1a\n one screenshot"
JPEG = b"\xff\xd8\xff another photo"
ASK = "the gift note is cut off, as in the screenshot"


def pasted(tmp_path: Path) -> tuple[Path, Path]:
    """Two pictures the owner gave in his session: a PNG and a JPEG with a capital extension."""
    folder = tmp_path / "pasted"
    folder.mkdir()
    screenshot = folder / "Screenshot 2026-12-01.png"
    photo = folder / "IMG_0042.JPG"
    screenshot.write_bytes(PNG)
    photo.write_bytes(JPEG)
    return screenshot, photo


def test_each_picture_goes_into_media_and_the_ask_names_it_with_its_digest(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "shop")
    screenshot, photo = pasted(tmp_path)
    ran = lem(
        "task",
        "open",
        "gift-note-cut",
        "--ask",
        ASK,
        "--image",
        str(screenshot),
        "--image",
        str(photo),
        cwd=where.checkout,
    )
    assert ran.code == 0, ran
    media = where.state / "tasks" / "gift-note-cut" / "media"
    assert (media / "image-1.png").read_bytes() == PNG
    assert (media / "image-2.jpg").read_bytes() == JPEG
    first, second = files.digest(PNG)[:12], files.digest(JPEG)[:12]
    assert read(where, "gift-note-cut").task.ask == (
        f"{ASK}\nThe owner's images, in the task directory: media/image-1.png "
        f"(sha256 {first}), media/image-2.jpg (sha256 {second})."
    )
    assert result(ran)["status"] == "shaping"


def test_a_picture_lem_cannot_read_opens_no_task(tmp_path: Path) -> None:
    where = workspace(tmp_path / "shop")
    ran = lem(
        "task",
        "open",
        "gift-note-cut",
        "--ask",
        ASK,
        "--image",
        str(tmp_path / "gone.png"),
        cwd=where.checkout,
    )
    assert refusal(ran)["code"] == "image"
    assert "gone.png" in refusal(ran)["why"]
    assert not (where.state / "tasks" / "gift-note-cut").exists()


def test_the_same_open_again_is_a_retry_and_other_pictures_are_other_words(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "shop")
    screenshot, photo = pasted(tmp_path)
    asked = Asked(slug="gift-note-cut", ask=ASK, images=(str(screenshot),))
    assert opening.opened(where.checkout, asked).made
    again = opening.opened(where.checkout, asked)
    assert (again.made, again.said) == (False, None)
    other = Asked(slug="gift-note-cut", ask=ASK, images=(str(photo),))
    with pytest.raises(Refusal) as refused:
        opening.opened(where.checkout, other)
    assert refused.value.code == "task-exists"


def test_other_bytes_under_a_pictures_name_stay_and_the_open_says_so(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "shop")
    screenshot, _photo = pasted(tmp_path)
    asked = Asked(slug="gift-note-cut", ask=ASK, images=(str(screenshot),))
    opening.opened(where.checkout, asked)
    kept = where.state / "tasks" / "gift-note-cut" / "media" / "image-1.png"
    kept.write_bytes(b"his own edit")
    again = opening.opened(where.checkout, asked)
    assert again.said is not None
    assert "did not save image-1.png" in again.said
    assert kept.read_bytes() == b"his own edit"


def test_an_open_with_no_picture_keeps_his_words_alone(tmp_path: Path) -> None:
    where = workspace(tmp_path / "shop")
    opening.opened(where.checkout, Asked(slug="gift-note-cut", ask=ASK))
    assert read(where, "gift-note-cut").task.ask == ASK
    assert not (where.state / "tasks" / "gift-note-cut" / "media").exists()
