---
worth: later
where: skills/lem/prompts/merge.md
added: 2026-12-03
---
# Semantic diff labels (Plannotator's sem-jiff) for the review and the merge read

A task that moves `src/lem/board/duties/` to a new folder, renames one function at five places and
rewraps a long call shows up in the diff as hundreds of changed lines. The review agents and the
merge agent read all of them as changes, and so does the owner when a merge comes to him. Plannotator's
`@plannotator/sem-jiff` (Apache-2.0, `github.com/plannotator/sem-jiff`, last push 2026-12-02) parses
the old and the new code with tree-sitter and labels each edit as edited, moved, extracted, inlined,
renamed or reformatted, for TypeScript, JavaScript, Python, Go, Rust, Java, C#, PHP, Ruby, Kotlin and
Swift. It is what the "Sem" tab of Plannotator's code review shows. With a Jev key it asks a model
about the changes its rules are unsure of (the project's page claims about $0.0004 for a change of 500
lines; unmeasured here).

What a reader could get wrong: sem-jiff is a JavaScript library (`semanticDiffFile`,
`reviewSummary`), not a command; Lem's app is Python, so any use inside Lem's own steps runs Node.

Options:

- **(a) Nothing in Lem.** The owner's read of a merge uses `plannotator review PR_URL` (step 5 of
  `docs/plans/2026-12-03-lem-on-plannotator.md`), whose Sem tab already shows the labels. Cost: none.
- **(b) The labels as an input of the merge agent and of the visual explainer's merge page.** A small
  Node script writes `reviewSummary` of the task's diff into the task directory; the merge brief and
  the page's risk map put moved, renamed and reformatted files in the safe tier. Cost: Node at the
  landing, a pinned npm package, one more file in the brief.
- **(c) The labels as an input of the review tool's agents too.** As (b), and the review brief
  names the files whose only changes are structural. Cost: as (b), plus a change of the review brief
  that each lens reads.

Recommendation: (a) now, since it comes with step 5 for free; (b) when a measure shows the need.
Unknown that settles the `later`: whether merge reads and reviews of Lem's tasks lose time or miss a
real change inside moved or reformatted code. Lem's task records hold the merge reviews and the
review rounds to count that from.

Surfaced in the maintaining session's discussion of 2026-12-03, on the owner's ask ("Add to backlog
integration with https://plannotator.ai/sem-jiff/").
