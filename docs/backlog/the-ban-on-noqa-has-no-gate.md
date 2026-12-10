---
worth: no
where: .flake8
added: 2026-12-09
---
# The ban on noqa has no gate

`AGENTS.md` says that the gates hold the style with no `noqa`, and the comment of the ruff rules in
`pyproject.toml` says that no line carries one. No gate holds that ban: wemake allows 10 `noqa`
comments a module by default (`max-noqa-comments`, which `.flake8` does not set, and whose least
value is 1), and ruff refuses
only a bare `noqa`. A line in `src/lem` with `# noqa: E501` passes ruff and wemake (a probe of
2026-12-08), so the gates level stays green over a new suppression, and only the review of the
diff finds it. No line of `src/lem` carries a `noqa` today.

Seen outside the change by task wemake-module-limits-raised (2026-12-08).

Decided against: the review finds each lowered bar in the diff by design, and no line carries one today
