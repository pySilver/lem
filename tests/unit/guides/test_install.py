"""The groups of tools of the install guide, which `test_rulings_held.py` reads."""

import re


def tool_groups(guide: str) -> dict[str, str]:
    """The tool lists under What you need, by heading."""
    needs = guide.split("## What you need\n", 1)[1]
    tools = needs.split("\n## ", 1)[0]
    groups = re.split(r"^### (.+)\n", tools, flags=re.MULTILINE)
    assert groups[1::2] == ["Required", "Recommended", "Optional"]
    return dict(zip(groups[1::2], groups[2::2], strict=True))
