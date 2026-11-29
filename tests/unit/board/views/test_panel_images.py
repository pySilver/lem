"""The images of a task's `media/` folder on its Overview: each picture that no before-and-after
pair holds, a WebP as a PNG, in the order of their numbers, each opening at its full size."""

from msgspec.structs import replace

from lem.board.views.panel.images import images
from lem.board.views.panel.panel import panel
from unit.board.views.small import task, world

MEDIA = "/studio/shop/tasks/gift-note/media/"


def test_the_overview_shows_each_image_the_owner_gave_the_webp_too() -> None:
    files = ("media/image-1.png", "media/image-2.webp", "task.md")
    seen = replace(task(), files=files)
    shown = panel(world(seen), "gift-note", "overview").overview
    assert shown is not None
    assert [(one.src, one.href, one.alt) for one in shown.images] == [
        (f"{MEDIA}image-1.png", f"{MEDIA}image-1.png", "image-1.png"),
        (f"{MEDIA}image-2.webp", f"{MEDIA}image-2.webp", "image-2.webp"),
    ]


def test_a_pair_is_not_shown_twice_and_a_lone_before_is_shown() -> None:
    files = (
        "media/receipt-before.png",
        "media/receipt-after.png",
        "media/new-view-after.jpg",
        "media/old-before.gif",
        "media/notes.pdf",
        "media/shot.svg",
        "outside.png",
    )
    assert [one.alt for one in images(files, MEDIA)] == ["old-before.gif"]


def test_the_images_keep_the_order_of_their_numbers_and_quote_their_names() -> None:
    files = ("media/image-10.png", "media/image-2.JPEG", "media/a b/#1.gif")
    assert [one.src for one in images(files, MEDIA)] == [
        f"{MEDIA}a%20b/%231.gif",
        f"{MEDIA}image-2.JPEG",
        f"{MEDIA}image-10.png",
    ]


def test_a_task_with_no_image_shows_no_images() -> None:
    seen = replace(task(), files=("task.md", "media/notes.txt"))
    shown = panel(world(seen), "gift-note", "overview").overview
    assert shown is not None
    assert shown.images == ()
