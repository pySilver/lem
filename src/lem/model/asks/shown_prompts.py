"""The questions of an ask as its page showed them: each prompt as the ask's stored file holds it.

The stored file names each local picture by the absolute path of its copy (`app/asks/stored.py`),
while the record keeps the path the ask's text wrote, so a picture in a question's first line
makes the two prompts differ. A page shows the stored file (`app/asks/page_made.py`), and its
feedback names each question by the prompt it showed, so the strict read of a page
(`page_read.py`) compares each heading with the prompt of that file. The file is read as the ask
was read (`reading.py`, `made.question_of`), so an ask that a release before stored reads the
same, and the record keeps its prompts.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import made, reading

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.records.asks import Ask


def as_shown(ask: Ask, stored: Callable[[Ask], str]) -> Ask:
    """`ask` with each question's prompt as its stored file, which `stored` reads, holds it; a
    question the file does not hold keeps its prompt."""
    parsed = reading.read(stored(ask), ask.path)
    prompts = {one.number: one.prompt for one in map(made.question_of, parsed.blocks)}
    questions = tuple(
        replace(one, prompt=prompts.get(one.number, one.prompt))
        for one in ask.questions
    )
    return replace(ask, questions=questions)
