"""The changes of a repair, applied to the JSON of a task's old record: each sets one place to a
value, or takes it out, and says in plain words what it did, its old value and its new one. Each
value no change names stays as the old body holds it, and the owner's choices with it."""

import msgspec

from lem.model.task import repair_places


class Change(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """One change of the old body's JSON: the place `at`, and the value it takes (`to`), or
    its removal."""

    at: str
    to: object | msgspec.UnsetType = msgspec.UNSET
    remove: bool = False


def shown(given: object) -> str:
    """A value as the plain words of a change show it: its JSON."""
    return msgspec.json.encode(given).decode()


def applied(document: object, change: Change) -> str:
    """Apply `change` to the old body's JSON `document` in place, and give what it changed in
    plain words: the place, its old value and its new one."""
    at = change.at
    if change.remove == (change.to is not msgspec.UNSET):
        raise repair_places.refused(
            f"the change at {at} gives a value or a removal, one of the two"
        )
    holder, key = repair_places.parent(document, at)
    if isinstance(holder, list):
        old = in_list(holder, key, change)
    else:
        old = in_object(holder, key, change)
    if change.remove:
        return f"{at}: {old} is taken out"
    return f"{at}: {old} becomes {shown(change.to)}"


def in_list(holder: list[object], key: str, change: Change) -> str:
    """Apply `change` to the item `key` of a list, and give its old value in words."""
    place = repair_places.index(holder, key, change.at)
    old = shown(holder[place])
    if change.remove:
        holder.pop(place)
    else:
        holder[place] = change.to
    return old


def in_object(holder: dict[str, object], key: str, change: Change) -> str:
    """Apply `change` to the key `key` of an object, and give its old value in words."""
    if key not in holder:
        if change.remove:
            raise repair_places.refused(f"the old body holds nothing at {change.at}")
        holder[key] = change.to
        return "nothing"
    old = shown(holder[key])
    if change.remove:
        holder.pop(key)
    else:
        holder[key] = change.to
    return old


def changed(
    document: object, changes: tuple[Change, ...]
) -> tuple[bytes, tuple[str, ...]]:
    """The old body's JSON with each change applied, as bytes, and what each changed in plain
    words; refused with no change."""
    if not changes:
        raise repair_places.refused("it names no change")
    said = tuple(applied(document, one) for one in changes)
    return msgspec.json.encode(document), said
