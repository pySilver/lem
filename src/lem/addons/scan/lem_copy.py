"""Where a finding whose cause is in Lem itself goes: the one checkout of the run whose plugin
manifest names the plugin `lem` and whose state folder holds a task of its own, as criterion 3
of the plan of 2026-12-08 asks for the copy where the owner runs Lem's tasks (question 8).

With none, or with two or more, the finding stays in the report, with that reason and a link
that opens a new issue on Lem's project with the finding's text filled in, the project's address
from the manifest of the Lem that runs. The scan opens nothing itself.
"""

from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import urlencode

import msgspec

from lem.kernel import paths
from lem.store import places
from lem.store.task_file import RECORD

if TYPE_CHECKING:
    from lem.records.scan_claim import Claim

MANIFEST = Path(".claude-plugin") / "plugin.json"
NAME = "lem"


class Manifest(msgspec.Struct, kw_only=True):
    """The keys of a plugin's manifest that the scan reads."""

    name: str | None = None
    repository: str | None = None


def manifest_of(folder: Path) -> Manifest:
    """The plugin manifest of `folder`; one that is not there or does not read names
    nothing."""
    try:
        return msgspec.json.decode((folder / MANIFEST).read_bytes(), type=Manifest)
    except OSError, msgspec.DecodeError:
        return Manifest()


def runs_tasks(checkout: Path) -> bool:
    """Whether the state folder of `checkout` holds a task of its own."""
    tasks = checkout / places.STATE / "tasks"
    return any(tasks.glob(f"*/{RECORD}"))


def copies(claim: Claim) -> tuple[str, ...]:
    """The checkouts of the run that are copies of Lem where the owner runs Lem's tasks."""
    return tuple(
        checkout.path
        for checkout in claim.checkouts
        if manifest_of(Path(checkout.path)).name == NAME
        and runs_tasks(Path(checkout.path))
    )


def why_kept(found: tuple[str, ...]) -> str:
    """Why a finding of Lem's own cause stays in the report with the copies `found`."""
    if not found:
        return "its cause is in Lem, and no checkout of this Mac runs Lem's tasks"
    count = len(found)
    named = ", ".join(found)
    return (
        f"its cause is in Lem, and {count} checkouts run Lem's tasks ({named}), so the scan "
        "cannot tell which one"
    )


def issue_link(title: str, body: str) -> str | None:
    """The address that opens a new issue on Lem's project with `title` and `body`, None when
    the manifest of the Lem that runs names no project."""
    project = manifest_of(paths.root()).repository
    if not project:
        return None
    query = urlencode({"title": title, "body": body})
    return f"{project.removesuffix('/')}/issues/new?{query}"
