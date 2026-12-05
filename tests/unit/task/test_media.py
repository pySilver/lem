"""The pair rule of a task's `media/` folder, one rule for the board and the owner's Inbox, each
with its own kinds: the board the five it serves, the Inbox its eight."""

from lem.model.task import media

FILES = (
    "media/row-before.png",
    "media/row-After.SVG",
    "media/old-before.gif",
    "media/legend.svg",
    "media/shot-10.avif",
    "media/shot-2.png",
    "media/notes.pdf",
    "outside.png",
    "task.md",
)


def test_the_inbox_takes_its_eight_kinds_and_the_board_its_five() -> None:
    added = media.INBOX - media.BOARD
    assert added == {".svg", ".avif", ".bmp", ".ico"}
    assert media.shown_pairs(FILES, media.INBOX) == {
        "row": {"before": "media/row-before.png", "after": "media/row-After.SVG"}
    }
    assert media.shown_pairs(FILES, media.BOARD) == {}


def test_a_before_alone_is_a_picture_of_its_own_in_the_order_of_its_numbers() -> None:
    assert media.others(FILES, media.INBOX) == (
        "media/legend.svg",
        "media/old-before.gif",
        "media/shot-2.png",
        "media/shot-10.avif",
    )
    assert media.others(FILES, media.BOARD) == (
        "media/old-before.gif",
        "media/row-before.png",
        "media/shot-2.png",
    )
