"""How the Plannotator adapter runs `plannotator`: one process for each call, in the main checkout,
its whole output read as one JSON document into the port's records, and the environment of a
page.

A record that does not decode (a key renamed or missing) is `Unanswered` with the decoder's
words, which name the key, and the command that printed it: never an empty answer. A refusal of
`inbox call` or `card` (exit 1 or 2, `CODE: message` on standard error) is a refusal with
Plannotator's code and words.

A page starts from no `PLANNOTATOR_` variable of the caller's environment but the data folder, then
sets each value it needs (the plan's decision 10): sharing off, local mode, off the tailnet
unless the open asks for it, no browser, no advertised host, and a ready file of its own.
Plannotator 0.29.17 reads about forty such variables, and several move a page off this Mac or off
its loopback port.

A page on this Mac is given at `http://127.0.0.1:PORT`: the agterm overlay refuses a plain-http
page on `plannotator.localhost`, the host that `urlHost` in the owner's
`~/.plannotator/config.json` makes Plannotator advertise (App Transport Security, 2026-12-05).
"""

import re
import shutil
import subprocess
from dataclasses import dataclass
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

import msgspec
from msgspec.json import Decoder

from lem.kernel.errors import Refusal
from lem.ports.faults import Unanswered

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

PROGRAM = "plannotator"
PREFIX = "PLANNOTATOR_"
DATA_FOLDER = "PLANNOTATOR_DATA_DIR"
# What every page sets. `PLANNOTATOR_REMOTE=0` is set, not only left out: with no value,
# Plannotator takes remote mode from `SSH_TTY` or `SSH_CONNECTION` (the plan's decision 8).
# `PLANNOTATOR_TAILSCALE=0` outranks the `tailscale` key of the owner's settings, and the flag
# `--tailscale` outranks it (Plannotator's `packages/shared/config.ts`,
# `resolveSessionTailscale`).
# `PLANNOTATOR_URL_HOST` empty outranks `urlHost` of the owner's settings, so a local page
# advertises `http://localhost:PORT`, never his `plannotator.localhost`; it is the value
# Plannotator sets itself for `--tailscale`. A local page of Plannotator 0.29.18 does not take
# `127.0.0.1` there: it advertises `localhost` all the same, with a warning on its errors (a run
# of 2026-12-05), so `loopback` gives the page its address.
PAGE = (
    ("PLANNOTATOR_SHARE", "disabled"),
    ("PLANNOTATOR_REMOTE", "0"),
    ("PLANNOTATOR_TAILSCALE", "0"),
    ("PLANNOTATOR_BROWSER", "none"),
    ("PLANNOTATOR_URL_HOST", ""),
)
# The address a local page binds (Plannotator's `packages/server/remote.ts`, `LOOPBACK_HOST`).
LOOPBACK = "127.0.0.1"
LOCAL_NAME = "localhost"
READY = "PLANNOTATOR_READY_FILE"
# The longest a call may take, in seconds (an unmeasured estimate; `inbox status` took 0.19 s on
# 2026-12-01, `src/lem/addons/inbox/door.py`).
SECONDS = 30
# The install line of Plannotator's own install script.
INSTALL = "curl -fsSL https://plannotator.ai/install.sh | bash"
# The first line of a refusal of `inbox call` or `card`: `CODE: message`.
REFUSED = re.compile(r"(?P<code>[a-z_]+): (?P<said>.+)")
# The fix of a refusal Lem knows, by Plannotator's code.
FIXES = (
    (
        "board_off",
        (
            "the owner turns the Board on in the Plannotator Inbox's Settings, "
            "Capabilities (or runs plannotator inbox capability board on), then run this "
            "again"
        ),
    ),
)
OTHER_FIX = (
    "read Plannotator's words; plannotator inbox --help says what each code means"
)


def page_environment(environ: Mapping[str, str], ready: Path) -> dict[str, str]:
    """The environment of a page: `environ` with no `PLANNOTATOR_` variable but the data
    folder, then the values of `PAGE` and the ready file."""
    kept = {
        name: word
        for name, word in environ.items()
        if not name.startswith(PREFIX) or name == DATA_FOLDER
    }
    return {**kept, **dict(PAGE), READY: str(ready)}


def loopback(url: str) -> str:
    """The address a page gives: `url` with `127.0.0.1` in place of the host `localhost`,
    which the agterm overlay loads; any other address (a page over the tailnet) as it is."""
    parts = urlsplit(url)
    if parts.hostname != LOCAL_NAME:
        return url
    netloc = LOOPBACK if parts.port is None else f"{LOOPBACK}:{parts.port}"
    return parts._replace(netloc=netloc).geturl()


def decoded[Shape](
    said: str | bytes, shape: type[Shape] | Decoder[Shape], command: str
) -> Shape:
    """`said`, the output of `command`, as `shape` (a record, or the decoder of a union of
    records); a key that is renamed or missing is `Unanswered` that names the key and the
    command."""
    decoder = shape if isinstance(shape, Decoder) else Decoder(shape)
    try:
        return decoder.decode(said)
    except msgspec.DecodeError as error:
        raise Unanswered(
            PROGRAM, f"{command} printed what Lem does not read: {error}"
        ) from error


def last_words(ran: subprocess.CompletedProcess[str]) -> str:
    """What the program said last: its errors, else its output, else its exit status."""
    said = (ran.stderr or ran.stdout).strip()
    return said or f"exit {ran.returncode}"


def refused(ran: subprocess.CompletedProcess[str], command: str) -> Exception:
    """A failed `inbox call` or `card`: exit 1 or 2 is Plannotator's refusal with its code and
    words, anything else is `Unanswered`."""
    found = REFUSED.match(ran.stderr.strip())
    if ran.returncode not in {1, 2} or found is None:
        return Unanswered(PROGRAM, f"{command} failed: {last_words(ran)}")
    code = found["code"]
    return Refusal(
        f"plannotator-{code}",
        f"{command} was refused: {found['said']}",
        dict(FIXES).get(code, OTHER_FIX),
    )


@dataclass(frozen=True, kw_only=True)
class PlannotatorRun:
    """The main checkout `plannotator` runs in, and the environment of the call."""

    checkout: Path
    environ: Mapping[str, str]

    def program(self) -> str:
        """The path of `plannotator` on the call's PATH; refused when there is none."""
        found = shutil.which(PROGRAM, path=self.environ.get("PATH"))
        if found is None:
            raise Refusal(
                "no-plannotator",
                "plannotator is not on PATH, and Lem asks the owner through it",
                f"install it ({INSTALL}), then run this again",
            )
        return found

    def ran(self, *args: str, given: str = "") -> subprocess.CompletedProcess[str]:
        """`plannotator ARGS` in the main checkout, with `given` on its standard input,
        whatever its exit status."""
        try:
            return subprocess.run(
                [self.program(), *args],
                cwd=self.checkout,
                capture_output=True,
                text=True,
                input=given,
                env=dict(self.environ),
                timeout=SECONDS,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            raise Unanswered(PROGRAM, str(error)) from error
