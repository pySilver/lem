"""The form of a task's record: which forms this Lem writes, which form a record needs, and whether
this Lem may write a record of a form and a release.

A record that holds a key the release before does not know and must not drop takes the form that
key needs (`NEEDS`), above every form that release writes, so that release refuses the write with
`record-form` and leaves the record as it is, where it would have dropped the key. A record with
no such key keeps the default form, `SCHEMA`, which the release before still writes. A key path
is in the syntax of `tests/unit/store/release_shape.py`, and an entry covers the paths under it.
The write of a record (`tasks.writable`) and the repair of one that does not read
(`app/tasks/repair_reads.py`) refuse alike a form this Lem does not write, and a newer release.
"""

import functools
import re
from types import MappingProxyType
from typing import TYPE_CHECKING, NamedTuple, cast

import msgspec

from lem.kernel import release
from lem.kernel.errors import Refusal
from lem.records.record import SCHEMA, Record

if TYPE_CHECKING:
    from collections.abc import Mapping

UPDATE = "the owner updates Lem, then runs the command again"
# The highest form this release writes: at least each form of `NEEDS`, and never lower than the
# release before's, so that a record it raised stays writable when its entry leaves the table.
NEWEST = 3
# The key paths new since the release before, each with the form a record that holds a value
# there needs: each changes what Lem does or shows when a write of that release drops it.
NEEDS = MappingProxyType(
    {
        "task.criteria.protected": 3,
        "landing.draft": 3,
        "landing.dispatches[].criteria_digest": 3,
        "landing.proposed.link_case": 3,
        "task.asks[].put_again": 3,
        "task.criteria.red.tests[].branch_digest": 2,
        "task.criteria.red.tests[].branch_whole": 2,
        "task.questions[].answer.context": 2,
        "task.questions[].answer.other_notes": 2,
        "landing.reviews[].findings[].fix": 2,
        "landing.reviews[].findings[].risk": 2,
        "landing.reviews[].findings[].changes_criterion": 2,
        "landing.reviews[].must[].fix": 2,
        "landing.reviews[].must[].risk": 2,
        "landing.reviews[].must[].changes_criterion": 2,
        "landing.reviews[].proof[].output_evidence": 2,
        "landing.reads[].offer": 2,
        "landing.archived[].findings[].fix": 2,
        "landing.archived[].findings[].risk": 2,
        "landing.archived[].findings[].changes_criterion": 2,
        "landing.archived[].must[].fix": 2,
        "landing.archived[].must[].risk": 2,
        "landing.archived[].must[].changes_criterion": 2,
        "landing.archived[].proof[].output_evidence": 2,
        "landing.answers[].note": 2,
        "landing.answers[].ended": 2,
        "landing.repairs[].fix": 2,
        "landing.repairs[].note": 2,
        "landing.review_limited": 2,
        "landing.scope_ends": 2,
        "journal[]<kind=review-round>.review.findings[].fix": 2,
        "journal[]<kind=review-round>.review.findings[].risk": 2,
        "journal[]<kind=review-round>.review.findings[].changes_criterion": 2,
        "journal[]<kind=review-round>.review.must[].fix": 2,
        "journal[]<kind=review-round>.review.must[].risk": 2,
        "journal[]<kind=review-round>.review.must[].changes_criterion": 2,
        "journal[]<kind=review-round>.review.proof[].output_evidence": 2,
        "journal[]<kind=merge-read>.read.offer": 2,
    }
)
# A step of a key path: a key, `[]` for the items of an array, and a tag that picks a member.
STEP = re.compile(
    r"^(?P<key>[^\[<]+)(?P<items>\[\])?(?:<(?P<field>[^=]+)=(?P<tag>[^>]+)>)?$"
)


class Step(NamedTuple):
    """One step of a key path: the key as its JSON names it, whether it walks into the items
    of an array, and the tag a member must carry, or None."""

    key: str
    walks: bool
    tag: tuple[str, str] | None


def step_of(path: str, part: str) -> Step:
    """The step `part` of the key path `path`."""
    found = STEP.match(part)
    if found is None:
        raise ValueError(f"{path} is no key path: {part}")
    tag = (found["field"], found["tag"]) if found["field"] else None
    walks = bool(found["items"])
    return Step(key=found["key"], walks=walks, tag=tag)


type Steps = tuple[Step, ...]


def parsed() -> tuple[tuple[Steps, int], ...]:
    """The steps of each key path of `NEEDS`, with its form."""
    found = []
    for path, form in NEEDS.items():
        steps = tuple(step_of(path, part) for part in path.split("."))
        found.append((steps, form))
    return tuple(found)


PATHS = parsed()


def marked(record: Record, floor: int = SCHEMA) -> Record:
    """`record` of the highest of its form, `floor` and the form a key of it needs: a write
    keeps the form of the record it read, and never lowers it."""
    form = max(floor, record.schema, needed(record))
    return msgspec.structs.replace(record, schema=form)


def needed(record: Record) -> int:
    """The form `record` needs: the highest form of a key of `NEEDS` that holds a value other
    than its default in it, else the default form."""
    held = (form for steps, form in PATHS if holds(record, steps))
    return max(held, default=SCHEMA)


def holds(node: object, steps: Steps) -> bool:
    """Whether the key at `steps` under the struct `node` holds a value other than its default,
    in one of the items or members it walks through."""
    step, rest = steps[0], steps[1:]
    field = field_of(node, step.key)
    if field is None:
        return False
    kept = getattr(node, field.name)
    if not rest:
        return field.required or kept != default_of(field)
    return any(holds(one, rest) for one in members(kept, step))


def field_of(node: object, key: str) -> msgspec.structs.FieldInfo | None:
    """The field of the struct `node` that its JSON names `key`; None for no struct."""
    if not isinstance(node, msgspec.Struct):
        return None
    return fields_named(type(node)).get(key)


@functools.cache
def fields_named(
    kind: type[msgspec.Struct],
) -> Mapping[str, msgspec.structs.FieldInfo]:
    """The fields of the struct type `kind` by the name its JSON gives each, read once a type:
    a walk of every record asks the same few types for their fields inside the write lock."""
    named = {one.encode_name: one for one in msgspec.structs.fields(kind)}
    return MappingProxyType(named)


def members(kept: object, step: Step) -> tuple[object, ...]:
    """What the walk takes from the value `kept` at `step`: its items when the step walks an
    array, else itself, each only when it carries the step's tag."""
    found: tuple[object, ...] = (kept,)
    if step.walks and isinstance(kept, tuple):
        found = cast("tuple[object, ...]", kept)
    return tuple(one for one in found if tagged(one, step.tag))


def default_of(field: msgspec.structs.FieldInfo) -> object:
    """The default of a key that is not required."""
    if field.default_factory is not msgspec.NODEFAULT:
        return field.default_factory()
    return field.default


def tagged(node: object, tag: tuple[str, str] | None) -> bool:
    """Whether `node` carries the tag `tag`; any node when there is none."""
    if tag is None:
        return True
    config = getattr(node, "__struct_config__", None)
    return config is not None and (config.tag_field, config.tag) == tag


def refusal(slug: str, schema: int, began: str, running: str) -> Refusal | None:
    """Why this Lem, of release `running`, may not write a record of `slug` of form `schema`
    whose task began on `began`; None when it may: it writes each form from `SCHEMA` to
    `NEWEST`."""
    if not SCHEMA <= schema <= NEWEST:
        return Refusal(
            "record-form",
            f"the record of {slug} is of form {schema}, and this Lem writes the forms "
            f"{SCHEMA} to {NEWEST}",
            UPDATE,
        )
    if release.newer(began, running):
        return Refusal(
            "newer-release",
            f"{slug} began on Lem {began}, which is newer than this Lem, {running}",
            UPDATE,
        )
    return None
