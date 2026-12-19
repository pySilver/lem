"""The row of Codex's login, apart from the row of its program: `codex login status`, run once,
read in three states. An exit 0 is signed in; an exit 1 that says "Not logged in" is a login
confirmed missing; anything else (no start, no end, another exit or other words) proves nothing.
Codex prints its answer to standard error (codex-cli 0.178.0, 2026-12-19), so both streams are
read, and the row keeps none of their words. A login proves no access to a model.
"""

from typing import TYPE_CHECKING

from lem.cli.doctor import tool_words
from lem.cli.doctor.row import OPTIONAL, Row

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look
    from lem.cli.doctor.row import Need

NAME = "codex login"
LOGIN = "codex login"
SIGNED_OUT = "Not logged in"
USED_FOR = "the login each Codex seat starts with"


def signed_in(look: Look) -> bool | None:
    """True when Codex is signed in, False when it says it is not, None when it is not known."""
    program = look.which(tool_words.CODEX.program)
    if program is None:
        return None
    ran = look.ran((str(program), "login", "status"))
    if ran is None:
        return None
    if not ran.returncode:
        return True
    said = (ran.stdout or "") + (ran.stderr or "")
    return False if ran.returncode == 1 and SIGNED_OUT in said else None


def login_rows(look: Look, need: Need) -> tuple[Row, ...]:
    """The login of a Codex on the PATH, at the need of its program's row; no row without
    one. A status that is not known is optional and fails nothing."""
    if look.which(tool_words.CODEX.program) is None:
        return ()
    state = signed_in(look)
    if state is None:
        row = Row(
            name=NAME,
            need=OPTIONAL,
            found=False,
            detail="`codex login status` did not say whether Codex is signed in",
            used_for=USED_FOR,
            without_it=(
                "nothing is known of the login: the owner runs `codex login status` to see "
                "it, and lem doctor again"
            ),
        )
        return (row,)
    if state:
        detail = "signed in; a login does not prove access to a model"
        row = Row(
            name=NAME,
            need=need,
            found=True,
            signed_in=True,
            detail=detail,
            used_for=USED_FOR,
            without_it=None,
        )
        return (row,)
    row = Row(
        name=NAME,
        need=need,
        found=False,
        signed_in=False,
        detail="Codex is installed and not signed in",
        used_for=USED_FOR,
        without_it=(
            "a Codex seat stops with a login error when it starts: the owner signs Codex in "
            "with the line of this row"
        ),
        line=LOGIN,
    )
    return (row,)
