"""The shape of a record type, key path by key path: what C085 of `test_release_pair.py` holds
between the record types of `BEFORE` and those of this release.

A key path is the record's own: `task.status`, `task.hold<kind=owner>.on`, `journal[]<kind=state>.at`.
Each key of a struct has whether it is required, its default as its JSON (`UNSET` for a key
written only when set), and its type as a sorted list of atoms: `str`, `null`, `datetime tz=True`,
one `literal="queued"` for each literal value, one `struct<kind=owner>` for each tagged member.
The items of an array sit under the path with `[]`.

This module imports only msgspec, so that the same `shape` runs on the record types of a release's
own tag: `records/before-shape.json` is its output on the types of `v0.4.26`, the release that
`BEFORE` names. A change of this module changes what a snapshot holds, so it takes the snapshot
again (the docstring of `test_release_pair.py` says how).
"""

from typing import cast

import msgspec
from msgspec import inspect

type Shape = dict[str, dict[str, object]]
type Stack = tuple[type, ...]

ITEMS = (inspect.ListType, inspect.VarTupleType, inspect.SetType, inspect.FrozenSetType)
# The parts of a type's info that are other types, not its own constraints.
INNER = frozenset(("item_type", "item_types", "key_type", "value_type", "types"))


def shape(kind: type) -> Shape:
    """Every key path of the record type `kind`, with what its key is."""
    found: Shape = {}
    keys(cast("inspect.StructType", inspect.type_info(kind)), "", found, (kind,))
    return found


def keys(struct: inspect.StructType, path: str, found: Shape, stack: Stack) -> None:
    """Note each key of `struct` under `path`, and walk into its type."""
    for field in struct.fields:
        at = f"{path}.{field.encode_name}" if path else field.encode_name
        entry: dict[str, object] = {"required": field.required}
        if not field.required:
            entry["default"] = default_of(field)
        found[at] = entry
        typed(field.type, at, found, stack)


def default_of(field: inspect.Field) -> str:
    """The default of a key that is not required, as its JSON; `UNSET` when it is written only
    when it is set."""
    if field.default is not msgspec.NODEFAULT:
        return msgspec.json.encode(field.default).decode()
    if field.default_factory is not msgspec.NODEFAULT:
        return msgspec.json.encode(field.default_factory()).decode()
    return "UNSET"


def typed(info: inspect.Type, at: str, found: Shape, stack: Stack) -> None:
    """Note the atoms of `info` at `at`, and walk into each struct and each item of it."""
    entry = found.setdefault(at, {})
    atoms = set(cast("list[str]", entry.get("type", [])))
    for one in members(info):
        atoms.update(atoms_of(one))
        inner(one, at, found, stack)
    entry["type"] = sorted(atoms)


def members(info: inspect.Type) -> tuple[inspect.Type, ...]:
    """The members of a union, its unions flattened; any other type alone."""
    if isinstance(info, inspect.Metadata):
        return members(info.type)
    if not isinstance(info, inspect.UnionType):
        return (info,)
    return tuple(one for member in info.types for one in members(member))


def atoms_of(info: inspect.Type) -> list[str]:
    """What one member of a type is, as the atoms of its key."""
    if isinstance(info, inspect.LiteralType):
        return [
            f"literal={msgspec.json.encode(value).decode()}" for value in info.values
        ]
    if isinstance(info, inspect.StructType):
        return [tagged("struct", info)]
    name = type(info).__name__.removesuffix("Type").lower()
    limits = (
        f"{part}={getattr(info, part)}"
        for part in type(info).__struct_fields__
        if part not in INNER and getattr(info, part) is not None
    )
    return [" ".join((name, *limits))]


def tagged(name: str, struct: inspect.StructType) -> str:
    """`name`, with the tag of `struct` when it has one."""
    if struct.tag is None:
        return name
    return f"{name}<{struct.tag_field}={struct.tag}>"


def inner(info: inspect.Type, at: str, found: Shape, stack: Stack) -> None:
    """Walk into a struct's keys, or into the items of an array or an object; a struct already on
    the walk is not walked again."""
    if isinstance(info, inspect.StructType) and info.cls not in stack:
        keys(info, tagged(at, info), found, (*stack, info.cls))
    elif isinstance(info, ITEMS):
        typed(info.item_type, f"{at}[]", found, stack)
    elif isinstance(info, inspect.TupleType):
        for index, item in enumerate(info.item_types):
            typed(item, f"{at}[{index}]", found, stack)
    elif isinstance(info, inspect.DictType):
        typed(info.key_type, f"{at}{{key}}", found, stack)
        typed(info.value_type, f"{at}{{}}", found, stack)
