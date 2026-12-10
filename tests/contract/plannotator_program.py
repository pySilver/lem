"""The installed `plannotator` for the journeys that run the Plannotator port on the real
program (`tests/journeys/test_real_inbox_and_terminal.py`).

A case runs the program found on the PATH of the run, at 0.29.17 or a newer release, or it fails
with the line that installs it, on every machine (the plan's decision 5: Shadow CI installs it
before the landing level). Each run has a folder of the case alone: the program, linked into a
`bin` folder that is the only folder of its PATH but the system's, a home, and
`PLANNOTATOR_DATA_DIR`, with `DO_NOT_TRACK=1` and `NO_ANON_PING=1` and no other `PLANNOTATOR_`
variable (`tests/conftest.py` clears every one of the shell's). So no case reads or writes the
owner's Plannotator, his Inbox or his Board.

A case may put a wrapper in the program's place: it writes each call's arguments to
`calls.jsonl` beside it, runs the installed program, and prints its output with one key renamed,
as a release that renames that key would.

A case may start an Inbox of its own (`inbox`): `plannotator inbox --no-open` in the case's data
folder, on a port the Inbox picks (Plannotator's `packages/server/inbox.ts`: "else random"), with
no browser and no connection of the agents it finds (`PLANNOTATOR_INBOX_CONNECT=0`); the close
stops it with `plannotator inbox stop` in the same data folder, which stops only the Inbox of
that folder, so the owner's Inbox gets no message and no call.
"""

import json
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import pytest

from lem.adapters.plannotator import PlannotatorCli, bind
from lem.adapters.plannotator_stop import stop
from lem.ports.place import Place

# The release the port was read from and tested with, and the line of Plannotator's own install
# script that installs it (its `scripts/install.sh`).
TESTED = (0, 29, 17)
INSTALL = "curl -fsSL https://plannotator.ai/install.sh | bash -s -- --version v0.29.17"
EXECUTABLE = 0o755
# How long an Inbox of the case's own takes to run, in seconds: 0.5 s on 2026-12-04 (0.29.18);
# the rest is room for a loaded machine (an unmeasured estimate).
INBOX_START = 30
INBOX_STOP = 15
WRAPPER = """#!{python} -I
import json, subprocess, sys
from pathlib import Path

here = Path(__file__).resolve().parent
with (here / "calls.jsonl").open("a") as calls:
    calls.write(json.dumps(sys.argv[1:]) + "\\n")
ran = subprocess.run([{real!r}, *sys.argv[1:]], stdout=subprocess.PIPE, check=False)
sys.stdout.buffer.write(ran.stdout.replace({key!r}, {renamed!r}))
sys.exit(ran.returncode)
"""


def installed() -> Path:
    """The `plannotator` on the run's PATH; the case fails with the install line when there is
    none."""
    found = shutil.which("plannotator")
    if found is None:
        pytest.fail(
            "plannotator is not on PATH, and the contract of the Plannotator port runs it: "
            f"install it with {INSTALL}",
            pytrace=False,
        )
    return Path(found).resolve()


@dataclass
class Program:
    """The installed program in a case's folder `root`, and the adapter bound to it."""

    root: Path
    ports: list[PlannotatorCli] = field(default_factory=list, init=False)
    server: subprocess.Popen[bytes] | None = field(default=None, init=False)

    def __post_init__(self) -> None:
        """Make the case's folders, link the program into its `bin`, and check its release."""
        for folder in (self.bin, self.home, self.data, self.checkout):
            folder.mkdir(parents=True)
        (self.bin / "plannotator").symlink_to(installed())
        found = self.adapter().version()
        if found.parts < TESTED:
            pytest.fail(
                f"plannotator {found.text} is older than 0.29.17, which the Plannotator port "
                f"was tested with: update it with {INSTALL}",
                pytrace=False,
            )

    @property
    def bin(self) -> Path:
        """The one folder of the PATH but the system's."""
        return self.root / "bin"

    @property
    def home(self) -> Path:
        """The program's home."""
        return self.root / "home"

    @property
    def data(self) -> Path:
        """The program's data folder, empty at the start: no Inbox ever started in it."""
        return self.root / "data"

    @property
    def checkout(self) -> Path:
        """The main checkout the adapter runs the program in."""
        return self.root / "checkout"

    def environ(self) -> dict[str, str]:
        """The case's environment: its PATH, its home and its data folder."""
        return {
            "PATH": f"{self.bin}:/usr/bin:/bin",
            "HOME": str(self.home),
            "PLANNOTATOR_DATA_DIR": str(self.data),
            "DO_NOT_TRACK": "1",
            "NO_ANON_PING": "1",
        }

    def adapter(self, **given: str) -> PlannotatorCli:
        """The adapter as `lem` binds it, with the case's environment and `given`."""
        environ = {**self.environ(), **given}
        port = bind(Place(checkout=self.checkout, home=self.home, environ=environ))
        self.ports.append(port)
        return port

    def inbox(self, session: str) -> PlannotatorCli:
        """Start an Inbox of the case's own data folder, and give the adapter of a shell that
        names the Claude Code session `session`, as Plannotator's plugin names it in each
        command the session runs (`PLANNOTATOR_SESSION_TAG`, `claude-code:ID`)."""
        quiet = {"PLANNOTATOR_INBOX_CONNECT": "0", "PLANNOTATOR_BROWSER": "none"}
        self.server = subprocess.Popen(
            [str(self.bin / "plannotator"), "inbox", "--no-open"],
            cwd=self.checkout,
            env={**self.environ(), **quiet},
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        port = self.adapter(PLANNOTATOR_SESSION_TAG=f"claude-code:{session}")
        until = time.monotonic() + INBOX_START
        while not port.status().running:
            if time.monotonic() > until or self.server.poll() is not None:
                pytest.fail(f"the case's own Inbox did not run in {INBOX_START} s")
            time.sleep(0.2)
        return port

    def wrap(self, key: str = "", renamed: str = "") -> None:
        """Put the wrapper in the program's place: it records each call, and renames `key` to
        `renamed` in what the program prints."""
        program = self.bin / "plannotator"
        real = str(program.resolve())
        program.unlink()
        program.write_text(
            WRAPPER.format(
                python=sys.executable,
                real=real,
                key=key.encode(),
                renamed=renamed.encode(),
            )
        )
        program.chmod(EXECUTABLE)

    def calls(self) -> list[list[str]]:
        """The arguments of each call the wrapper got, in order."""
        found = self.bin / "calls.jsonl"
        if not found.exists():
            return []
        return [json.loads(line) for line in found.read_text().splitlines()]

    def close(self) -> None:
        """Stop every page an adapter of the case opened that still runs, and the case's own
        Inbox."""
        for proc in [proc for port in self.ports for proc in port.held.values()]:
            if proc.poll() is None:
                stop(proc.pid, proc)
        if self.server is None:
            return
        subprocess.run(
            [str(self.bin / "plannotator"), "inbox", "stop"],
            env=self.environ(),
            capture_output=True,
            timeout=INBOX_STOP,
            check=False,
        )
        if self.server.poll() is None:
            stop(self.server.pid, self.server)
