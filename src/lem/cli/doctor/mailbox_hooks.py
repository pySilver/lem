"""The mailbox recipe's hook declarations in the files of agterm and Codex."""

import shlex
import tomllib
from typing import TYPE_CHECKING

import msgspec

if TYPE_CHECKING:
    from pathlib import Path


class StartHook(msgspec.Struct, frozen=True):
    """The command of a Codex SessionStart hook, if it has one."""

    kind: str = msgspec.field(name="type", default="")
    command: str = ""


class StartGroup(msgspec.Struct, frozen=True):
    """The hooks Codex can run for a SessionStart matcher."""

    hooks: tuple[StartHook, ...] = ()


def matches(
    command: str, selector: str, programs: set[str], option: str | None = None
) -> bool:
    """The recipe's command and selector, with the quoting read by the shell. A selector whose
    parser in `mailbox-chat.py` takes an option (`agterm-hook --codex PATH`) may carry it once."""
    try:
        program, action, *rest = shlex.split(command, comments=True)
    except ValueError:
        return False
    return program in programs and action == selector and optional(rest, option)


def optional(words: list[str], option: str | None) -> bool:
    """No word after the selector, or the option once with a path, in either form that argparse
    reads (`--codex PATH`, `--codex=PATH`). Anything else is not the recipe's line: another
    option, an abbreviation, a path that is empty or starts with a dash, a word more."""
    if not words:
        return True
    pair = words
    if len(words) == 1:
        pair = words[0].split("=", 1)
    match pair:
        case [given, path] if given == option:
            return path[:1] not in {"", "-"}
        case _:
            return False


def start_groups(path: Path) -> tuple[StartGroup, ...]:
    """The groups of the SessionStart event in Codex's configuration. Only that event is
    read: Codex keeps a table of its own beside the events (`hooks.state`, the hooks the owner
    trusted), which is no list of groups."""
    config = tomllib.loads(path.read_text(encoding="utf-8"))
    events = config.get("hooks", {})
    return msgspec.convert(events.get("SessionStart", ()), tuple[StartGroup, ...])


def start_hook(path: Path, program: Path) -> bool:
    """Codex's SessionStart has the hook that registers the pane's thread."""
    try:
        groups = start_groups(path)
    except OSError, ValueError:
        return False
    return any(
        hook.kind == "command"
        and matches(hook.command, "codex-hook", {program.name, str(program)})
        for group in groups
        for hook in group.hooks
    )


def message_hook(path: Path, program: Path) -> bool:
    """agterm runs the recipe on mail, with the script's full path and, for a Codex that
    agterm's own PATH cannot run, the path of that Codex."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError, UnicodeError:
        return False
    hooks = [line.split(maxsplit=2) for line in lines]
    return any(
        words[:2] == ["on", "message"]
        and bool(words[2:])
        and matches(words[2], "agterm-hook", {str(program)}, "--codex")
        for words in hooks
    )
