"""The standard-library transport for the Stop hook and the agterm adapter."""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.hooks import spawn

if TYPE_CHECKING:
    import subprocess
    from collections.abc import Mapping

TOOL = "agtermctl"
SOCKETS = ("AGTERM_SOCKET", "AGT_SOCKET")
WINDOWS = ("AGTERM_WINDOW_ID", "AGT_WINDOW_ID")


def flagged(
    flag: str, environ: Mapping[str, str], names: tuple[str, ...]
) -> tuple[str, ...]:
    """The flag and first configured value, or no arguments."""
    given = [environ[name] for name in names if environ.get(name)]
    return (flag, given[0]) if given else ()


def run(
    environ: Mapping[str, str],
    words: tuple[str, ...],
    *,
    window: bool,
    stdin: str | None,
    timeout: float | None,
) -> subprocess.CompletedProcess[str]:
    """Call agtermctl with the socket and window of this environment, `stdin` on its standard
    input (nothing with none), started by `posix_spawn` (`spawn.py`)."""
    sockets = flagged("--socket", environ, SOCKETS)
    windows = flagged("--window", environ, WINDOWS) if window else ()
    return spawn.run(
        (TOOL, *words, *sockets, *windows),
        environ=environ,
        given=stdin,
        text=True,
        timeout=timeout,
    )


def ask_environment(environ: Mapping[str, str]) -> Mapping[str, str]:
    """Put the agtermctl selected for question overlays first on PATH."""
    selected = environ.get("AGTERMCTL")
    if not selected:
        return environ
    path = Path(selected).expanduser().resolve()
    if path.name != TOOL:
        raise ValueError("AGTERMCTL must name the agtermctl executable")
    old = environ.get("PATH", "")
    return {**environ, "PATH": f"{path.parent}:{old}"}
