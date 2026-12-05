"""Lem holds no code for a card on the Plannotator Board: the card modules are gone, and no part
of the port, its adapter or its fake makes, moves, lists or reads a card, or asks the Inbox for
its switches (the owner's ruling of 2026-12-05, "Lem's board is the monitor")."""

import importlib.util

import pytest

from fakes.plannotator import FakePlannotator
from lem.adapters.plannotator import PlannotatorCli
from lem.ports import plannotator_inbox
from lem.ports.plannotator import Inbox, Plannotator

CARD_MODULES = ("lem.ports.plannotator_cards", "lem.adapters.plannotator_cards")
CARD_CALLS = ("create", "move", "say", "cards", "capabilities")
SWITCH_RECORDS = ("Capabilities", "Switches", "Switch")


@pytest.mark.parametrize("module", CARD_MODULES)
def test_no_card_module_is_left(module: str) -> None:
    assert importlib.util.find_spec(module) is None


@pytest.mark.parametrize(
    "holder", [Plannotator, Inbox, PlannotatorCli, FakePlannotator]
)
def test_no_part_of_the_port_makes_or_reads_a_card(holder: type) -> None:
    assert [call for call in CARD_CALLS if hasattr(holder, call)] == []


def test_the_inbox_has_no_record_of_its_switches() -> None:
    left = [name for name in SWITCH_RECORDS if hasattr(plannotator_inbox, name)]
    assert left == []
