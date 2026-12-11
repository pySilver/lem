"""The reach rule of a `gh` command in a task's session: no agent merges on GitHub or writes to it
through `gh api`, since Lem pushes and merges the task's branch itself.

`gh pr merge` is refused, also with gh's own options before the command (`gh -R o/shop pr merge
412`). A `gh api` call writes when its method is `POST`, `PUT`, `PATCH` or
`DELETE`, also the `POST` that `gh` takes for a REST call with a field (`-f`, `-F`, `--field`,
`--raw-field`, `--input`) and no method; a GraphQL call writes when a field holds a `mutation`,
or a file Lem cannot read (`@FILE`, `--input`). A read, as `gh api graphql -f query='query {
viewer { login } }'`, goes through.
"""

import re

from lem.hooks import reach_words

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Sequence

READS = frozenset(("GET", "HEAD"))
METHODS = frozenset(("-X", "--method"))
FIELDS = frozenset(("-f", "-F", "--field", "--raw-field"))
INPUT = "--input"
# The options of `gh api` that take the next word as their value (`gh api --help`).
VALUED = frozenset(
    (
        *METHODS,
        *FIELDS,
        INPUT,
        "-H",
        "--header",
        "-q",
        "--jq",
        "-t",
        "--template",
        "--hostname",
        "--cache",
        "-p",
        "--preview",
    )
)
# gh's own options before its command that take the next word as their value
# (`gh -R cli/cli pr view 1` answers, gh on this Mac, 2026-12-11).
OWN_VALUED = frozenset(("-R", "--repo"))
OPTION = "-"
GRAPHQL = "graphql"
MUTATION = re.compile(r"\bmutation\b")
FROM_FILE = "@"
API = "api"
# The name `reach_words` gives a word that is no option.
PLAIN = frozenset(("",))
MERGE = (
    "Lem refused `gh pr merge`: in a task's session Lem pushes and merges the task's branch "
    "itself, and a merge in the owner's name is `lem land merge`, which the task's session "
    "runs with his word."
)
WRITE = (
    "Lem refused this `gh api` call: it writes to GitHub, and in a task's session Lem pushes "
    "and merges the task's branch itself. A read (the method GET, or a GraphQL query) goes "
    "through."
)


def refusal(words: Sequence[str]) -> str | None:
    """Why the `gh` command of `words`, the words after `gh`, is refused; None when it goes
    through."""
    words = words[command_at(words) :]
    if list(words[:2]) == ["pr", "merge"]:
        return MERGE
    if "".join(words[:1]) != API:
        return None
    return WRITE if writes(words[1:]) else None


def command_at(words: Sequence[str]) -> int:
    """Where gh's command is in `words`, past gh's own options and their values."""
    at = 0
    while at < len(words) and words[at].startswith(OPTION):
        at += 2 if words[at] in OWN_VALUED else 1
    return at


def writes(words: Sequence[str]) -> bool:
    """Whether the `gh api` call of `words` writes."""
    found = list(reach_words.options(words, VALUED))
    fields = fields_of(found)
    if first_of(found, PLAIN) == GRAPHQL:
        return any(mutates(field) for field in fields)
    method = first_of(found, METHODS)
    if method:
        return method.upper() not in READS
    return bool(fields)


def first_of(found: Sequence[reach_words.Option], names: frozenset[str]) -> str:
    """The value of the first option of `found` named in `names`, or of the first word that is
    no option for `PLAIN`; an empty text when there is none."""
    return next((said for name, said in found if name in names), "")


def fields_of(found: Sequence[reach_words.Option]) -> list[str]:
    """The value each field of `found` gives: the text after `KEY=`, and `@FILE` for a file
    Lem cannot read."""
    return [
        f"{FROM_FILE}{said}" if name == INPUT else said.partition("=")[2]
        for name, said in found
        if name in FIELDS or name == INPUT
    ]


def mutates(field: str) -> bool:
    """Whether a GraphQL field may write: it holds a `mutation`, or a file Lem cannot read."""
    return field.startswith(FROM_FILE) or MUTATION.search(field) is not None
