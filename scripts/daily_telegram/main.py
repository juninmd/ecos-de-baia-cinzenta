import argparse
import os
import sys
import time
from pathlib import Path

from scripts.daily_telegram import art, chapter, state, video
from scripts.daily_telegram.telegram import TelegramClient, TelegramError, split_text

REPO_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = REPO_ROOT / ".daily_telegram_out"


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Envia um capítulo por dia no Telegram.")
    parser.add_argument("--chapter", type=int, help="Força um capítulo específico")
    parser.add_argument("--no-video", action="store_true", help="Envia só imagem + texto")
    parser.add_argument("--animated", action="store_true",
                        help="Vídeo multi-cena com identidade travada (FLUX Kontext) e movimento por IA")
    parser.add_argument("--scenes", type=int, default=4, help="Número de cenas no modo animado")
    parser.add_argument("--no-ai-motion", action="store_true",
                        help="No modo animado, usa só Ken Burns (sem LTX)")
    parser.add_argument("--dry-run", action="store_true", help="Não envia nada ao Telegram")
    parser.add_argument("--force", action="store_true",
                        help="Reenvia tudo, mesmo o que já saiu hoje")
    parser.add_argument("--state-file", type=Path, default=state.DEFAULT_STATE_FILE)
    return parser.parse_args(argv)


def resolve_chapter(args) -> int:
    disponiveis = chapter.list_chapters()
    if not disponiveis:
        raise SystemExit("❌ Nenhum capítulo encontrado em docs/ ou docs/public/")
    if args.chapter:
        return args.chapter
    numero = state.pick_for_date(disponiveis)
    if numero is None:
        raise SystemExit("❌ Não foi possível determinar o próximo capítulo")
    return numero


def resolve_art(dados: dict, numero: int) -> Path | None:
    if dados["local_art"]:
        print(f"🖼️ Usando arte já existente: {dados['local_art']}")
        return dados["local_art"]
    prompt = art.build_prompt(dados["titulo"], dados["meta"], dados["texto"])
    destino = OUTPUT_DIR / f"capitulo_{numero}.jpg"
    return art.generate_image(prompt, destino, seed=numero)


def main(argv=None) -> int:
    args = parse_args(argv)
    token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "")
    if not args.dry_run and not (token and chat_id):
        raise SystemExit("❌ Defina TELEGRAM_BOT_TOKEN e TELEGRAM_CHAT_ID")

    numero = resolve_chapter(args)
    dados = chapter.load_chapter(numero)
    print(f"📖 Capítulo {numero}: {dados['titulo']} ({len(dados['texto'])} chars)")

    entrega = state.Delivery(numero, args.state_file, force=args.force)
    partes = split_text(dados["texto"])
    textos = [f"text:{i}/{len(partes)}" for i in range(1, len(partes) + 1)]
    esperado = ["photo", *textos] + ([] if args.no_video else ["video"])
    if all(entrega.done(etapa) for etapa in esperado):
        print(f"✅ Capítulo {numero} já entregue hoje; nada foi reenviado (use --force para repetir).")
        return 0
    if entrega.steps:
        print(f"↪ Retomando: {len(entrega.steps)} etapa(s) já chegaram hoje.")

    def enviar(etapa: str, envio) -> None:
        if entrega.done(etapa):
            return
        envio()
        if not args.dry_run:
            entrega.mark(etapa)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    client = TelegramClient(token, chat_id, dry_run=args.dry_run)
    legenda = f"📖 Capítulo {numero} — {dados['titulo']}"

    try:
        imagem = resolve_art(dados, numero)
        enviar("photo", lambda: client.send_photo(imagem, legenda) if imagem else client.send_message(legenda))

        for etapa, parte in zip(textos, partes):
            if not entrega.done(etapa):
                enviar(etapa, lambda: client.send_message(parte))
                time.sleep(1)

        if not args.no_video and imagem and not entrega.done("video"):
            destino = OUTPUT_DIR / f"capitulo_{numero}.mp4"
            if args.animated:
                arquivo = video.build_animated_video(
                    texto=dados["texto"],
                    titulo=dados["titulo"],
                    local=dados["meta"].get("Localização", ""),
                    numero=str(numero),
                    output_path=destino,
                    temp_dir=OUTPUT_DIR / "tmp",
                    n_cenas=args.scenes,
                    use_ai=not args.no_ai_motion,
                )
                if not arquivo:
                    print("↩ Fallback: vídeo simples de uma imagem.")
            if not args.animated or not arquivo:
                arquivo = video.build_video(
                    image_path=imagem,
                    texto=dados["texto"],
                    titulo=dados["titulo"],
                    numero=str(numero),
                    output_path=destino,
                    temp_dir=OUTPUT_DIR / "tmp",
                )
            if arquivo:
                enviar("video", lambda: client.send_video(arquivo, f"🎬 {legenda}"))

    except TelegramError as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 1

    if not args.dry_run:
        state.save_state(numero, args.state_file)
    print(f"✅ Capítulo {numero} entregue.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
