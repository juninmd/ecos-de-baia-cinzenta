import time
import urllib.parse
from pathlib import Path
from typing import List, Optional

import requests

API_URL = "https://api.telegram.org/bot{token}/{method}"
MESSAGE_LIMIT = 4000
CAPTION_LIMIT = 1000
MAX_RETRY_AFTER_WAIT = 60  # teto por espera de rate limit (#560)
MAX_RATE_LIMIT_BUDGET = 180  # orçamento total de espera por chamada (#560)


class TelegramError(RuntimeError):
    """Falha do Telegram já mascarada (sem token) e pronta para virar exit 1."""


def redact(texto: str, token: str) -> str:
    """Remove o token do bot (e a forma URL-encoded) de mensagens de erro (#559)."""
    if not texto or not token:
        return texto or ""
    saida = texto.replace(token, "***")
    encoded = urllib.parse.quote(token, safe="")
    if encoded != token:
        saida = saida.replace(encoded, "***")
    return saida


def split_text(texto: str, limit: int = MESSAGE_LIMIT) -> List[str]:
    """Split chapter text into Telegram-sized chunks, respecting paragraph breaks."""
    chunks: List[str] = []
    atual = ""
    for paragrafo in texto.split("\n"):
        candidato = f"{atual}\n{paragrafo}" if atual else paragrafo
        if len(candidato) <= limit:
            atual = candidato
            continue
        if atual:
            chunks.append(atual)
        while len(paragrafo) > limit:
            chunks.append(paragrafo[:limit])
            paragrafo = paragrafo[limit:]
        atual = paragrafo
    if atual:
        chunks.append(atual)
    return chunks


class TelegramClient:
    """Minimal Telegram Bot API client (free tier, no dependencies beyond requests)."""

    def __init__(self, token: str, chat_id: str, dry_run: bool = False):
        self.token = token
        self.chat_id = chat_id
        self.dry_run = dry_run

    def _post(self, method: str, data: dict, files: Optional[dict] = None, retries: int = 3):
        if self.dry_run:
            print(f"🧪 [dry-run] {method} -> {list(data.keys())}")
            return None
        url = API_URL.format(token=self.token, method=method)
        waited = 0.0
        for attempt in range(1, retries + 1):
            # A failed attempt leaves the upload stream at EOF: rewind so the retry sends the whole file.
            for value in (files or {}).values():
                handle = value[1] if isinstance(value, tuple) else value
                handle.seek(0)
            try:
                response = requests.post(url, data=data, files=files, timeout=300)
            except requests.RequestException as exc:
                print(f"⚠ {method} falhou (tentativa {attempt}/{retries}): {redact(str(exc), self.token)}")
                if attempt == retries:
                    raise TelegramError(redact(f"{method} falhou: {exc}", self.token)) from None
                time.sleep(5 * attempt)
                continue
            if response.status_code == 429:
                try:
                    espera = float(response.json().get("parameters", {}).get("retry_after", 10))
                except (ValueError, TypeError, AttributeError):
                    espera = 10.0
                espera = min(max(espera, 0.0), MAX_RETRY_AFTER_WAIT)
                if attempt == retries or waited + espera > MAX_RATE_LIMIT_BUDGET:
                    raise TelegramError(f"rate limit persistente em {method} após {attempt} tentativa(s)")
                print(f"⏳ Rate limit, aguardando {espera:g}s...")
                time.sleep(espera)
                waited += espera
                continue
            try:
                response.raise_for_status()
            except requests.RequestException as exc:
                print(f"⚠ {method} falhou (tentativa {attempt}/{retries}): {redact(str(exc), self.token)}")
                if attempt == retries:
                    raise TelegramError(redact(f"{method} falhou: {exc}", self.token)) from None
                time.sleep(5 * attempt)
                continue
            try:
                payload = response.json()
            except ValueError as exc:
                raise TelegramError(f"{method} devolveu resposta não-JSON") from None
            if not isinstance(payload, dict) or payload.get("ok") is not True:
                descricao = payload.get("description", "sem descrição") if isinstance(payload, dict) else "sem descrição"
                raise TelegramError(redact(f"{method} recusado: {descricao}", self.token))
            return payload
        raise TelegramError(f"{method} falhou após {retries} tentativa(s)")

    def send_message(self, texto: str) -> None:
        self._post("sendMessage", {"chat_id": self.chat_id, "text": texto,
                                   "disable_web_page_preview": True})

    def send_chapter_text(self, texto: str) -> None:
        for parte in split_text(texto):
            self.send_message(parte)
            time.sleep(1)

    def send_photo(self, image_path: Path, caption: str = "") -> None:
        with open(image_path, "rb") as handle:
            self._post(
                "sendPhoto",
                {"chat_id": self.chat_id, "caption": caption[:CAPTION_LIMIT]},
                files={"photo": handle},
            )

    def send_document(self, doc_path: Path, caption: str = "") -> None:
        size_mb = doc_path.stat().st_size / (1024 * 1024)
        if size_mb > 49:
            print(f"⚠ Documento de {size_mb:.1f} MB excede o limite do bot (50 MB); pulando.")
            return
        with open(doc_path, "rb") as handle:
            self._post(
                "sendDocument",
                {"chat_id": self.chat_id, "caption": caption[:CAPTION_LIMIT]},
                files={"document": (doc_path.name, handle)},
            )

    def send_video(self, video_path: Path, caption: str = "") -> None:
        size_mb = video_path.stat().st_size / (1024 * 1024)
        if size_mb > 49:
            print(f"⚠ Vídeo de {size_mb:.1f} MB excede o limite do bot (50 MB); pulando.")
            return
        with open(video_path, "rb") as handle:
            self._post(
                "sendVideo",
                {"chat_id": self.chat_id, "caption": caption[:CAPTION_LIMIT],
                 "supports_streaming": True},
                files={"video": handle},
            )
