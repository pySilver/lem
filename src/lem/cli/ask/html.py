"""A complete question page with its attachments and installed runtime."""

import json
from html import escape
from typing import TYPE_CHECKING

from lem.app.asking.scripts import marker
from lem.cli.ask import attachments, library, pictured
from lem.cli.ask.spec import check
from lem.kernel import paths

if TYPE_CHECKING:
    from pathlib import Path

    from lem.cli.ask.spec import Spec

TITLE_CHARS = 120  # the HTML head's title, as on main
# Lem's look, which every page for the owner carries, and the question page's own style
SHARED = "skills/lem/assets/lem.css"
PALETTE = "skills/lem/assets/lem.js"
OWN = "skills/lem-ask/runtime/ask.css"


def build(spec: Spec, base: Path) -> bytes:
    """Check the spec at the standalone render entry."""
    check(spec)
    return assemble(spec, base)


def assemble(spec: Spec, base: Path) -> bytes:
    """Build the same page for a file, an overlay and the board, with the parts of each
    question's picture shown above its options."""
    attachments.attach(spec, base)
    return frame(pictured.shown(spec)).encode("utf-8")


def frame(spec: Spec) -> str:
    """The document, with the spec in a JSON script that cannot open a tag.

    The page carries Lem's look as every page for the owner does: lem.css, then lem.js, which
    reads agterm's choice of light or dark and marks the palette, then ask.css, which takes its
    colors and its scale from lem.css. All three are inline, since the page is one file that a
    temporary folder, an overlay or the board shows alone, and lem.js is among the scripts the
    marker trusts, so that the board's policy lets it run.
    """
    root = paths.root()
    palette = text_of(root, PALETTE)
    scripts = library.scripts_of(root, spec)
    embedded = "".join(f"<script>{script}</script>" for script in scripts)
    return (
        '<!doctype html><html><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"{marker((palette, *scripts))}<title>{title_of(spec)}</title>"
        f"<style>{text_of(root, SHARED)}</style><script>{palette}</script>"
        f"<style>{text_of(root, OWN)}</style></head>"
        '<body><div id="app"></div><script type="application/json" id="hd-spec">'
        f"{script_json(spec)}</script>{embedded}</body></html>"
    )


def text_of(root: Path, path: str) -> str:
    """A file of the installed app, as text."""
    return (root / path).read_text(encoding="utf-8")


def script_json(spec: Spec) -> str:
    """Escape the tag opener wherever the spec has one."""
    return json.dumps(spec, ensure_ascii=False, allow_nan=False).replace("<", r"\u003c")


def title_of(spec: Spec) -> str:
    """The page title, or the first question when the page has no title."""
    questions = spec.get("questions")
    first = questions[0] if isinstance(questions, list) and questions else spec
    title = spec.get("title") or first.get("prompt") or "Question"
    return escape(str(title)[:TITLE_CHARS])
