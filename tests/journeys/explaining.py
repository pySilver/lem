"""The builder of a pull request's explainer page in a journey: what `lem land explainer SLUG`
names it, its three drafts written where the command says (a page, its Markdown version and a
small PNG picture of it), each with the lines Lem gives the page copied in, as `--made` keeps no
page that leaves out a decision taken for the owner (`app/landing/explainer_held.py`), and the
words of the `--made` command that keeps them (`app/landing/explainer_round.py`)."""

import html
import io
import shlex
from pathlib import Path
from typing import TYPE_CHECKING, Any

from PIL import Image

if TYPE_CHECKING:
    from collections.abc import Callable

PAGE = (
    "<!DOCTYPE html>\n<html><body><main>The change of the README</main></body></html>\n"
)
MARKDOWN = "# The change of the README\n\nOne word.\n"


def png() -> bytes:
    """A small PNG picture, as `take-screenshot` writes one."""
    kept = io.BytesIO()
    Image.new("RGB", (8, 4), "white").save(kept, "PNG")
    return kept.getvalue()


def drafted(envelope: dict[str, Any]) -> tuple[str, ...]:
    """Write the drafts that `envelope`, the output of `lem land explainer SLUG`, names, and
    give the words of its `--made` command after the slug."""
    assert envelope["next"]["do"] == "spawn", envelope
    found = envelope["result"]
    given = found.get("lines")
    lines = Path(given).read_text(encoding="utf-8") if given else ""
    page = PAGE.replace("</main>", f"<pre>{html.escape(lines)}</pre></main>")
    Path(found["draft"]).parent.mkdir(parents=True, exist_ok=True)
    Path(found["draft"]).write_text(page, encoding="utf-8")
    Path(found["markdown"]).write_text(f"{MARKDOWN}\n{lines}", encoding="utf-8")
    Path(found["picture"]).write_bytes(png())
    words = shlex.split(envelope["next"]["command"])
    assert words[:3] == ["lem", "land", "explainer"], words
    return tuple(words[4:])


def explained(run: Callable[..., dict[str, Any]], slug: str) -> dict[str, Any]:
    """The step `explainer` of the task `slug` whole, with `run` running `lem ARGV`: the
    builder `lem land explainer` names writes its drafts, and the `--made` command keeps them."""
    told = run("land", "explainer", slug)
    return run("land", "explainer", slug, *drafted(told))


def before_proposal(run: Callable[..., dict[str, Any]], slug: str) -> None:
    """The step `explainer` of the task `slug` when `lem land next` names it, as before a
    proposal; nothing when `lem land next` names none (a refusal), which the proposal says."""
    told = run("land", "next", slug)
    if told.get("result", {}).get("step") == "explainer":
        explained(run, slug)
