"""The task a page of an ask at the Mac belongs to, and the page once it runs
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "The page at the Mac")."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Page as Running
    from lem.records.ask_steps import Page


@dataclass(frozen=True, kw_only=True, slots=True)
class Where:
    """The task's state, its slug and its folder."""

    state: Path
    slug: str
    folder: Path


@dataclass(frozen=True, kw_only=True, slots=True)
class Started:
    """A page that runs: its ask's id, its record in the ask, and the port's page."""

    ask: str
    page: Page
    running: Running

    def key(self) -> str:
        """The page as `ASK/N`: its ask's id and its number in it."""
        number = self.page.number
        return f"{self.ask}/{number}"


def where_of(folder: Path, slug: str) -> Where:
    """The task `slug` of the workspace `folder` is in."""
    state = places.workspace(folder).state
    return Where(state=state, slug=slug, folder=places.task_folder(state, slug))
