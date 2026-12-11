"""#562: actions de terceiros fixadas por SHA; dependabot cobre os ecossistemas."""

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = REPO_ROOT / ".github" / "workflows"
# Reusáveis próprios: referência por branch é a decisão documentada no SECURITY.md.
OWN_ACTIONS = ("juninmd/base-actions",)
SHA_RE = re.compile(r"@[0-9a-f]{40}\b")


def test_nenhuma_action_de_terceiros_com_tag_movel():
    offenders = []
    for path in sorted(WORKFLOWS.glob("*.yml")):
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            m = re.search(r"uses:\s*(\S+)", line)
            if not m:
                continue
            ref = m.group(1)
            if any(ref.startswith(owner + "/") for owner in OWN_ACTIONS):
                continue
            if not SHA_RE.search(ref):
                offenders.append(f"{path.name}:{lineno}: {ref}")
    assert not offenders, "actions sem SHA completo:\n" + "\n".join(offenders)


def test_dependabot_cobre_npm_pip_docker_e_actions():
    # Sem pyyaml: o ambiente mínimo do CI só garante pytest.
    text = (REPO_ROOT / ".github" / "dependabot.yml").read_text(encoding="utf-8")
    assert text.startswith("version: 2") or "\nversion: 2" in text
    for ecosystem in ("npm", "pip", "docker", "github-actions"):
        assert f'package-ecosystem: "{ecosystem}"' in text, f"dependabot sem {ecosystem}"
