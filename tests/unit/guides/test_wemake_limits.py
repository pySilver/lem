"""wemake's limits of a module: 15 members and 20 imports, the maintaining session's pick.

The owner's ruling of 2026-12-08 took away wemake's own limits of 7 members and 12 imports a
module and kept all its other rules ("The limit of 7 members and of 12 imports for a module goes.
All other rules stay."). It named no new numbers: 15 and 20 are the pick of the maintaining
session, the agent session that maintains Lem, and the comment of `.flake8` gives their ground.
Each case writes one module into a folder of its own and runs the checkout's flake8 on it with the
checkout's .flake8, so the cases read the bound from the one place that sets it. Each module
has an ordinary name: wemake counts no imports in an `__init__.py` that only re-exports, and that
exception stays.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FLAKE8 = Path(sys.executable).parent / "flake8"
# Modules of the standard library, one `import` line each.
MODULES = (
    "abc",
    "argparse",
    "ast",
    "base64",
    "bisect",
    "calendar",
    "codecs",
    "collections",
    "contextlib",
    "copy",
    "csv",
    "dataclasses",
    "datetime",
    "decimal",
    "difflib",
    "enum",
    "fnmatch",
    "fractions",
    "functools",
    "gzip",
    "hashlib",
)
# A name for each function, so that no name breaks another rule of wemake's.
NAMES = (
    "alpha",
    "bravo",
    "charlie",
    "delta",
    "echo",
    "foxtrot",
    "golf",
    "hotel",
    "india",
    "juliett",
    "kilo",
    "lima",
    "mike",
    "november",
    "oscar",
    "papa",
)


def checked(
    folder: Path, members: int, imports: int
) -> subprocess.CompletedProcess[str]:
    """Write `crowded.py` with that many functions and imports, and run wemake over it."""
    folder.mkdir()
    lines = [f"import {module}" for module in MODULES[:imports]]
    for name in NAMES[:members]:
        lines.extend(["", "", f"def {name}() -> str:", f'    return "{name}"'])
    module = folder / "crowded.py"
    module.write_text("\n".join([*lines, ""]), encoding="utf-8")
    return subprocess.run(
        [str(FLAKE8), "--config", str(ROOT / ".flake8"), str(module)],
        cwd=folder,
        capture_output=True,
        text=True,
        check=False,
    )


def test_wemake_lets_a_module_hold_fifteen_members_and_twenty_imports(
    tmp_path: Path,
) -> None:
    ran = checked(tmp_path / "full", members=15, imports=20)
    said = ran.stdout + ran.stderr
    assert "WPS202" not in said, said
    assert "WPS201" not in said, said
    assert ran.returncode == 0, said


def test_wemake_refuses_a_module_of_sixteen_members_or_twenty_one_imports(
    tmp_path: Path,
) -> None:
    members = checked(tmp_path / "members", members=16, imports=1)
    assert members.returncode == 1, members.stdout + members.stderr
    assert "WPS202 Found too many module members: 16 > 15" in members.stdout, (
        members.stdout
    )
    imports = checked(tmp_path / "imports", members=1, imports=21)
    assert imports.returncode == 1, imports.stdout + imports.stderr
    assert "WPS201 Found module with too many imports: 21 > 20" in imports.stdout, (
        imports.stdout
    )
