"""The opens of the Plannotator port's pages: an annotate page for a document, and an interview or
a facts page for a bundle.

The document or the bundle is checked for a heading of its own before any page starts (criterion
6): an annotate document's first line is a `# ` heading, and a bundle's title holds something
but spaces. `--tailscale` is a parameter of the open, for a page of a second Mac. Plannotator
0.29.17 takes it only for `review` and `annotate` (its `apps/hook/server/index.ts`,
`TAILSCALE_COMMANDS`; `setup-goal` exits 1 on it), so an interview or a facts page for a second
Mac is refused before anything is written (the plan's decision 9): a local page there would wait
where the owner cannot reach it.
"""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import msgspec

from lem.adapters.plannotator_page import (
    HEADING,
    PageFiles,
    arguments,
    claimed,
    command,
    headless,
)
from lem.adapters.plannotator_process import READY_SECONDS, awaited, launched
from lem.adapters.plannotator_run import PlannotatorRun
from lem.kernel.errors import Refusal
from lem.ports.plannotator import Page, PageFile, PageKind

if TYPE_CHECKING:
    import subprocess

    from lem.ports.plannotator_facts import Facts
    from lem.ports.plannotator_interview import Interview

type Goal = Interview | Facts


@dataclass(frozen=True, kw_only=True)
class PageOpens(PlannotatorRun):
    """The opens of a page, and the programs this process started, by their ids."""

    ready_wait: float = READY_SECONDS
    held: dict[int, subprocess.Popen[bytes]] = field(default_factory=dict)

    def annotate(self, where: PageFile, text: str, *, tailscale: bool) -> Page:
        """An annotate page for `text`, with Approve, read as one decision at its end."""
        files = claimed(where, ".md")
        files.document.write_text(text)
        if not HEADING.match(text.split("\n", 1)[0]):
            raise headless(files.document)
        return self.opened("annotate", files, tailscale=tailscale)

    def interview(self, where: PageFile, bundle: Interview, *, tailscale: bool) -> Page:
        """An interview page for `bundle`."""
        return self.goal("interview", where, bundle, tailscale=tailscale)

    def facts(self, where: PageFile, bundle: Facts, *, tailscale: bool) -> Page:
        """A facts page for `bundle`."""
        return self.goal("facts", where, bundle, tailscale=tailscale)

    def goal(
        self, kind: PageKind, where: PageFile, bundle: Goal, *, tailscale: bool
    ) -> Page:
        """A `setup-goal` page of `kind` for `bundle`; refused for a second Mac."""
        if tailscale:
            raise Refusal(
                "plannotator-no-tailnet",
                f"Plannotator 0.29.17 puts only an annotate page on the tailnet, so an {kind} "
                "page for a second Mac would wait where the owner cannot reach it",
                "ask the owner on an annotate page for a second Mac",
            )
        files = claimed(where, ".json")
        files.document.write_bytes(msgspec.json.encode(bundle))
        if not bundle.title.strip():
            raise headless(files.document)
        return self.opened(kind, files, tailscale=False)

    def opened(self, kind: PageKind, files: PageFiles, *, tailscale: bool) -> Page:
        """Start the page's program and wait for its address."""
        given = arguments(kind, files.document, tailscale=tailscale)
        argv = [self.program(), *given]
        proc = launched(argv, files, self.environ, self.checkout)
        self.held[proc.pid] = proc
        ready = awaited(proc, files, self.ready_wait, command(kind, files.document))
        return Page(
            kind=kind, document=str(files.document), url=ready.url, pid=proc.pid
        )
