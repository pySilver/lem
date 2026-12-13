"""The line after Click's usage error for a word that a release or a merge removed (the plan
live-sessions-take-a-new-release-without-a-stop, task 2; criterion 7).

No word of a Lem before is kept (`docs/rulings/rulings.md`), and no update stops a live session,
so a session whose texts came from an older release, or from an older commit of `main`, can call
a command or an option that this app no longer has, and Click ends it with exit 2. `REMOVED` is
the one table of those words, for every app, a release or a build of `main`: each entry is a
command, or an option of a command, that a release or a merge removed, with the step that
replaces it. A usage error of a command the table holds gets that step as one more line on
standard error. On a Mac that runs Lem's own build of `main`, a usage error of another word in a
task's session (`LEM_TASK`) whose `LEM_PLUGIN_COMMIT`, the commit its launch line named, is not
the running build's gets a line that says the session goes on, and names `lem help NOUN` for the
commands of now. Neither line starts a hand-over: the session keeps its task in its phase. The
exit stays 2, and every other usage error gets Click's error alone, or the older app's line
(`older_app.py`), which this module never writes. Read only on a usage error.
"""

import sys
from typing import TYPE_CHECKING, NamedTuple

from lem.cli import nouns
from lem.hooks import switch, where
from lem.kernel import paths
from lem.kernel.errors import Fault
from lem.launch import words_of

if TYPE_CHECKING:
    from collections.abc import Mapping


class Removed(NamedTuple):
    """A word that a release or a merge removed: its command's words, the option that went
    (None when the command went whole), and the line that names the step in its place, with
    `{slug}` for the task's name."""

    command: tuple[str, ...]
    option: str | None
    line: str


# The task's name in a line when neither the command nor the session gives it.
SLUG = "SLUG"
# The length of a commit in the line of an older commit of `main`.
SHORT = 9
# The hand-over after an update, which the release that ships this table removed with its
# option: a session of the release before runs it from step 3 of its header.
UPDATE = Removed(
    command=("session", "next"),
    option="--update",
    line=(
        "lem: Lem runs no hand-over after an update, so `lem session next` has no `--update`. "
        "This line is the release's own word to this session, and it takes the place of steps "
        "4 and 5 of step 3 of the session's header and of that step's \"run no other `lem` "
        'command": the hand-over ends here, and nothing of it is left to fix, to run again or '
        "to ask the owner. This session keeps {slug} in its phase: it starts no close, and "
        "runs `lem session next {slug} --update` no more. The `handoff.md` it wrote stays, and "
        "the session of the next phase reads it: the session now corrects its `## Next step`, "
        "which named `--update`, to the step it takes next, and each line of the file that "
        "says the task goes on in a fresh session. Its texts stay as they are, and it reads each "
        "other file of Lem under the `root` that `lem version` prints now. It goes on with the "
        'task now: with "Read, in this order" of `prompts/session.md`, from its step 2, when it '
        "has not read the task's files yet, else with the task's next step (in the landing, "
        "`lem land next {slug}`)."
    ),
)
REMOVED: tuple[Removed, ...] = (UPDATE,)
OLDER = (
    "lem: the texts of this session are of the older commit {older}, and Lem runs its build of "
    "main at {newer}, where a command or an option of those texts may be gone. This is no "
    "stop: the session keeps {slug} in its phase and goes on, and `{help}` gives the commands "
    "and options of now, of which it runs the one that takes the same step."
)


def options_of(words: list[str], after: int) -> list[str]:
    """The words of the command `words` after its first `after` words and before a `--`."""
    rest = words[after:]
    return rest[: rest.index("--")] if "--" in rest else rest


def named(option: str, given: list[str]) -> bool:
    """Whether the words `given` name the option `option`, alone or as `OPTION=VALUE`."""
    return any(word.partition("=")[0] == option for word in given)


def removed_of(words: list[str]) -> Removed | None:
    """The entry of `REMOVED` that the command `words`, past `--repo`, calls; None for a
    command whose words this app has."""
    for entry in REMOVED:
        size = len(entry.command)
        if tuple(words[:size]) != entry.command:
            continue
        if entry.option is None or named(entry.option, options_of(words, size)):
            return entry
    return None


def slug_in(words: list[str], after: int, environ: Mapping[str, str]) -> str:
    """The task's name: the first word of the command `words` past its first `after` words
    that is no option, else the session's task (`LEM_TASK`), else SLUG."""
    given = (word for word in options_of(words, after) if not word.startswith("-"))
    return next(given, None) or where.slug_of(environ) or SLUG


def help_of(words: list[str]) -> str:
    """`lem help NOUN` for the noun of the command `words`, else `lem help`."""
    noun = words[0] if words else None
    if noun in dict(nouns.NOUNS):
        return f"lem help {noun}"
    return "lem help"


def one_commit(one: str, other: str) -> bool:
    """Whether the two names are of one commit: one is the start of the other, so that a
    short name and a full one match."""
    return one.startswith(other) or other.startswith(one)


def older_commit(words: list[str], environ: Mapping[str, str]) -> str | None:
    """The line for a usage error of `words` in a task's session of an older commit than the
    running build of `main`; None everywhere else."""
    slug = where.slug_of(environ)
    started = environ.get(switch.STARTED, "").strip()
    if slug is None or not started:
        return None
    running = switch.build_of(str(paths.root()), environ)
    if running is None or one_commit(started, running):
        return None
    shown = help_of(words)
    return OLDER.format(
        older=started[:SHORT], newer=running[:SHORT], slug=slug, help=shown
    )


def line(argv: list[str], environ: Mapping[str, str]) -> str | None:
    """The line for a usage error of `argv`: the step of a removed word, or the word of an
    older commit of `main`; None for every other usage error."""
    words = words_of(argv)
    entry = removed_of(words)
    if entry is not None:
        return entry.line.format(slug=slug_in(words, len(entry.command), environ))
    return older_commit(words, environ)


def said(argv: list[str], environ: Mapping[str, str]) -> None:
    """Write the line on standard error when it is due; a failure to tell writes nothing, so
    that the usage error stays Click's own."""
    try:
        found = line(argv, environ)
    except Fault, OSError, ValueError:
        return
    if found is not None:
        sys.stderr.write(f"{found}\n")
