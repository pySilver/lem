"""The mailbox recipe's hook declarations: the command a hook runs, and agterm's `on message`
hook. Codex's own SessionStart hook is read from the hooks Codex lists (`codex_mailbox.py`)."""

import shlex
from typing import TYPE_CHECKING

from lem.cli.doctor.mailbox_rules import real

if TYPE_CHECKING:
    from pathlib import Path


def matches(
    command: str, selector: str, programs: set[str], option: str | None = None
) -> bool:
    """The recipe's command and selector, with the quoting read by the shell. `programs` holds
    the program's name and the real file of its path, which the command's own path reaches
    through any link. A selector whose parser in `mailbox-chat.py` takes an option
    (`agterm-hook --codex PATH`) may carry it once."""
    try:
        program, action, *rest = shlex.split(command, comments=True)
    except ValueError:
        return False
    return real(program) in programs and action == selector and optional(rest, option)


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


def message_commands(path: Path) -> list[str]:
    """The command of each `on message` hook in agterm's hooks file."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError, UnicodeError:
        return []
    hooks = (line.split(maxsplit=2) for line in lines)
    return [words[2] for words in hooks if is_message(words)]


def is_message(words: list[str]) -> bool:
    """The words of an `on message` hook with a command after them."""
    head, command = words[:2], words[2:]
    return head == ["on", "message"] and bool(command)


def message_hook(path: Path, program: Path) -> bool:
    """agterm runs the recipe on mail, with the full path of the script's file and, for a
    Codex that agterm's own PATH cannot run, the path of that Codex."""
    script = {real(str(program))}
    return any(
        matches(command, "agterm-hook", script, "--codex")
        for command in message_commands(path)
    )


def runs_file(path: Path, program: Path) -> bool:
    """An `on message` hook runs the script's file, in any form: a second one would deliver
    each mail twice."""
    script = real(str(program))
    return any(first(command) == script for command in message_commands(path))


def first(command: str) -> str | None:
    """The real file of the program a command runs, with the quoting read by the shell."""
    try:
        words = shlex.split(command, comments=True)
    except ValueError:
        return None
    return real(words[0]) if words else None
