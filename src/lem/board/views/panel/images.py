"""The images of a task's `media/` folder on its Overview, under the request: each picture that
no before-and-after pair holds (`shots.py` shows a pair, or the outcome's text its after), such
as the screenshots the owner gave with the words that started the task. A pair is not shown
twice. The rule of a picture and of a pair, and the kinds the board serves, are
`model/task/media.py`'s."""

from lem.board.inputs.task.cards import Picture
from lem.board.views.panel import shots
from lem.model.task import media as rule


def images(files: shots.Files, media: str) -> tuple[Picture, ...]:
    """Each picture of `files` that no pair holds, from the folder of pictures `media`, in the
    order of its name with its numbers as numbers (`image-2` before `image-10`)."""
    others = rule.others(files, rule.BOARD)
    return tuple(image(path, media) for path in others)


def image(path: str, media: str) -> Picture:
    """One picture, which opens large over the board at a click, named by its file."""
    src = shots.address(path, media)
    return Picture(src=src, href=src, alt=path.removeprefix("media/"))
