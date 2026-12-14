"""Each command Lem gives an agent fits the command tree of this checkout."""

from unit.cli import parsing, reading


def test_each_command_in_the_skills_and_agent_definitions_parses() -> None:
    problems = []
    for pattern in ("skills/**/*.md", "agents/*.md"):
        for path in sorted(reading.ROOT.glob(pattern)):
            for line in reading.lines_in(path):
                errors = reading.verdict(line, parsing.TREE)
                if (
                    not errors
                    and parsing.complete(line)
                    and (error := parsing.clicks_word(line))
                ):
                    errors.append(error)
                problems.extend(
                    f"{line.path}:{line.number}: {error}" for error in errors
                )
    assert not problems, "\n".join(problems)
