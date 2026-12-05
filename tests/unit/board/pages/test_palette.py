"""Which palette `skills/lem/assets/lem.js` marks a page with: the agterm theme wherever agterm gave
the page its variables, a page by its address and a file page alike, light or dark by Lem's own rule
on the theme's background; Lem's own palette by agterm's scheme or by the system's setting
elsewhere (task board-follows-agterm-theme, criteria 1, 3, 5 and 7, decisions 1 and 2).

`palette.mjs` runs the script under Node with a stand-in for the root's computed style and the
system's setting, and prints the root's marks after each step. The themes' values are those of
agterm's theme files (`Contents/Resources/ghostty/themes/Nord`, `Catppuccin Latte` and `Hot Dog
Stand` of agterm 0.44.1, read on 2026-12-05).
"""

import json
import subprocess
from pathlib import Path
from typing import TypedDict

HARNESS = Path(__file__).with_name("palette.mjs")
SCRIPT = HARNESS.parents[4] / "skills/lem/assets/lem.js"
NORD = {"--agterm-background": "#2e3440", "--agterm-foreground": "#d8dee9"}
LATTE = {"--agterm-background": "#eff1f5", "--agterm-foreground": "#4c4f69"}
# Hot Dog Stand as agterm writes it for a file page: dark by agterm's rule (Rec. 601 luminance
# under 0.5), light by Lem's (WCAG luminance 0.20, above 0.18)
HOT_DOG_STAND = {
    "color-scheme": "dark",
    "--agterm-background": "#ea3323",
    "--agterm-foreground": "#ffffff",
}
AGTERM_DARK = {"theme": "agterm", "palette": "dark"}
AGTERM_LIGHT = {"theme": "agterm", "palette": "light"}


class Ran(TypedDict):
    seen: list[dict[str, str]]
    watches: int


def ran(scenario: dict[str, object]) -> Ran:
    printed = subprocess.check_output(
        ["node", str(HARNESS), str(SCRIPT), json.dumps(scenario)], text=True
    )
    return json.loads(printed)


def test_a_dark_theme_of_agterm_gives_the_theme_and_no_watch() -> None:
    found = ran({"style": NORD, "system": "light", "then": [{"system": "dark"}]})
    assert found["seen"] == [AGTERM_DARK, AGTERM_DARK]
    assert found["watches"] == 0


def test_a_light_theme_of_agterm_gives_the_light_palette_and_its_day_logo() -> None:
    found = ran({"style": LATTE, "system": "dark"})
    assert found["seen"] == [AGTERM_LIGHT]


def test_a_file_page_takes_the_theme_and_lems_rule_for_light_or_dark() -> None:
    """agterm's scheme of a file page comes beside its variables: the variables win, and the
    background's lightness by Lem's rule says light where agterm's says dark."""
    found = ran({"style": HOT_DOG_STAND, "system": "dark"})
    assert found["seen"] == [AGTERM_LIGHT]


def test_variables_that_come_after_the_script_take_the_theme_at_the_load() -> None:
    found = ran(
        {
            "style": {},
            "system": "light",
            "then": [{"style": NORD}, {"event": "DOMContentLoaded"}],
        }
    )
    assert found["seen"] == [{"palette": "light"}, {"palette": "light"}, AGTERM_DARK]


def test_a_page_with_agterms_scheme_and_no_variables_takes_lems_palette_of_it() -> None:
    found = ran({"style": {"color-scheme": "light"}, "system": "dark"})
    assert found["seen"] == [{"palette": "light"}]


def test_outside_agterm_lems_palette_follows_the_system_with_no_theme() -> None:
    """Criterion 5 keeps today's behavior: this case passes before the change as well."""
    found = ran(
        {
            "style": {},
            "system": "dark",
            "then": [{"system": "light"}, {"event": "DOMContentLoaded"}],
        }
    )
    assert found["seen"] == [
        {"palette": "dark"},
        {"palette": "light"},
        {"palette": "light"},
    ]
    assert found["watches"] == 1
