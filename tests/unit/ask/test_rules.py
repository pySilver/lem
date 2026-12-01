"""Shared card modules, answer modes, defaults, and the browser's outcome loop."""

from importlib.util import find_spec
from typing import TYPE_CHECKING, cast

from lem.app.asking import form
from lem.cli.ask import browser, preferences
from lem.settings.shared import Ask

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from lem.cli.ask.answer import Words
    from lem.cli.ask.browser_http import BrowserServer


def test_card_modules_live_in_the_shared_app_layer() -> None:
    assert find_spec("lem.app.asking") is not None
    for module in (
        "ends",
        "form",
        "keys",
        "overlay_read",
        "receipts",
        "saved",
        "shape",
        "updates",
    ):
        assert find_spec(f"lem.app.asking.{module}") is not None
        assert find_spec(f"lem.board.ask.{module}") is None


def test_tune_optional_text_and_multi_take_their_modes_from_the_spec() -> None:
    card = form.metadata(
        {
            "questions": [
                {
                    "prompt": "How large?",
                    "controls": [{"id": "radius"}],
                    "options": ["Soft"],
                },
                {"prompt": "Any other change?", "mode": "multi", "optional": True},
                {"id": "words", "prompt": "Why?"},
                {
                    "id": "both",
                    "prompt": "What else?",
                    "mode": "multi",
                    "min": 2,
                    "options": ["A", "B"],
                },
            ]
        },
        "P1",
        "S1",
    )
    assert [(one.id, one.mode, one.optional, one.minimum) for one in card.prompts] == [
        ("q1", "tune", False, 0),
        ("q2", "multi", True, 0),
        ("words", "text", False, 0),
        ("both", "multi", False, 2),
    ]
    assert [option.label for option in card.prompts[3].options] == ["A", "B"]


def test_question_defaults_come_from_the_home_settings(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    config = tmp_path / "lem"
    config.mkdir()
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    (config / "settings.toml").write_text(
        '[ask]\nstyle = "minimal"\nreview = true\nsize = 83\n'
        'browser = true\n[ask.status]\nasking = ["blocked", "--sound", "default"]\n'
    )
    pref = preferences.defaults()
    assert isinstance(pref, Ask)
    assert (pref.style, pref.review, pref.size, pref.browser) == (
        "minimal",
        True,
        83,
        True,
    )
    assert pref.status["asking"] == ("blocked", "--sound", "default")


class BrowserStandIn:
    """The browser server loop with no listener."""

    timeout: float = 0
    answer: Words | None = None
    dismissed: float | None = None

    def handle_request(self) -> None:
        self.answer = {"status": "answered", "answers": {"answer": {"text": "[1]"}}}


def test_browser_wait_returns_the_posted_answer_in_the_command_envelope() -> None:
    result = browser.wait(cast("BrowserServer", BrowserStandIn()), float("inf"))
    assert result["outcome"] == "answered"
    assert result["answers"] == {"answer": {"text": "[1]"}}
