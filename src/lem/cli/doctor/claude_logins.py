"""The rows of a Claude Code login that a role of Lem's loses through its own flags.

A login may live in a settings file: an `apiKeyHelper` or a key of the `env` block in the user's
settings, or in one that a wrapper of `claude` passes with `--settings`. The flags Lem starts a
role with may leave that file out (`claude_roles`). When the plain `claude auth status --json`
says it is logged in, the check asks the status again, once for each distinct set of a role's
flags in use, and keeps only its exit, `loggedIn` and `apiKeySource`, the last as one of the
labels Claude Code prints. A lost login (exit 1, loggedIn false) fails a required role; a login
from another source is a row apart; any other answer, or a `loggedIn` that is no bool, proves
neither. A plain status that is not logged in asks nothing more and is one row at the need of
the roles, and one that does not read is one row that proves nothing. Lem copies no value of
the owner's settings into a seat's: a helper is any command.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.cli.doctor import claude_roles, seat_needs, tool_words
from lem.cli.doctor.row import OPTIONAL, RECOMMENDED, REQUIRED, Row
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from pathlib import Path

    from lem.cli.doctor.look import Look
    from lem.cli.doctor.row import Need

NAME = "Claude logins"
STATUS = ("auth", "status", "--json")
# The labels of `apiKeySource` that Claude Code prints (its own description of the field,
# read in Claude Code 2.1.353 on 2026-12-19), the legacy ones too. A status that names none is
# a login with no API key; one that names another word is "another source".
LABELS = frozenset(
    (
        "ANTHROPIC_API_KEY",
        "apiKeyHelper",
        "/login managed key",
        "none",
        "user",
        "project",
        "org",
        "temporary",
        "oauth",
    )
)
NO_KEY = "none"
OTHER = "another source"
# The labels that name no source of a login, which a row never names as one.
UNNAMED = frozenset((NO_KEY, OTHER))
USED_FOR = "the login of a role that Lem starts with Claude Code and flags of its own"
WAYS = (
    "The owner puts the settings of the login in the managed settings, which every role "
    "reads, or makes his `claude` wrapper merge the caller's `--settings` into its own: Lem "
    "passes its sandbox as an inline `--settings` value with the task's paths, so no fixed file "
    "can hold it. Lem copies none of the owner's settings into a seat"
)
LOST = (
    "Claude Code has a login when the owner starts it plainly, and this role has none with "
    "the flags Lem starts it with. A likely cause, when the login comes from a settings file "
    "(an apiKeyHelper or the env block) or a wrapper of `claude`: `--restricted` leaves out the "
    "user's settings, and Lem's own `--settings` takes the place of the one a wrapper passes. "
    f"{WAYS}"
)
MOVED = (
    "the role logs in, but from another source than the plain `claude`, so its work may go "
    f"to another account or provider. {WAYS}"
)
UNREAD = (
    "the status of Claude Code did not read; that proves neither a login nor its loss: the "
    "owner runs `claude auth status --json` to see it, and lem doctor again"
)


# The words of a role's flags that choose its settings, and a group of roles by them and their
# need.
type Words = tuple[str, ...]
type Group = tuple[Words, Need]


class Status(msgspec.Struct, frozen=True, kw_only=True):
    """What one `claude auth status --json` said: its exit, whether it is logged in (None when
    the answer does not read or its exit and `loggedIn` disagree), and the label of its source."""

    code: int | None
    logged_in: bool | None = None
    source: str = NO_KEY


def label_of(source: object) -> str:
    """The label of an `apiKeySource`: one Claude Code prints, `none` for none, else
    "another source", so that no other word of the answer reaches a row."""
    if source is None:
        return NO_KEY
    return source if isinstance(source, str) and source in LABELS else OTHER


def read(code: int, said: object) -> Status:
    """The status of an answer that decoded: logged in at exit 0 with loggedIn true, lost at
    exit 1 with loggedIn false, not known for any other pair or a loggedIn that is no bool."""
    fields = said if isinstance(said, dict) else {}
    given = fields.get("loggedIn")
    logged_in = None
    if isinstance(given, bool) and code == int(not given):
        logged_in = given
    return Status(
        code=code, logged_in=logged_in, source=label_of(fields.get("apiKeySource"))
    )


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
    return read(ran.returncode, said)


def flags_of(words: Words) -> str:
    """The names of the flags in `words`, without their values."""
    names = [f"`{word}`" for word in words if word.startswith("--")]
    return " and ".join(names) or "no flag"


def unread(row: Row, flags: str, code: int | None) -> Row:
    """`row` of a status that did not read: optional, and neither found nor lost."""
    ended = "did not end" if code is None else f"exit {code}"
    detail = f"the status with {flags} did not read ({ended})"
    return msgspec.structs.replace(row, need=OPTIONAL, detail=detail, without_it=UNREAD)


def lost(row: Row, flags: str, plain: Status) -> Row:
    """`row` of a role whose flags lose the login of the plain `claude`."""
    detail = (
        f"not logged in with {flags} (exit 1), where the plain `claude` is logged in"
    )
    if plain.source not in UNNAMED:
        detail = f"{detail} with {plain.source}"
    return msgspec.structs.replace(row, detail=detail)


def moved(row: Row, roles: str, flags: str, source: str, plain: Status) -> Row:
    """The row apart of a role that logs in through another source than the plain `claude`,
    which names a source only by a label that names one."""
    how = f"through {source} in place of {plain.source}"
    if source in UNNAMED and plain.source in UNNAMED:
        how = "from another source than the plain `claude`"
    elif source in UNNAMED:
        how = f"but not through {plain.source} as the plain `claude`"
    elif plain.source in UNNAMED:
        how = f"through {source}, where the plain `claude` names no known source"
    return msgspec.structs.replace(
        row,
        name=f"Claude login source of the {roles}",
        need=RECOMMENDED,
        found=False,
        detail=f"logged in with {flags}, {how}",
        without_it=MOVED,
    )


def rows_of(group: Group, roles: str, said: Status, plain: Status) -> tuple[Row, ...]:
    """The rows of the roles `roles`, which share the words and the need of `group`, by what
    their status `said` against the plain one."""
    words, need = group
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
        return (lost(row, flags, plain),)
    if said.source == plain.source:
        return (row,)
    return (row, moved(row, roles, flags, said.source, plain))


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
    plain = said[()]
    return tuple(
        row
        for group, roles in groups.items()
        for row in rows_of(group, ", ".join(roles), said[group[0]], plain)
    )


def needs_of(look: Look) -> seat_needs.Needs:
    """The needs of the project's seats, or Lem's own when its settings do not read."""
    try:
        return seat_needs.needs(look)
    except Refusal:
        return seat_needs.LEMS


def plain_unread(plain: Status) -> Row:
    """The one row of a plain status that did not read: optional, and it proves nothing."""
    row = Row(
        name="Claude login of Lem's roles",
        need=OPTIONAL,
        found=False,
        detail=None,
        used_for=USED_FOR,
        without_it=UNREAD,
    )
    return unread(row, "no flag", plain.code)


def signed_out(uses: tuple[claude_roles.Use, ...]) -> Row:
    """The one row of a plain status that is not logged in: every role in `uses` has no login,
    so the row is required when one of them is, as a lost role's row is."""
    need = REQUIRED if any(use.need == REQUIRED for use in uses) else RECOMMENDED
    roles = ", ".join(dict.fromkeys(use.role for use in uses))
    return Row(
        name="Claude login of Lem's roles",
        need=need,
        found=False,
        signed_in=False,
        detail=f"Claude Code is not signed in (exit 1), and Lem starts the {roles} with it",
        used_for=USED_FOR,
        without_it=(
            "each of these roles fails with no login: the owner runs `claude`, types `/login` "
            "in it, and runs lem doctor again"
        ),
    )


def role_rows(look: Look) -> tuple[Row, ...]:
    """The login of each role that starts Claude Code with Lem's flags, while the plain status
    is logged in; one row and no call past the plain one while it is not. Settings that do not
    read are their own row (`active.failed_seats`), and Lem's own seats stand for them."""
    program = look.which(tool_words.CLAUDE.program)
    if program is None:
        return ()
    uses = claude_roles.uses(needs_of(look), look.folder)
    if not uses:
        return ()
    plain = status(look, program, ())
    if plain.logged_in is None:
        return (plain_unread(plain),)
    if not plain.logged_in:
        return (signed_out(uses),)
    return reported(uses, asked(look, program, uses, plain))
