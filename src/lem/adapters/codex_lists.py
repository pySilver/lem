"""Codex's two lists of Lem's plugins and of marketplaces, as `codex plugin list --json -m lem` and
`codex plugin marketplace list --json` print them: `lem doctor`'s row of Lem for Codex and the
update of Lem (`app/update/installs.py`) read them. The plugins of the marketplace `lem` alone, as
Lem reads only `lem@lem`: with codex-cli 0.178.0 the list of every marketplace waited on Codex's
remote catalog past `WAIT`, and `-m lem` answered in 0.1 s (the owner's Mac, 2026-12-18).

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
MARKET = "lem"
PLUGINS = ("plugin", "list", "--json", "-m", MARKET)
MARKETS = ("plugin", "marketplace", "list", "--json")
# How long one list may take, in seconds. A guess: on the owner's Mac each took 0.1 s
# (codex-cli 0.178.0, 2026-12-18).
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
    """The installed plugins `codex plugin list --json -m lem` prints."""

    installed: tuple[Listed, ...] = ()


class Market(msgspec.Struct, frozen=True, kw_only=True, rename="camel"):
    """One marketplace as `codex plugin marketplace list --json` prints it."""

    name: str
    marketplace_source: Source | None = None


class Markets(msgspec.Struct, frozen=True, kw_only=True):
    """The marketplaces `codex plugin marketplace list --json` prints."""

    marketplaces: tuple[Market, ...] = ()


class Unread(Exception):
    """A list of Codex's that did not come or does not read; its words say which and why, and
    `line` is the list's command, as the owner types it."""

    def __init__(self, line: str, said: str) -> None:
        super().__init__(f"`{line}` {said}")
        self.line = line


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
    except subprocess.TimeoutExpired as error:
        raise Unread(line, f"did not answer within {WAIT} s") from error
    except OSError as error:
        raise Unread(line, f"did not answer: {error}") from error
    if ran.returncode:
        said = (ran.stderr or ran.stdout).decode(errors="replace").strip()
        raise Unread(line, f"exited {ran.returncode}: {said}")
    return ran.stdout


def decoded[Form](program: Path, words: Words, env: Env, form: type[Form]) -> Form:
    """What `codex WORDS` printed, as `form`; `Unread` when it does not come or read."""
    body = printed(program, words, env)
    try:
        return msgspec.json.decode(body, type=form)
    except msgspec.DecodeError as error:
        line = shlex.join((PROGRAM, *words))
        raise Unread(line, f"printed no list Lem reads: {error}") from error


def plugins(program: Path, environ: Mapping[str, str]) -> Plugins:
    """The plugins of the marketplace `lem` that Codex lists as installed; `Unread` when the
    list does not come or read."""
    return decoded(program, PLUGINS, dict(environ), Plugins)


def markets(program: Path, environ: Mapping[str, str]) -> Markets:
    """The marketplaces Codex lists; `Unread` when the list does not come or read."""
    return decoded(program, MARKETS, dict(environ), Markets)
