"""The rows of a Claude Code login that a role of Lem's loses through its own flags.

A login by an `apiKeyHelper` lives in a settings file: the user's, or one that a wrapper of
`claude` passes with `--settings`. The flags Lem starts a role with may leave that file out
(`claude_roles`). Only when the plain `claude auth status --json` names `apiKeyHelper` does the
check ask the status again, once for each distinct set of a role's flags in use, and keep only its
exit, `loggedIn` and `apiKeySource`: a lost login fails a required role, a login from another
source is a row apart, and a status that does not read proves neither. Lem copies no value of the
owner's settings into a seat's: a helper is any command and may carry a secret.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.cli.doctor import claude_roles, seat_needs, tool_words
from lem.cli.doctor.row import OPTIONAL, RECOMMENDED, Row
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from pathlib import Path

    from lem.cli.doctor.look import Look
    from lem.cli.doctor.row import Need

NAME = "Claude logins"
HELPER = "apiKeyHelper"
STATUS = ("auth", "status", "--json")
USED_FOR = "the login of a role that Lem starts with Claude Code and flags of its own"
LOST = (
    "Claude Code takes its login from an apiKeyHelper in a settings file, and the flags Lem "
    "starts this role with leave that file out: `--restricted` leaves out the user's settings, "
    "and Lem's own `--settings` takes the place of the one a wrapper of `claude` passes. The "
    "role fails with no login. The owner puts the gateway's settings where the role still reads "
    "them: the managed settings, or one settings file that holds both the gateway and Lem's "
    "sandbox. Lem copies none of the owner's settings into a seat"
)
MOVED = (
    "the role logs in, but not through the apiKeyHelper of the plain `claude`, so its work goes "
    "to another account or provider than the owner's gateway. The owner puts the gateway's "
    "settings where the role still reads them: the managed settings, or one settings file that "
    "holds both the gateway and Lem's sandbox"
)
UNREAD = (
    "the status of Claude Code with this role's flags did not read; that proves neither a "
    "login nor its loss: the owner runs lem doctor again"
)


# The words of a role's flags that choose its settings, and a group of roles by them and their
# need.
type Words = tuple[str, ...]
type Group = tuple[Words, Need]


class Status(msgspec.Struct, frozen=True, kw_only=True):
    """What one `claude auth status --json` said: its exit, and `loggedIn` and `apiKeySource`
    when its output read as a status; `logged_in` None when it did not."""

    code: int | None
    logged_in: bool | None = None
    source: str | None = None


def status(look: Look, program: Path, words: Words) -> Status:
    """The status of `program` with `words` before its subcommand, which takes no flag of the
    session's."""
    ran = look.ran((str(program), *words, *STATUS))
    if ran is None:
        return Status(code=None)
    try:
        said = msgspec.json.decode(ran.stdout or "")
    except msgspec.DecodeError:
        return Status(code=ran.returncode)
    logged_in = said.get("loggedIn") if isinstance(said, dict) else None
    if not isinstance(logged_in, bool) or (logged_in and ran.returncode):
        return Status(code=ran.returncode)
    source = said.get("apiKeySource")
    return Status(
        code=ran.returncode,
        logged_in=logged_in,
        source=source if isinstance(source, str) else None,
    )


def flags_of(words: Words) -> str:
    """The names of the flags in `words`, without their values."""
    names = [f"`{word}`" for word in words if word.startswith("--")]
    return " and ".join(names) or "no flag"


def unread(row: Row, flags: str, code: int | None) -> Row:
    """`row` of a status that did not read: optional, and neither found nor lost."""
    ended = "did not end" if code is None else f"exit {code}"
    detail = f"the status with {flags} did not read ({ended})"
    return msgspec.structs.replace(row, need=OPTIONAL, detail=detail, without_it=UNREAD)


def lost(row: Row, flags: str, code: int | None) -> Row:
    """`row` of a role whose flags lose the login of the plain `claude`."""
    detail = (
        f"not logged in with {flags} (exit {code}), where the plain `claude` logs in "
        f"through {HELPER}"
    )
    return msgspec.structs.replace(row, detail=detail)


def source_of(source: str | None) -> str:
    """The words of a status's `apiKeySource`, which a login of another kind leaves out."""
    return source or "no apiKeySource"


def moved(row: Row, roles: str, flags: str, source: str | None) -> Row:
    """The row apart of a role that logs in through another source than the helper."""
    return msgspec.structs.replace(
        row,
        name=f"Claude login source of the {roles}",
        need=RECOMMENDED,
        found=False,
        detail=f"logged in with {flags}, through {source_of(source)} in place of {HELPER}",
        without_it=MOVED,
    )


def rows_of(roles: str, need: Need, words: Words, said: Status) -> tuple[Row, ...]:
    """The rows of the roles `roles`, which share `words`, by what their status `said`."""
    flags = flags_of(words)
    row = Row(
        name=f"Claude login of the {roles}",
        need=need,
        found=bool(said.logged_in),
        signed_in=said.logged_in,
        detail=f"logged in with {flags}",
        used_for=USED_FOR,
        without_it=LOST,
    )
    if said.logged_in is None:
        return (unread(row, flags, said.code),)
    if not said.logged_in:
        return (lost(row, flags, said.code),)
    if said.source == HELPER:
        return (row,)
    return (row, moved(row, roles, flags, said.source))


def asked(
    look: Look, program: Path, uses: tuple[claude_roles.Use, ...], plain: Status
) -> dict[Words, Status]:
    """The status of each distinct set of words in `uses`, each asked once; no words is the
    plain status."""
    said: dict[Words, Status] = {(): plain}
    for use in uses:
        if use.words not in said:
            said[use.words] = status(look, program, use.words)
    return said


def reported(
    uses: tuple[claude_roles.Use, ...], said: dict[Words, Status]
) -> tuple[Row, ...]:
    """The rows of `uses`, one group for the roles that share their words and their need."""
    groups: dict[Group, list[str]] = {}
    for use in uses:
        groups.setdefault((use.words, use.need), []).append(use.role)
    return tuple(
        row
        for (words, need), roles in groups.items()
        for row in rows_of(", ".join(roles), need, words, said[words])
    )


def needs_of(look: Look) -> seat_needs.Needs:
    """The needs of the project's seats, or Lem's own when its settings do not read."""
    try:
        return seat_needs.needs(look)
    except Refusal:
        return seat_needs.LEMS


def role_rows(look: Look) -> tuple[Row, ...]:
    """The login of each role that starts Claude Code with Lem's flags, while the plain status
    names an apiKeyHelper; no row and no call past the plain one otherwise. Settings that do
    not read are their own row (`active.failed_seats`), and Lem's own seats stand for them."""
    program = look.which(tool_words.CLAUDE.program)
    if program is None:
        return ()
    uses = claude_roles.uses(needs_of(look), look.folder)
    if not uses:
        return ()
    plain = status(look, program, ())
    if plain.source != HELPER:
        return ()
    return reported(uses, asked(look, program, uses, plain))
