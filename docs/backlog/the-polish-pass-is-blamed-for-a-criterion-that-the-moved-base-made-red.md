---
worth: later
where: src/lem/app/landing/polish_done.py:run_of
added: 2026-12-06
---
# The polish pass is blamed for a criterion that the moved base made red

In the landing of `agent-texts-hold-their-word-count` on 2026-12-06, the base step rebased the branch onto `main`, which brought words that other tasks had added to five counted texts (`skills/lem/stages/land.md` at 13,229 words against its limit of 12,954). The criterion 4 test, `tests/unit/texts/test_word_counts.py`, was red on the rebased tip before the polish pass began. The pass made one commit, `8dabf4bda`, which changed the wording of rule 10 of `agents/lem-builder.md` and no word count. `lem land polish agent-texts-hold-their-word-count --done` ran the tests of the criteria because the pass committed, only at the tip, and refused `criteria` with the fix "a builder finds the commit of the pass that broke it and takes it out, and this step runs again". No commit of the pass broke it: the red was there at the tip the pass started at. `run_of` never runs the criteria at that start tip, so a red that the moved base brought reads as the pass's. The lead took the correct commit out of the branch so that `--done` passed with no commit, and the repair of the failed check put it back by a cherry-pick (decision 6 of that task). It reaches each landing whose criterion test reads files that other tasks change.
