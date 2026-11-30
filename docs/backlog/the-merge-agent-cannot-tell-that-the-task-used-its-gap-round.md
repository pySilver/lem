---
worth: later
where: src/lem/app/landing/merge_facts.py:Facts
added: 2026-11-30
---
# The merge agent cannot tell that the task used its gap round

The "Gap" bullet of `skills/lem/prompts/merge.md` says: "When the task had its gap round already, a
gap you name calls the owner, so write the review for him as for any call." `Facts` gives `green`,
`careful`, `land`, `land_careful`, `owner_merges`, `relands` and the rest, and no gap round;
`relands` does not count it. So the fresh merge agent after the gap's builder cannot know that a
second gap is the owner's. It writes the gap form, `Verdict: call.` and a `Gap:` line for a builder.
`merge_gap.due` makes that the owner's wait, so nothing merges wrong, but the owner's "Read the
merge review" shows a review written for a builder. The fix: a fact in the brief that says the task
used its gap round.

Found by review 2 of the task merge-agent-merges-careful-change, finding 3.
