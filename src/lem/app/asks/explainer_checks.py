"""The checks of an ask's explainer page outside the write that places it
(`model/asks/explaining.py`): a page of an ask whose explainer is gone from the task's folder does
not open (`lem ask page`), and a write refused for its explainer leaves no stored question behind,
so the session puts the ask again once the page is made.
"""

from contextlib import contextmanager
from typing import TYPE_CHECKING

from lem.app.asks import stored
from lem.app.asks.explained import found
from lem.kernel.errors import Refusal
from lem.model.asks import explaining
from lem.model.task import explainers

if TYPE_CHECKING:
    from collections.abc import Generator
    from pathlib import Path

    from lem.records.asks import Ask


def opens(folder: Path, slug: str, ask: Ask) -> None:
    """Refuse the page of `ask` of the task `slug` whose explainer's file is gone from the
    task's `folder`; an ask that names none, as each of Lem 0.4.26, opens as it did."""
    name = ask.explainer
    if name is None or found(folder, name):
        return
    closed = f'run lem ask close {slug} {ask.id} --why "asked again", then '
    raise Refusal(
        explaining.CODE,
        f"the ask {ask.id} of {slug} names the explainer {explainers.relative(name)}, which is "
        "no longer in the task's folder, so its page does not open",
        closed + explaining.FIX.format(slug),
    )


@contextmanager
def kept_or_removed(folder: Path, ask: Ask) -> Generator[None]:
    """Remove the stored question of `ask` from the task's `folder` when its write refuses it
    for its explainer, so nothing of it stays."""
    try:
        yield
    except Refusal as refusal:
        if refusal.code == explaining.CODE:
            stored.removed(folder, ask)
        raise
