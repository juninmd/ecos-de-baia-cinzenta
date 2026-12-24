"""#572: reexecutar no mesmo dia retoma a entrega em vez de repetir o que já chegou."""

import json
from datetime import timedelta

import pytest

from scripts.daily_telegram import main as daily
from scripts.daily_telegram import state
from scripts.daily_telegram.telegram import TelegramError

HOJE = state.PRIMEIRO_ENVIO + timedelta(days=1)
PARAGRAFOS = [letra * 3000 for letra in "abcd"]


@pytest.fixture
def canal(monkeypatch, tmp_path):
    """Canal falso: guarda o que chegou; `falhar_em` derruba o envio de um texto."""
    chegou = []

    class Canal:
        falhar_em = None

        def __init__(self, token, chat_id, dry_run=False):
            self.dry_run = dry_run

        def _entrega(self, item):
            if self.dry_run:
                return
            if item == Canal.falhar_em:
                raise TelegramError("rate limit persistente")
            chegou.append(item)

        def send_photo(self, _imagem, _legenda=""):
            self._entrega("foto")

        def send_message(self, texto):
            self._entrega(texto[0])

        def send_video(self, _arquivo, _legenda=""):
            self._entrega("video")

    Canal.chegou = chegou
    capa = tmp_path / "capa.jpg"
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "falso")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "falso")
    monkeypatch.setattr(state, "utc_today", lambda: HOJE)
    monkeypatch.setattr(daily, "OUTPUT_DIR", tmp_path / "out")
    monkeypatch.setattr(daily, "TelegramClient", Canal)
    monkeypatch.setattr(daily.time, "sleep", lambda _s: None)
    monkeypatch.setattr(daily.chapter, "list_chapters", lambda: [1, 2, 3])
    monkeypatch.setattr(daily.chapter, "load_chapter", lambda _n: {
        "titulo": "Teste", "meta": {}, "texto": "\n".join(PARAGRAFOS), "local_art": capa})
    monkeypatch.setattr(daily.video, "build_video", lambda **_kw: tmp_path / "v.mp4")
    return Canal


def rodar(tmp_path, *extra):
    return daily.main(["--state-file", str(tmp_path / "estado.json"), *extra])


def test_duas_execucoes_no_mesmo_dia_entregam_uma_vez(canal, tmp_path, capsys):
    assert rodar(tmp_path) == 0
    assert rodar(tmp_path) == 0
    assert canal.chegou == ["foto", "a", "b", "c", "d", "video"]
    assert "já entregue hoje" in capsys.readouterr().out


def test_falha_no_texto_3_retoma_no_texto_3(canal, tmp_path):
    canal.falhar_em = "c"
    assert rodar(tmp_path) == 1
    assert canal.chegou == ["foto", "a", "b"]
    canal.falhar_em = None
    assert rodar(tmp_path) == 0
    assert canal.chegou == ["foto", "a", "b", "c", "d", "video"]


def test_video_que_falhou_nao_repete_a_leitura(canal, tmp_path):
    assert rodar(tmp_path, "--no-video") == 0
    assert rodar(tmp_path) == 0
    assert canal.chegou == ["foto", "a", "b", "c", "d", "video"]


def test_force_reenvia_tudo(canal, tmp_path):
    rodar(tmp_path, "--no-video")
    rodar(tmp_path, "--no-video", "--force")
    assert canal.chegou == ["foto", "a", "b", "c", "d"] * 2


def test_dry_run_nao_conta_como_entregue(canal, tmp_path):
    assert rodar(tmp_path, "--dry-run") == 0
    assert not (tmp_path / "estado.json").exists()
    assert rodar(tmp_path, "--no-video") == 0
    assert canal.chegou == ["foto", "a", "b", "c", "d"]


def test_outro_dia_e_outro_capitulo_comecam_do_zero(tmp_path):
    arquivo = tmp_path / "estado.json"
    state.Delivery(2, arquivo, HOJE).mark("photo")
    state.save_state(2, arquivo)
    assert state.Delivery(2, arquivo, HOJE).done("photo")
    assert not state.Delivery(3, arquivo, HOJE).done("photo")
    amanha = state.Delivery(2, arquivo, HOJE + timedelta(days=1))
    assert not amanha.done("photo")
    amanha.mark("photo")
    assert json.loads(arquivo.read_text())["delivered"]["day"] == amanha.dia
