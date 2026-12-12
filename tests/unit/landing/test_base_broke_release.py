"""A landing that started on Lem 0.4.29 goes on with the release that names a test the base
broke (criterion 9 of `docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`,
task 1, and `AGENTS.md`, "A change of the form of a record takes two releases"): the record of
a polish pass that Lem 0.4.29 wrote reads, with no test named, and a record the new code writes
with a named test holds each key of that form, which Lem 0.4.29 reads as it wrote them."""

import msgspec

from fakes.records import MOMENT
from lem.records.landing.record import Landing
from lem.records.landing.start import Polished
from unit.landing.broke import REFERENCE, SEATS, entry
from unit.landing.releases import LandingOf0429

POLISHING = Polished(before=REFERENCE, at=MOMENT)


def test_a_polish_pass_lem_0_4_29_wrote_reads_with_no_test_named() -> None:
    written = msgspec.json.encode(LandingOf0429(polished=POLISHING))
    read = msgspec.json.decode(written, type=Landing)
    assert read.polished == POLISHING
    assert read.base_broken == ()


def test_a_record_with_a_named_test_holds_each_key_of_lem_0_4_29() -> None:
    old = LandingOf0429(polished=POLISHING)
    written = msgspec.json.encode(
        Landing(polished=POLISHING, base_broken=(entry(1, SEATS),))
    )
    assert msgspec.json.decode(written, type=LandingOf0429) == old
    keys = msgspec.json.decode(written)
    kept = msgspec.json.decode(msgspec.json.encode(old))
    assert {key: keys[key] for key in kept} == kept
