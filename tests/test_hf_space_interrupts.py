"""Ctrl+C and SystemExit must stop the run, not count as a Space failure."""

import sys
import types

import pytest

from scripts.daily_telegram import hf_space


class _Client:
    def __init__(self, exc):
        self.exc = exc

    def predict(self, **_kwargs):
        raise self.exc


@pytest.fixture(autouse=True)
def _offline(monkeypatch):
    stub = types.ModuleType("gradio_client")
    stub.handle_file = lambda path: path
    monkeypatch.setitem(sys.modules, "gradio_client", stub)
    monkeypatch.setattr(hf_space, "_exhausted", set())


def _call(kind, tmp_path):
    src = tmp_path / "in.png"
    src.write_bytes(b"png")
    if kind == "kontext":
        return hf_space.edit_with_identity(src, "cena", tmp_path / "out.png")
    return hf_space.image_to_video(src, "movimento", tmp_path / "out.mp4")


@pytest.mark.parametrize("kind", ["kontext", "ltx"])
@pytest.mark.parametrize("exc", [KeyboardInterrupt(), SystemExit(1)])
def test_interrupt_propagates(monkeypatch, tmp_path, kind, exc):
    monkeypatch.setattr(hf_space, "_client", lambda _space: _Client(exc))
    with pytest.raises(type(exc)):
        _call(kind, tmp_path)
    assert hf_space._exhausted == set()


@pytest.mark.parametrize(
    ("kind", "space"),
    [("kontext", hf_space.KONTEXT_SPACE), ("ltx", hf_space.LTX_SPACE)],
)
def test_space_error_still_falls_back(monkeypatch, tmp_path, kind, space):
    erro = RuntimeError("You have exceeded your GPU quota")
    monkeypatch.setattr(hf_space, "_client", lambda _space: _Client(erro))
    assert _call(kind, tmp_path) is None
    assert hf_space.quota_exhausted(space)
