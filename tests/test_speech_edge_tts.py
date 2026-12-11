"""#573: edge-tts declarado e falha de importação não vira episódio mudo."""

import tomllib
from pathlib import Path

import pytest

from scripts.daily_telegram import speech

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_edge_tts_declarado_nas_dependencias():
    pyproject = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    deps = pyproject["project"]["dependencies"]
    assert any(d.startswith("edge-tts") for d in deps), "pyproject.toml sem edge-tts"
    dev = (REPO_ROOT / "requirements-dev.txt").read_text(encoding="utf-8")
    assert "edge-tts" in dev
    ci = (REPO_ROOT / "requirements-ci.txt").read_text(encoding="utf-8")
    assert "edge-tts==" in ci, "requirements-ci.txt deve fixar edge-tts (#558)"


def test_modulo_ausente_falha_alto_com_dica_de_instalacao(tmp_path, monkeypatch):
    async def _sem_modulo(*args, **kwargs):
        raise ModuleNotFoundError("No module named 'edge_tts'")

    monkeypatch.setattr(speech, "_sintetizar", _sem_modulo)
    with pytest.raises(RuntimeError, match="Instale edge-tts"):
        speech.say("olá", None, tmp_path / "fala.mp3")


def test_keyboard_interrupt_propaga(tmp_path, monkeypatch):
    async def _interrompido(*args, **kwargs):
        raise KeyboardInterrupt

    monkeypatch.setattr(speech, "_sintetizar", _interrompido)
    with pytest.raises(KeyboardInterrupt):
        speech.say("olá", None, tmp_path / "fala.mp3")


def test_erro_transitorio_retorna_none(tmp_path, monkeypatch):
    async def _falha_rede(*args, **kwargs):
        raise ConnectionError("rede fora")

    monkeypatch.setattr(speech, "_sintetizar", _falha_rede)
    assert speech.say("olá", None, tmp_path / "fala.mp3") is None


def test_workflows_nao_interpolam_inputs_no_shell():
    workflows = REPO_ROOT / ".github" / "workflows"
    for path in workflows.glob("*.yml"):
        for line in path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if stripped.startswith("run:") and "${{" in stripped and "inputs." in stripped:
                raise AssertionError(f"{path.name}: input interpolado em run: {stripped}")
            if "${{ steps." in stripped and "outputs" in stripped and stripped.startswith("run:"):
                raise AssertionError(f"{path.name}: output de step interpolado em run: {stripped}")
