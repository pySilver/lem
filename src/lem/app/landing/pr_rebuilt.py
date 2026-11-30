"""What the pull request says of each built file Lem rebuilt at a rebase of its landing
(`Landing.rebuilt`, the latest command for each path): the file, the command that ran as that
run read it from the settings, and that its diff is the build's output; and, for a pull request
the forge called conflicting, which files of the resolution a builder resolved and which Lem
rebuilt.

The lines read the landing's record, never the settings at the proposal, so a command changed
after the rebuild does not change what the pull request says ran. The checks come after `base`,
so the checks that make the pull request green ran on the rebuilt files."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.app.landing.pr_inputs import Lines
    from lem.records.landing.record import Landing
    from lem.records.landing.start import Rebuilt, Resolution

OUTPUT = "its diff is the build's output"


def line(one: Rebuilt) -> str:
    """The line of one rebuilt path: a file of a conflict, or one its command wrote beside
    it."""
    if one.beside:
        return (
            f"{one.path}: written by `{one.command}` at the rebuild of a conflict with the "
            f"base; {OUTPUT}"
        )
    return f"{one.path}: a conflict with the base, rebuilt by `{one.command}`; {OUTPUT}"


def lines(landing: Landing | None) -> Lines:
    """A list item for each path Lem rebuilt in the landing, in the order of the record."""
    if landing is None:
        return ()
    return tuple(f"- {line(one)}" for one in landing.rebuilt)


def counted(paths: Lines, how: str) -> str:
    """The files of a conflict, and how they came onto the base."""
    if len(paths) == 1:
        return f"one conflict in {paths[0]}, {how}"
    listed = ", ".join(paths)
    return f"conflicts in {len(paths)} files, {listed}, {how}"


def by_lem(landing: Landing, conflict: Resolution) -> tuple[Rebuilt, ...]:
    """The rebuilds of the move that made the resolution `conflict`: those of the recorded
    move whose tip is the resolution's; none for a builder's resolution."""
    based = landing.based
    if based is None or based.tip != conflict.after:
        return ()
    return based.rebuilt


def rebuilt_part(built: Lines) -> str:
    """The files of a conflict Lem rebuilt with their commands; empty with none."""
    if not built:
        return ""
    named = "the command" if len(built) == 1 else "the commands"
    return counted(built, f"rebuilt by Lem with {named} the settings name")


def resolved(landing: Landing, conflict: Resolution) -> str:
    """The files of the resolution a builder resolved, and the files of the conflict that Lem
    rebuilt with their commands; a path a command wrote beside them is neither."""
    rebuilt = by_lem(landing, conflict)
    ran = {one.path for one in rebuilt}
    hand = tuple(path for path in conflict.files if path not in ran)
    parts = (
        counted(hand, "resolved by a builder") if hand else "",
        rebuilt_part(tuple(one.path for one in rebuilt if not one.beside)),
    )
    return ", and ".join(filter(None, parts))
