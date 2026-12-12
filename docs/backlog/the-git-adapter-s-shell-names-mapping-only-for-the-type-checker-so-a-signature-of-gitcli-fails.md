---
worth: no
where: src/lem/adapters/git_cli_shell.py:Shell
added: 2026-12-11
---
# The git adapter's Shell names Mapping only for the type checker, so a signature of GitCli fails

In `src/lem/adapters/git_cli_shell.py`, the frozen dataclass `Shell` annotates its field `environ`
as `Mapping[str, str]`, and `Mapping` is imported only under `TYPE_CHECKING`. So
`inspect.signature(GitCli)` and `unittest.mock.Mock(spec=GitCli)` fail at run time with
`NameError: name 'Mapping' is not defined`; a builder of the task suite-owners-files met it when it
tried a mock of `GitCli` with a spec, and used a stub of its own instead. Lem itself never reads
the signature.

Decided against: only a test or a reader of the code meets it.
