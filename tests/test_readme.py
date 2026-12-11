"""#570: README sem links quebrados, placeholders ou comandos inexistentes."""

import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
README = REPO_ROOT / "README.md"

PNPM_BUILTIN = {"add", "audit", "dlx", "exec", "install", "link", "publish", "remove", "run", "store", "update"}


def _readme() -> str:
    return README.read_text(encoding="utf-8")


def test_readme_sem_placeholder_nem_usuario_exemplo():
    text = _readme()
    assert "seu-usuario" not in text
    assert "placeholder" not in text.lower()


def test_readme_links_e_imagens_locais_existem():
    text = _readme()
    targets = re.findall(r"!?\[[^\]]*\]\(([^)\s]+)\)", text)
    targets += re.findall(r'<img[^>]+src="([^"]+)"', text)
    locais = []
    for target in targets:
        if target.startswith(("http://", "https://", "#", "mailto:", "data:")):
            continue
        path = target.split("#", 1)[0].split("?", 1)[0]
        if path:
            locais.append(path)
    assert locais, "README sem nenhum link/imagem local para validar"
    for path in locais:
        resolved = (REPO_ROOT / path.lstrip("/"))
        assert resolved.exists(), f"link/imagem local quebrado no README: {path}"


def test_readme_comandos_pnpm_existem():
    text = _readme()
    scripts = json.loads((REPO_ROOT / "package.json").read_text(encoding="utf-8"))["scripts"]
    comandos = re.findall(r"\bpnpm\s+([a-z][a-z0-9:.-]*)", text)
    assert comandos, "README sem comandos pnpm para validar"
    for comando in comandos:
        assert comando in PNPM_BUILTIN or comando in scripts, (
            f"README cita `pnpm {comando}`, que não existe nos scripts do package.json"
        )


def test_readme_documenta_licenca():
    # O arquivo LICENSE em si é o escopo do #571; aqui só a menção consistente.
    assert "LICENSE" in _readme()
