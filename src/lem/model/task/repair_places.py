"""A place in the JSON of a task's old record, as a repair's change names it: `/landing/tip`, or
`/task/decisions/2/by` for an item of a list (RFC 6901, with `~1` for `/` and `~0` for `~`).
A place the old body does not hold refuses the repair's file, and nothing is written."""

from lem.kernel.errors import Refusal

CODE = "repair-file"

type Holder = dict[str, object] | list[object]


def refused(why: str) -> Refusal:
    """The refusal of a repair's file that cannot apply."""
    return Refusal(
        CODE,
        f"the repair's file does not apply: {why}; nothing is written",
        'give each change as {"at": "/landing/tip", "to": VALUE} or '
        '{"at": "/task/x", "remove": true}, each place one the old body holds',
    )


def steps(at: str) -> tuple[str, ...]:
    """The keys of the place `at`, each unescaped."""
    if not at.startswith("/"):
        raise refused(f"{at!r} is no place: it starts with /")
    return tuple(map(unescaped, at[1:].split("/")))


def unescaped(key: str) -> str:
    """A key of a place as JSON holds it: `~1` read as `/`, then `~0` as `~`."""
    return key.replace("~1", "/").replace("~0", "~")


def index(found: list[object], key: str, at: str) -> int:
    """The position `key` names in a list; refused when the list has none there."""
    if not key.isdigit() or int(key) >= len(found):
        raise refused(f"{at} names no item of its list")
    return int(key)


def step(holder: object, key: str, at: str) -> object:
    """What `holder` holds at `key`; refused when it holds nothing there."""
    if isinstance(holder, dict) and key in holder:
        return holder[key]
    if isinstance(holder, list):
        return holder[index(holder, key, at)]
    raise refused(f"the old body holds nothing at {at}")


def parent(document: object, at: str) -> tuple[Holder, str]:
    """The object or list that holds the place `at`, and the place's last key; refused when
    the old body holds no such place."""
    keys = steps(at)
    holder = document
    for key in keys[:-1]:
        holder = step(holder, key, at)
    if isinstance(holder, (dict, list)):
        return holder, keys[-1]
    raise refused(f"the old body holds nothing at {at}")
