import io
import urllib.parse

import pytest
import requests

from scripts.daily_telegram.telegram import TelegramClient, TelegramError, redact

TOKEN = "123456:FAKE-token-for-test"


class FakeResponse:
    def __init__(self, status, payload=None, retry_after=0):
        self.status_code = status
        self._payload = payload
        self._retry_after = retry_after

    def json(self):
        if self._payload is not None:
            return self._payload
        return {"ok": self.status_code == 200, "parameters": {"retry_after": self._retry_after}}

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"{self.status_code} for url: https://api.telegram.org/bot{TOKEN}/sendMessage")


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    monkeypatch.setattr("scripts.daily_telegram.telegram.time.sleep", lambda _s: None)


def test_retry_resends_the_whole_file(monkeypatch):
    bodies = []
    statuses = iter([500, 200])

    def fake_post(url, data, files, timeout):
        bodies.append(files["photo"].read())
        return FakeResponse(next(statuses))

    monkeypatch.setattr("scripts.daily_telegram.telegram.requests.post", fake_post)
    TelegramClient("t", "c")._post("sendPhoto", {"chat_id": "c"}, files={"photo": io.BytesIO(b"image-bytes")})
    assert bodies == [b"image-bytes", b"image-bytes"]


def test_rate_limit_on_last_attempt_raises_telegram_error(monkeypatch):
    monkeypatch.setattr(
        "scripts.daily_telegram.telegram.requests.post", lambda *a, **k: FakeResponse(429)
    )
    with pytest.raises(TelegramError, match="rate limit persistente"):
        TelegramClient(TOKEN, "c")._post("sendMessage", {"chat_id": "c", "text": "x"}, retries=2)


def test_retry_after_is_capped_at_60s(monkeypatch):
    waits = []
    monkeypatch.setattr("scripts.daily_telegram.telegram.time.sleep", waits.append)
    responses = iter([FakeResponse(429, retry_after=999), FakeResponse(200)])
    monkeypatch.setattr(
        "scripts.daily_telegram.telegram.requests.post", lambda *a, **k: next(responses)
    )
    TelegramClient(TOKEN, "c")._post("sendMessage", {"chat_id": "c", "text": "x"}, retries=3)
    assert waits == [60.0]


def test_ok_false_with_200_raises_telegram_error(monkeypatch):
    monkeypatch.setattr(
        "scripts.daily_telegram.telegram.requests.post",
        lambda *a, **k: FakeResponse(200, payload={"ok": False, "description": "Bad Request: payload exploded"}),
    )
    with pytest.raises(TelegramError, match="recusado"):
        TelegramClient(TOKEN, "c")._post("sendMessage", {"chat_id": "c", "text": "x"})


def test_connection_error_never_leaks_token(monkeypatch, capsys):
    def boom(*a, **k):
        raise requests.ConnectionError(
            f"Max retries exceeded with url: /bot{TOKEN}/sendMessage (Caused by NewConnectionError)"
        )

    monkeypatch.setattr("scripts.daily_telegram.telegram.requests.post", boom)
    with pytest.raises(TelegramError) as excinfo:
        TelegramClient(TOKEN, "12345")._post("sendMessage", {"chat_id": "12345", "text": "x"}, retries=2)
    out = capsys.readouterr()
    assert TOKEN not in str(excinfo.value)
    assert TOKEN not in out.out and TOKEN not in out.err
    assert "***" in out.out


def test_http_error_never_leaks_token(monkeypatch, capsys):
    monkeypatch.setattr(
        "scripts.daily_telegram.telegram.requests.post", lambda *a, **k: FakeResponse(400)
    )
    with pytest.raises(TelegramError) as excinfo:
        TelegramClient(TOKEN, "c")._post("sendMessage", {"chat_id": "c", "text": "x"}, retries=1)
    out = capsys.readouterr()
    assert TOKEN not in str(excinfo.value)
    assert TOKEN not in out.out and TOKEN not in out.err


def test_redact_covers_url_encoded_token():
    token = "tok en:ab/c+d"
    encoded = urllib.parse.quote(token, safe="")
    texto = f"falhou em https://api.telegram.org/bot{token}/sendMessage e /bot{encoded}/sendMessage"
    saida = redact(texto, token)
    assert token not in saida
    assert encoded not in saida
    assert saida.count("***") == 2
