"""A stand-in `plannotator` on a PATH of its own: it plays what the case says for each command, and
writes each call it got (its arguments, what it read on its standard input, its `PLANNOTATOR_`
variables and its process id) to `calls.jsonl` beside it.

A play names what the stand-in does for one command (`annotate`, `inbox status`, `inbox call`,
`card create`, `--version`): the ready line it appends to `PLANNOTATOR_READY_FILE` (with
`--tailscale`, `READY` gives the tailnet's address `TAILNET`), how long it
sleeps after it, what it prints on its output and its errors, how long it still runs after it
printed them (`linger`), and its exit status. No case runs the real program or reaches the
owner's Plannotator.
"""

import json
import sys
from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.adapters.plannotator import PlannotatorCli

if TYPE_CHECKING:
    from pathlib import Path

EXECUTABLE = 0o755
PROGRAM = """#!{python} -I
import json, os, sys, time
from pathlib import Path

here = Path(__file__).resolve().parent
args = sys.argv[1:]
seen = {{
    "args": args,
    "given": sys.stdin.read(),
    "environ": {{k: v for k, v in os.environ.items() if k.startswith("PLANNOTATOR_")}},
    "pid": os.getpid(),
}}
with (here / "calls.jsonl").open("a") as calls:
    calls.write(json.dumps(seen) + "\\n")
plays = json.loads((here / "plays.json").read_text())
key = " ".join(args[:2]) if args[0] in ("inbox", "card") else args[0]
play = plays[key]
ready = os.environ.get("PLANNOTATOR_READY_FILE")
if ready and "ready" in play:
    said = play["ready"]
    if "--tailscale" in args and said == {local!r}:
        said = {tailnet!r}
    with open(ready, "a") as line:
        line.write(said + "\\n")
time.sleep(play.get("sleep", 0))
sys.stdout.write(play.get("out", ""))
sys.stderr.write(play.get("err", ""))
sys.stdout.flush()
time.sleep(play.get("linger", 0))
sys.exit(play.get("code", 0))
"""
# The ready line of Plannotator 0.29.17 (plannotator-surface.md).
READY = '{"url":"http://localhost:61201","isRemote":false,"port":61201,"target":"/abs/doc.md"}'
# The address of a page that runs with `--tailscale`, on the tailnet: the stand-in writes it in
# place of `READY`, as a page for a second Mac gives no address on this Mac's loopback.
TAILNET = "https://mac.tail0.ts.net:61201/"
TAILNET_READY = READY.replace("http://localhost:61201", TAILNET)
# `plannotator inbox status --json` of an Inbox that runs; the program prints it indented, over
# several lines (`apps/hook/server/inbox-command.ts`, `statusCommand`).
RUNNING = {
    "state": "running",
    "running": True,
    "reason": None,
    "url": "http://localhost:4600",
    "port": 4600,
    "pid": 4242,
    "version": "0.29.17",
    "started_at": "2026-12-03T10:00:00.000Z",
    "tailnet_url": None,
    "data_dir": "/tmp/data",
    "record": "/tmp/data/inbox/inbox.json",
    "cli_version": "0.29.17",
}


def status_of(state: str) -> str:
    """`inbox status --json` with `state`, as the program prints it: an Inbox that does not
    run has no address, no port and no process."""
    if state == "running":
        return json.dumps(RUNNING, indent=2) + "\n"
    gone = {"url": None, "port": None, "pid": None, "started_at": None}
    return (
        json.dumps({**RUNNING, **gone, "state": state, "running": False}, indent=2)
        + "\n"
    )


@dataclass
class StandIn:
    """The stand-in in `root / "bin"`, and the adapter that finds it first on its PATH."""

    root: Path

    def __post_init__(self) -> None:
        """Write the program, with no play yet."""
        self.bin.mkdir(parents=True, exist_ok=True)
        program = self.bin / "plannotator"
        program.write_text(
            PROGRAM.format(python=sys.executable, local=READY, tailnet=TAILNET_READY)
        )
        program.chmod(EXECUTABLE)
        self.play({})

    @property
    def bin(self) -> Path:
        """The one folder of the PATH."""
        return self.root / "bin"

    @property
    def pages(self) -> Path:
        """The folder the cases' pages go in, outside any repository."""
        return self.root / "task" / "pages"

    def play(self, plays: dict[str, dict[str, object]]) -> None:
        """What the stand-in does for each command."""
        (self.bin / "plays.json").write_text(json.dumps(plays))

    def calls(self) -> list[dict[str, object]]:
        """Each call the stand-in got, in order."""
        found = self.bin / "calls.jsonl"
        if not found.exists():
            return []
        return [json.loads(line) for line in found.read_text().splitlines()]

    def adapter(self, **environ: str) -> PlannotatorCli:
        """The adapter in a checkout of its own, with the stand-in on its PATH and `environ`."""
        checkout = self.root / "checkout"
        checkout.mkdir(exist_ok=True)
        path = f"{self.bin}:/usr/bin:/bin"
        return PlannotatorCli(
            checkout=checkout, environ={"PATH": path, **environ}, ready_wait=5
        )
