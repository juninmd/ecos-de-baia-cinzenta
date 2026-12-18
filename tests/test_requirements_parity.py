"""Every runtime dependency in pyproject.toml must be in the pip-compatible dev list."""

import re
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
NAME_RE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)")


def _names(lines):
    out = set()
    for line in lines:
        line = line.split("#", 1)[0].strip()
        m = NAME_RE.match(line) if line else None
        if m:
            out.add(m.group(1).lower().replace("_", "-"))
    return out


def test_requirements_dev_covers_pyproject_dependencies():
    pyproject = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    runtime = _names(pyproject["project"]["dependencies"])
    dev = _names((REPO_ROOT / "requirements-dev.txt").read_text(encoding="utf-8").splitlines())
    missing = sorted(runtime - dev)
    assert not missing, f"requirements-dev.txt sem dependências do pyproject: {missing}"
