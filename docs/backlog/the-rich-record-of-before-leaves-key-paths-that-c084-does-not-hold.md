---
worth: no
where: tests/unit/store/test_release_pair.py:row_c084_a_rich_record_of_before_reads_and_a_write_keeps_each_key_path
added: 2026-12-12
---
# The rich record of BEFORE leaves key paths that C084 does not hold

The rich record of `BEFORE`, `tests/unit/store/records/before-rich.json`, holds no value (a null,
an empty list or an empty object) for 124 of the 1,191 key paths of `before-shape.json` at 0.4.29,
by a probe of the plan talk's defender of task release-level-after-the-new-suite (2026-12-12); at
0.4.30 it also holds none for `landing.proposed.details`, which that tag's `encode` leaves out,
since its `Frozen` sets `omit_defaults=True`. C084 checks that a write keeps each key path the
record holds, so a write of this release that drops one of those 125 keys from a record passes it.
`move_before.py` carries the records from tag to tag and makes them no richer. A fill of those
paths from the tag's types (a value for each atom, one member of each tagged union) closes it.

Decided against: no record loses a key today, and a key removed from the record types already fails C085; only a future write that drops a declared key with no value in the record meets it.
