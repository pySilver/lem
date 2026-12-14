"""Codex's two lists of plugins and marketplaces, as `codex plugin list --json` and `codex plugin
marketplace list --json` print them: `lem doctor`'s row of Lem for Codex and the update of Lem
(`app/update/installs.py`) read them.

Each plugin and each marketplace may carry its marketplace's source, `marketplaceSource`, which
Codex reads from the `source_type` and `source` of the marketplace in its own settings: for a Git
marketplace the type is `git` and the source the clone address, `https://github.com/OWNER/
NAME.git` for `codex plugin marketplace add OWNER/NAME` (openai/codex rust-v0.177.3,
`codex-rs/cli/src/plugin_cmd.rs`, `JsonMarketplaceSource`, and
`codex-rs/core-plugins/src/marketplace_add/source.rs`, read 2026-12-13). A plugin's `version` is
null when Codex knows none.
"""

import shlex
import subprocess
from typing import TYPE_CHECKING

import msgspec

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

type Words = tuple[str, ...]
type Env = dict[str, str]

PROGRAM = "codex"
PLUGINS = ("plugin", "list", "--json")
MARKETS = ("plugin", "marketplace", "list", "--json")
# How long one list may take, in seconds. A guess: Codex's plugin list may refresh its remote
# catalog first; on the owner's Mac it took 0.7 s (codex-cli 0.177.3, 2026-12-13).
WAIT = 60


class Source(msgspec.Struct, frozen=True, kw_only=True, rename="camel"):
    """A marketplace's source: its type (`git`, `local`) and its address or path."""

    source_type: str = ""
    source: str = ""


class Listed(msgspec.Struct, frozen=True, kw_only=True, rename="camel"):
    """One plugin as `codex plugin list --json` prints it."""

    plugin_id: str
    installed: bool = False
    enabled: bool = False
    version: str | None = None
    marketplace_source: Source | None = None


class Plugins(msgspec.Struct, frozen=True, kw_only=True):
    """The installed plugins `codex plugin list --json` prints."""

    installed: tuple[Listed, ...] = ()


class Market(msgspec.Struct, frozen=True, kw_only=True, rename="camel"):
    """One marketplace as `codex plugin marketplace list --json` prints it."""

    name: str
    marketplace_source: Source | None = None


class Markets(msgspec.Struct, frozen=True, kw_only=True):
    """The marketplaces `codex plugin marketplace list --json` prints."""

    marketplaces: tuple[Market, ...] = ()


class Unread(Exception):
    """A list of Codex's that did not come or does not read; its words say which and why."""


def printed(program: Path, words: Words, env: Env) -> bytes:
    """What `codex WORDS` printed, when it ended with 0; `Unread` otherwise."""
    line = shlex.join((PROGRAM, *words))
    try:
        ran = subprocess.run(
            (str(program), *words),
            capture_output=True,
            check=False,
            timeout=WAIT,
            env=env,
            stdin=subprocess.DEVNULL,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise Unread(f"`{line}` did not answer: {error}") from error
    if ran.returncode:
        said = (ran.stderr or ran.stdout).decode(errors="replace").strip()
        raise Unread(f"`{line}` exited {ran.returncode}: {said}")
    return ran.stdout


def decoded[Form](program: Path, words: Words, env: Env, form: type[Form]) -> Form:
    """What `codex WORDS` printed, as `form`; `Unread` when it does not come or read."""
    body = printed(program, words, env)
    try:
        return msgspec.json.decode(body, type=form)
    except msgspec.DecodeError as error:
        line = shlex.join((PROGRAM, *words))
        raise Unread(f"`{line}` printed no list Lem reads: {error}") from error


def plugins(program: Path, environ: Mapping[str, str]) -> Plugins:
    """The plugins Codex lists as installed; `Unread` when the list does not come or read."""
    return decoded(program, PLUGINS, dict(environ), Plugins)


def markets(program: Path, environ: Mapping[str, str]) -> Markets:
    """The marketplaces Codex lists; `Unread` when the list does not come or read."""
    return decoded(program, MARKETS, dict(environ), Markets)
