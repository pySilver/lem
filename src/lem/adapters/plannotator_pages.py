"""The open of the Plannotator port's page: an annotate page for a document.

The document is checked for a heading of its own before any page starts (criterion 6): its first
line is a `# ` heading. The documents the page shows before it (`PageFile.before`, the explainer of
the criteria's page and the version of the mockup the owner approved) come first in the same
review, each from where it is. `--tailscale` is a parameter of the open, for a page of a second
Mac, which Plannotator 0.29.17 takes for `annotate` (its `apps/hook/server/index.ts`,
`TAILSCALE_COMMANDS`).
"""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from lem.adapters.plannotator_page import (
    HEADING,
    PageFiles,
    arguments,
    claimed,
    command,
    headless,
)
from lem.adapters.plannotator_process import READY_SECONDS, awaited, launched
from lem.adapters.plannotator_run import PlannotatorRun, loopback
from lem.ports.plannotator import Page, PageFile

if TYPE_CHECKING:
    import subprocess


@dataclass(frozen=True, kw_only=True)
class PageOpens(PlannotatorRun):
    """The opens of a page, and the programs this process started, by their ids."""

    ready_wait: float = READY_SECONDS
    held: dict[int, subprocess.Popen[bytes]] = field(default_factory=dict)

    def annotate(self, where: PageFile, text: str, *, tailscale: bool) -> Page:
        """An annotate page for `text`, after the documents `where.before` in one review, with
        Approve, read as one decision at its end."""
        files = claimed(where)
        files.document.write_text(text)
        if not HEADING.match(text.split("\n", 1)[0]):
            raise headless(files.document)
        return self.opened(files, tailscale=tailscale)

    def opened(self, files: PageFiles, *, tailscale: bool) -> Page:
        """Start the page's program and wait for its address, on 127.0.0.1 for a page of this
        Mac."""
        given = arguments(files.document, before=files.before, tailscale=tailscale)
        argv = [self.program(), *given]
        proc = launched(argv, files, self.environ, self.checkout)
        self.held[proc.pid] = proc
        asked = command(files.document, files.before)
        ready = awaited(proc, files, self.ready_wait, asked)
        return Page(
            kind="annotate",
            document=str(files.document),
            url=loopback(ready.url),
            pid=proc.pid,
        )
