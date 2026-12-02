"""Fields the question page reads before it draws a spec."""

from difflib import get_close_matches
from typing import Literal

import msgspec

NO_NEARBY: frozenset[str] = frozenset()


class Page(
    msgspec.Struct,
    frozen=True,
    kw_only=True,
    rename="camel",
    forbid_unknown_fields=True,
):
    """Fields of the whole page."""

    title: str = ""
    subtitle: str = ""
    source: str = ""
    context: object = None
    width: Literal["narrow"] | None = None
    submit_label: str = "Send"
    chat: bool = True
    script: str = ""
    style: Literal["refined", "minimal", "bold", "terminal"] = "refined"
    review: Literal["auto", "always", "never"] | bool = "auto"
    size: str | int = "auto"
    questions: list[dict[str, object]] | None = None


class Question(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """Fields of one question; the parts of its picture after the owner's yes: what was agreed
    (`agreed`), the case in one line for each step (`case`) and its `mermaid` source (`chart`);
    and what waits for its answer: why the task cannot go on (`stopped`), the work that waits
    while the rest goes on (`holds`), and what the choice affects (`stakes`); and exactly one of
    how a later "no" undoes the next step (`undo`) and what it destroys while the build runs
    (`irreversible`)."""

    id: str | None = None
    header: str = ""
    prompt: str = ""
    hint: str = ""
    context: object = None
    body: object = None
    recommendation: str = ""
    mode: Literal["single", "multi", "text", "tune"] | msgspec.UnsetType = msgspec.UNSET
    min: int = 0
    max: int | None = None
    layout: Literal["list", "grid", "compare", "inline"] | msgspec.UnsetType = (
        msgspec.UNSET
    )
    columns: int | msgspec.UnsetType = msgspec.UNSET
    expanded: bool = False
    optional: bool = False
    text: bool | dict[str, object] = True
    toggle: bool = True
    options: list[str | dict[str, object]] | None = None
    controls: list[dict[str, object]] | None = None
    preview: object = None
    baseline: str | bool = False
    agreed: str = ""
    case: list[str] = msgspec.field(default_factory=list)
    chart: str = ""
    stopped: str = ""
    holds: list[str] = msgspec.field(default_factory=list)
    stakes: str = ""
    undo: str = ""
    irreversible: str = ""


class Option(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """Fields of an option or a tune preset."""

    id: str | None = None
    label: str = ""
    subtitle: str = ""
    recommended: bool | str = False
    badge: str = ""
    tags: list[str] = msgspec.field(default_factory=list)
    pros: list[str] = msgspec.field(default_factory=list)
    cons: list[str] = msgspec.field(default_factory=list)
    detail: object = None
    preview: object = None
    default: bool = False
    selected: bool = False
    preset: dict[str, object] | None = msgspec.field(name="values", default=None)


class Control(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """Fields of a tune control."""

    id: str = ""
    label: str = ""
    type: Literal["range", "hue", "color", "select", "toggle"] = "range"
    min: int | float | None = None
    max: int | float | None = None
    step: int | float | None = None
    initial: object = msgspec.field(name="value", default=None)
    unit: str = ""
    options: list[str | int | float] | None = None
    on: object = None
    off: object = None


def converted[Shape: msgspec.Struct](
    wires: dict[str, object],
    shape: type[Shape],
    *,
    nearby: frozenset[str] = NO_NEARBY,
) -> Shape:
    """Check the fields and suggest a known name for a misspelled one."""
    known = {field.encode_name for field in msgspec.structs.fields(shape)}
    unknown = sorted(wires.keys() - known)
    if unknown:
        key = unknown[0]
        near = get_close_matches(key, sorted(known | nearby), n=1)
        hint = f"; did you mean {near[0]!r}?" if near else ""
        raise ValueError(f"unknown field {key!r}{hint}")
    return msgspec.convert(wires, shape)
