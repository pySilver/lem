"""The words of a rebuild that did not hold, and of a conflict a builder resolves while it holds a
built file: why the rebuild failed, with the file that holds the commands' output, and the
command that writes each built file, which a builder runs and never edits by hand."""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from lem.model.landing.rebuild import Paths, Ran


def ran_said(one: Ran, limit: float) -> str:
    """Why one command failed, or nothing when it ended with exit 0."""
    if one.exit is None:
        return (
            f"Lem ran `{one.command}` for the built file(s), and stopped it at its time "
            f"limit of {limit:g} seconds"
        )
    if one.exit:
        return f"Lem ran `{one.command}` for the built file(s), and it failed (exit {one.exit})"
    return ""


def failure(ran: Sequence[Ran], missing: Paths, outside: Paths, limit: float) -> str:
    """Why a rebuild failed, the first reason it met: a command that failed or ran past its
    time limit, a built file it left missing, or a path it changed that the settings do not
    name with a command that ran; empty when the rebuild held."""
    lines = (ran_said(one, limit) for one in ran)
    said = next(filter(None, lines), "")
    if said or not (missing or outside):
        return said
    commands = ", ".join(f"`{one.command}`" for one in ran)
    if missing:
        gone = ", ".join(missing)
        return f"Lem ran {commands} for the built file(s), and it left {gone} missing"
    changed = ", ".join(outside)
    return (
        f"Lem ran {commands} for the built file(s), and it changed {changed}, which the "
        "settings do not name as built by a command that ran"
    )


def failed(refusal: Refusal, said: str, log: str) -> Refusal:
    """The refusal of a conflict whose rebuild failed: why it failed, and where its output
    is."""
    why = f"{refusal.why}. {said}; its output is in {log}"
    return Refusal(refusal.code, why, refusal.fix)


def by_command(fix: str, files: Sequence[str], built: Mapping[str, str]) -> str:
    """The fix of a conflict a builder resolves, with the command of each built file among
    its files, which writes it in place of a resolution by hand."""
    commands = [(path, built.get(path)) for path in files]
    named = [f"{path} by `{command}`" for path, command in commands if command]
    if not named:
        return fix
    pairs = "; ".join(named)
    return f"{fix}. The builder writes each built file with its command, never by hand: {pairs}"
