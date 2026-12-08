"""The scan's folder in Lem's home folder, `scan/`, and its claim, `scan/claim.json`, which one
session holds at a time (`records/scan_claim.py`).

Every write of the scan goes into this folder or into the state folder of a repository it files
in: the claim, the lock `scan.lock` that `lem scan begin` holds while it reads and writes the
claim, the day's records and reports, and the told files of `told/`.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel import files, folders
from lem.kernel.errors import Refusal
from lem.records.scan_claim import Claim

if TYPE_CHECKING:
    from pathlib import Path

FOLDER = "scan"
LOCK = "scan.lock"
CLAIM = "claim.json"


def folder_of(home: Path) -> Path:
    """The scan's folder in Lem's home folder `home`, made when it is not there; refused for a
    home folder of the Lem before."""
    folder = folders.home_marked(home) / FOLDER
    folder.mkdir(exist_ok=True)
    return folder


def read(folder: Path) -> Claim | None:
    """The claim of the scan's folder, None when no scan holds it."""
    path = folder / CLAIM
    try:
        body = path.read_bytes()
    except FileNotFoundError:
        return None
    try:
        return msgspec.json.decode(body, type=Claim)
    except msgspec.DecodeError as error:
        raise Refusal(
            "scan-claim",
            f"{path} is no claim of a scan: {error}",
            f"the owner removes {path} when no scan runs, then runs lem scan begin",
        ) from error


def write(folder: Path, claim: Claim) -> None:
    """Write the claim whole."""
    formatted = msgspec.json.format(msgspec.json.encode(claim), indent=2)
    files.write_whole(folder / CLAIM, b"".join((formatted, b"\n")))


def held_by(folder: Path, caller: str | None) -> Claim:
    """The claim of the session `caller`; refused when no claim stands or another session's
    does."""
    claim = read(folder)
    if claim is None or not mine(claim.session, caller):
        holder = "no session" if claim is None else f"the session {claim.session}"
        raise Refusal(
            "not-claimed",
            f"this session does not run the scan: {holder} holds its claim",
            "run lem scan begin first, in the session that runs the scan",
        )
    return claim


def mine(session: str, caller: str | None) -> bool:
    """Whether the claim's session is the caller's, by its id in any case."""
    return caller is not None and session.upper() == caller.upper()


def ended(folder: Path) -> None:
    """Remove the claim: the scan's run is over."""
    (folder / CLAIM).unlink(missing_ok=True)
