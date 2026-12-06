"""Hold the one scale of Lem's look, read from the stylesheets of every page for the owner (the
board's views, tight like Linear, criteria 1, 2, 3 and 8): five text sizes in all, the 13 px body
and the 14 px body of a phone among them, and the 16 px of a field, and no size under 11 px but the
one exception named here by its selector; one line width, 1 px, but for the actor's bar and the focus ring, each named here by its selector; padding, margins and gaps in
steps of 4 px; three corners, the pill among them; and the six hues at their values. Beside them,
the merge sheet's scrolling body on a phone ends in 8 px of padding or more. Under the mark of the
agterm theme every color comes from the theme's variables (task board-follows-agterm-theme,
criteria 1 and 2), and no contrast rule holds for it (criterion 4).

A size is each `font-size` and the size of each `font`, also inside a media query, with every
`var()` read as each value its custom property takes. A device's inset (`env()`) is no value of
Lem's: in `max(A, env(...))` and `calc(A + env(...))` the term A is checked. A corner of 0 is no
corner, and the rules of an animation (`@keyframes`) are no look.
"""

import re
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[4]
LEM = "skills/lem/assets/lem.css"
BOARD = "skills/lem/assets/board.css"
HANDOVER = "skills/lem/assets/handover.html"
# Every page for the owner: the shared look, the board's sheet (the `head` macro of
# src/lem/board/templates/assets.html loads lem.css and board.css on every board page), and the
# hand-over page. The hand-over page links lem.css and has no style of its own.
SHEETS = (LEM, BOARD, HANDOVER)
# The custom properties each sheet reads: its own, and those of the sheets its page loads before
# it.
READS = {
    LEM: (LEM,),
    BOARD: (LEM, BOARD),
    HANDOVER: (LEM, HANDOVER),
}
PHONE = "(max-width: 700px)"
BODY, PHONE_BODY, FIELD = 13.0, 14.0, 16.0
MOST_SIZES = 5
SMALLEST = 11.0
# The one size outside the five, by its sheet and selector: the number of a count on a rail icon
# is 10 px, as the owner asked it "in smaller type" than the 11 px of every other count (task
# board-quirks-copy-mark-and-spacing, criterion 6). Any other size under 11 px fails.
SMALLER = {(BOARD, ".rbtn em"): 10.0}
LINE = 1.0
STEP = 4
MOST_CORNERS = 3
PILL = 999.0
# The marks that are no line, each by its sheet and selector, with its widths: the actor's bar,
# which says who acts (3 px), and the ring of the keyboard's focus (2 px), which on the board is also
# the ring of the mark the keys move over the cards and rows (cursor.js).
BAR, RING = 3.0, 2.0
BOARD_BARS = (
    ".notice",
    ".tc",
    ".verdict",
    ".dec",
    ".ws-item.a-you",
    ".app .wrow",
    ".approve",
    ".confirm",
    ".app .sr",
)
BOARD_RINGS = (
    ".bl-item.cur",
    ".app .tc:has(.tc-link:focus-visible)",
    ".app .tc[data-js-cur]",
    ".app .bl-item[data-js-cur]",
    ".cl-stage:focus-visible",
)
BOARD_BOTH = (
    ".app .tc.sel[data-js-cur]",
    ".app .wrow[data-js-cur]",
    ".app .wstack[data-js-cur] > summary",
    ".app .sr[data-js-cur]",
)
NOT_LINES = {
    (LEM, ".doc .box.you"): {BAR},
    (LEM, ":focus-visible"): {RING},
    **{(BOARD, selector): {BAR} for selector in BOARD_BARS},
    **{(BOARD, selector): {RING} for selector in BOARD_RINGS},
    **{(BOARD, selector): {BAR, RING} for selector in BOARD_BOTH},
}
# The six hues of Lem's palette, the same in light and in dark (criterion 8), and the slot of
# agterm's theme that gives each under the mark of the agterm theme.
HUES = {
    "--lead": "#33a6a0",
    "--lem": "#9a5d9e",
    "--you": "#b4902e",
    "--bad": "#ae4022",
    "--gate": "#3d73b6",
    "--ok": "#629742",
}
SLOTS = {"--lead": 6, "--lem": 5, "--you": 3, "--bad": 1, "--gate": 4, "--ok": 2}
LEMS = (":root", ':root[data-palette="light"]', ':root[data-palette="dark"]')
AGTERM = ':root[data-theme="agterm"]'
# The share of the theme's foreground in its background, of each surface, line and quieter text.
MIXES = {
    "--card": "4.5%",
    "--card-hi": "8%",
    "--line": "11%",
    "--line-strong": "22%",
    "--dim": "64%",
    "--faint": "58%",
    "--quiet": "36%",
}
HEX = re.compile(r"#[0-9a-f]{6}")

COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)
STYLE = re.compile(r"<style[^>]*>(.*?)</style>", re.DOTALL)
INLINE = re.compile(r'\sstyle="([^"]*)"')
VAR = re.compile(r"var\((--[\w-]+)\s*(?:,\s*([^()]*))?\)")
CALL = re.compile(r"[a-z-]+\([^()]*\)")
ENV = re.compile(r"env\([^()]*\)")
LENGTH = re.compile(r"(-?\d*\.?\d+)(px|em|rem|%|vh|vw|ch)?(?![\w.%])")
SPACING = re.compile(r"^(padding|margin)(-[a-z]+)*$|^(row-|column-)?gap$")
CORNER = re.compile(r"^border(-[a-z]+)*-radius$")
EDGE = re.compile(
    r"^(border|outline)(-(top|right|bottom|left|block|inline)(-(start|end))?)?(-width)?$"
)


class Rule(NamedTuple):
    """One declaration of a sheet: the media query it stands in ("" for none), its selector, its
    property and its value."""

    sheet: str
    media: str
    selector: str
    prop: str
    value: str


def style_of(sheet: str) -> str:
    text = (ROOT / sheet).read_text(encoding="utf-8")
    if sheet.endswith(".html"):
        blocks = STYLE.findall(text)
        blocks += [f"[style] {{ {inline} }}" for inline in INLINE.findall(text)]
        text = "\n".join(blocks)
    return COMMENT.sub("", text)


def rules_of(sheet: str) -> list[Rule]:
    """Each declaration of `sheet`, outside the rules of an animation."""
    found: list[Rule] = []
    opened: list[str] = []
    text = ""
    for char in style_of(sheet):
        if char == "{":
            opened.append(" ".join(text.split()))
            text = ""
        elif char == "}":
            preludes = opened.copy()
            opened.pop()
            if not any(prelude.startswith("@keyframes") for prelude in preludes):
                found += declarations(sheet, preludes, text)
            text = ""
        else:
            text += char
    return found


def declarations(sheet: str, preludes: list[str], text: str) -> list[Rule]:
    media = " and ".join(
        prelude.removeprefix("@media").strip()
        for prelude in preludes[:-1]
        if prelude.startswith("@media")
    )
    selector = preludes[-1]
    found = []
    for line in text.split(";"):
        prop, colon, value = line.partition(":")
        if colon and prop.strip():
            value = value.replace("!important", "").strip()
            found.append(Rule(sheet, media, selector, prop.strip(), value))
    return found


def definitions(sheet: str) -> dict[str, dict[str, set[str]]]:
    """Each custom property `sheet` reads, with the values it takes under each media query."""
    found: dict[str, dict[str, set[str]]] = {}
    for source in READS[sheet]:
        for rule in rules_of(source):
            if rule.prop.startswith("--"):
                found.setdefault(rule.prop, {}).setdefault(rule.media, set()).add(
                    rule.value
                )
    return found


def resolved(
    value: str, known: dict[str, dict[str, set[str]]], media: str | None = None
) -> set[str]:
    """`value` with each `var()` read: as every value it takes when `media` is None, or as it is
    under `media` ("" for no media query)."""
    found = VAR.search(value)
    if not found:
        return {value}
    name, fallback = found.groups()
    under = known.get(name, {})
    if media is None:
        options = set().union(*under.values()) if under else set()
    else:
        options = under.get(media) or under.get("", set())
    if not options and fallback is not None:
        options = {fallback}
    assert options, f"{name} is read in {value!r} and set nowhere"
    return set().union(
        *(
            resolved(
                value[: found.start()] + option + value[found.end() :], known, media
            )
            for option in options
        )
    )


def size_of(rule: Rule) -> str | None:
    """The text size a declaration sets, or None."""
    if rule.prop == "font-size":
        return rule.value
    if rule.prop != "font":
        return None
    for token in rule.value.replace("/", " / ").split():
        length = LENGTH.fullmatch(token)
        if (length and length.group(2)) or token.startswith("var("):
            return token
    return None


def pixels(value: str) -> float:
    found = LENGTH.fullmatch(value.strip())
    assert found, f"{value!r} is no length"
    number, unit = found.groups()
    assert unit == "px" or float(number) == 0, f"{value!r} is not in px"
    return float(number)


def sized(sheet: str, media: str | None = None) -> set[tuple[str, float]]:
    """Each selector of `sheet` with each text size it sets, as read under `media`."""
    known = definitions(sheet)
    found: set[tuple[str, float]] = set()
    for rule in rules_of(sheet):
        size = size_of(rule)
        if size is None or size == "inherit":
            continue
        if media is not None and rule.media not in {"", media}:
            continue
        found |= {
            (rule.selector, pixels(value)) for value in resolved(size, known, media)
        }
    return found


def sizes_of(
    sheet: str, media: str | None = None, selector: str | None = None
) -> set[float]:
    """The text sizes of `sheet`, or of its rules for `selector`, as read under `media`."""
    return {
        size
        for found, size in sized(sheet, media)
        if selector is None or found == selector
    }


def plain(value: str) -> str:
    """`value` without its calls (a color, a `var()`, a device's inset), as it would draw a line."""
    while CALL.search(value):
        value = CALL.sub(" ", value)
    return value


def line_widths(rule: Rule) -> list[float]:
    """The width of each line a declaration draws: a border, an outline, or a box shadow with no
    blur (a ring, or a bar inside the box)."""
    if EDGE.match(rule.prop):
        return [
            pixels(token)
            for token in plain(rule.value).split()
            if LENGTH.fullmatch(token)
        ]
    if rule.prop != "box-shadow":
        return []
    widths = []
    for part in plain(rule.value).split(","):
        lengths = [pixels(token) for token in part.split() if LENGTH.fullmatch(token)]
        blur = lengths[2] if len(lengths) > 2 else 0
        if lengths and not blur and any(lengths):
            widths.append(max(abs(length) for length in lengths))
    return widths


def terms_of(rule: Rule, known: dict[str, dict[str, set[str]]]) -> list[str]:
    """Each length a spacing or a corner sets, a device's inset left out."""
    found = []
    for value in resolved(rule.value, known):
        found += [match.group(0) for match in LENGTH.finditer(ENV.sub(" ", value))]
    return found


def test_every_page_for_the_owner_uses_five_text_sizes_and_the_13_px_body() -> None:
    sizes = {
        size
        for sheet in SHEETS
        for selector, size in sized(sheet)
        if SMALLER.get((sheet, selector)) != size
    }
    assert len(sizes) <= MOST_SIZES, sorted(sizes)
    assert min(sizes) >= SMALLEST, sorted(sizes)
    assert {BODY, PHONE_BODY, FIELD} <= sizes, sorted(sizes)
    assert max(sizes) <= FIELD, sorted(sizes)
    assert sizes_of(LEM, "", "body") == {BODY}
    assert sizes_of(LEM, PHONE, "body") == {PHONE_BODY}


def test_the_one_size_under_11_px_is_the_count_on_a_rail_icon() -> None:
    for (sheet, selector), size in SMALLER.items():
        assert size < SMALLEST
        assert sizes_of(sheet, selector=selector) == {size}, (sheet, selector)


def test_a_field_the_owner_types_into_on_a_phone_is_16_px() -> None:
    assert resolved("var(--text-field)", definitions(LEM), PHONE) == {"16px"}


def test_every_line_is_1_px_but_the_actors_bar_and_the_focus_ring() -> None:
    wrong = []
    for sheet in SHEETS:
        for rule in rules_of(sheet):
            allowed = NOT_LINES.get((sheet, rule.selector), set())
            wrong += [
                (sheet, rule.selector, rule.prop, rule.value)
                for width in line_widths(rule)
                if width not in {0, LINE} | allowed
            ]
    assert not wrong, wrong


def test_the_marks_that_are_no_line_are_there() -> None:
    for (sheet, selector), allowed in NOT_LINES.items():
        widths = {
            found
            for rule in rules_of(sheet)
            if rule.selector == selector
            for found in line_widths(rule)
        }
        assert allowed <= widths, (sheet, selector)


def test_every_padding_margin_and_gap_is_a_step_of_4_px() -> None:
    wrong = []
    for sheet in SHEETS:
        known = definitions(sheet)
        for rule in rules_of(sheet):
            if SPACING.match(rule.prop):
                wrong += [
                    (sheet, rule.selector, rule.prop, rule.value)
                    for term in terms_of(rule, known)
                    if pixels(term) % STEP
                ]
    assert not wrong, wrong


def test_corners_take_three_radii_the_pill_among_them() -> None:
    corners: dict[float, list[str]] = {}
    for sheet in SHEETS:
        known = definitions(sheet)
        for rule in rules_of(sheet):
            if CORNER.match(rule.prop):
                for term in terms_of(rule, known):
                    if pixels(term):
                        corners.setdefault(pixels(term), []).append(
                            f"{sheet} {rule.selector}"
                        )
    assert len(corners) <= MOST_CORNERS, corners
    assert PILL in corners, corners


def set_by(sheet: str, selector: str) -> dict[str, str]:
    """The custom properties the rule of `selector` in `sheet` sets, outside any media query."""
    return {
        rule.prop: rule.value
        for rule in rules_of(sheet)
        if rule.selector == selector and not rule.media and rule.prop.startswith("--")
    }


def test_the_six_hues_are_lems_own_and_the_agterm_themes_by_slot() -> None:
    """Lem's root sets each hue once for both of its palettes; only the rule of the agterm theme
    sets it again, from the theme's slot, with Lem's own hue where the theme has no slot."""
    for hue, value in HUES.items():
        setting = [
            (sheet, rule.selector, rule.value)
            for sheet in SHEETS
            for rule in rules_of(sheet)
            if rule.prop == hue
        ]
        assert setting == [
            (LEM, ":root", value),
            (LEM, AGTERM, f"var(--agterm-color-{SLOTS[hue]}, {value})"),
        ], hue


def test_every_color_comes_from_the_agterm_theme_under_its_mark() -> None:
    theme = set_by(LEM, AGTERM)
    assert theme["--bg"] == "var(--agterm-background)"
    assert theme["--fg"] == "var(--agterm-foreground)"
    for token, share in MIXES.items():
        assert theme[token] == f"color-mix(in srgb, var(--fg) {share}, var(--bg))", (
            token
        )
    assert theme["--accent"] == "var(--you)"
    colors = {
        token
        for selector in LEMS
        for token, value in set_by(LEM, selector).items()
        if HEX.fullmatch(value)
    }
    assert colors
    assert colors <= set(theme), sorted(colors - set(theme))
    assert not [
        value
        for value in theme.values()
        if HEX.search(value) and "var(--agterm-color-" not in value
    ]


def test_the_number_on_a_fill_of_the_owners_hue_takes_the_ink_of_the_palette() -> None:
    """Lem's dark ink in its own palettes, the theme's background in agterm's: no fill of --you
    carries a fixed color of text."""
    assert set_by(LEM, ":root")["--on-you"] == "#1d1a12"
    assert set_by(LEM, AGTERM)["--on-you"] == "var(--bg)"
    fills = {
        (sheet, rule.selector)
        for sheet in SHEETS
        for rule in rules_of(sheet)
        if rule.prop.startswith("background") and rule.value == "var(--you)"
    }
    inks = [
        (sheet, rule.selector, rule.value)
        for sheet in SHEETS
        for rule in rules_of(sheet)
        if rule.prop == "color" and (sheet, rule.selector) in fills
    ]
    assert inks
    assert {value for _, _, value in inks} == {"var(--on-you)"}, inks
