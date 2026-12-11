"""The mailbox recipe's hook declarations: the command a hook runs, and agterm's `on message`
hook. Codex's own SessionStart hook is read from the hooks Codex lists (`codex_mailbox.py`)."""

import shlex
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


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
