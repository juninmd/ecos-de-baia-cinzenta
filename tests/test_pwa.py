#!/usr/bin/env python3
"""
Test PWA configuration and validate manifest/service worker.

#569: estes testes usam `assert` (não retornam bool) e caminhos derivados da
raiz do repo — passam de qualquer diretório e falham de verdade sob pytest
quando um arquivo some.
"""

import json
import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
PUBLIC = REPO_ROOT / "docs" / "public"


def _manifest():
    return json.loads((PUBLIC / "manifest.json").read_text(encoding="utf-8"))


def _sw_source():
    return (REPO_ROOT / "docs" / "sw.ts").read_text(encoding="utf-8")


def test_manifest_campos_obrigatorios():
    manifest = _manifest()
    for field in ["name", "short_name", "start_url", "display", "icons"]:
        assert field in manifest, f"manifest.json sem o campo {field}"
    assert manifest["display"] == "standalone"
    for field in ["theme_color", "background_color"]:
        assert manifest.get(field), f"manifest.json sem {field} preenchido"


def test_manifest_tem_icones_192_e_512_com_maskable():
    icons = _manifest()["icons"]
    sizes = {icon.get("sizes") for icon in icons}
    assert "192x192" in sizes, "manifest.json sem ícone 192x192"
    assert "512x512" in sizes, "manifest.json sem ícone 512x512"
    assert any("maskable" in (icon.get("purpose") or "") for icon in icons), (
        "manifest.json sem ícone maskable"
    )


def _manifest_icons():
    try:
        return _manifest()["icons"]
    except (FileNotFoundError, KeyError, json.JSONDecodeError):
        return []  # test_manifest_* acima já falha alto nesse caso


@pytest.mark.parametrize("icon", _manifest_icons(), ids=lambda i: i["src"])
def test_manifest_icones_existem(icon):
    assert (PUBLIC / icon["src"].lstrip("/")).is_file(), f"ícone ausente: {icon['src']}"


def test_service_worker_handlers():
    content = _sw_source()
    for feature in [
        "addEventListener('install'",
        "addEventListener('activate'",
        "addEventListener('fetch'",
        "caches.open",
    ]:
        assert feature in content, f"service worker sem {feature}"


def test_service_worker_regras_de_cache():
    # #564: nada de 206/Range/vídeo no cache; teto de imagens; #563: precache tolerante.
    content = _sw_source()
    assert "206" in content, "service worker deve excluir respostas 206"
    assert "range" in content.lower(), "service worker deve excluir pedidos com Range"
    assert "Promise.allSettled" in content, "precache deve tolerar 404 isolado (allSettled)"
    assert "MAX_CACHED_IMAGES" in content, "service worker deve limitar imagens cacheadas"


def test_service_worker_precache_aponta_para_alvos_reais():
    content = _sw_source()
    block = content.split("PRECACHE_ASSETS", 1)[1].split("];", 1)[0]
    targets = re.findall(r"scopedPath\('([^']*)'\)", block)
    assert targets, "PRECACHE_ASSETS sem URLs derivadas do escopo"
    for target in targets:
        if not target:
            continue  # raiz do escopo (index)
        as_file = PUBLIC / target
        as_route = REPO_ROOT / "docs" / Path(target).with_suffix(".md")
        assert as_file.is_file() or as_route.is_file(), (
            f"precache aponta para alvo inexistente: {target}"
        )


def test_offline_page():
    offline = PUBLIC / "offline.html"
    assert offline.is_file(), "offline.html ausente"
    html = offline.read_text(encoding="utf-8")
    assert "<title>" in html, "offline.html sem <title>"
    assert not re.search(r"<script[^>]+src=", html), "offline.html referencia script externo"


def test_register_sw_usa_base_e_manifest_relativo():
    config = (REPO_ROOT / "docs" / ".vitepress" / "config.ts").read_text(encoding="utf-8")
    assert "${base}sw.js" in config, "registro do SW deve derivar de VITEPRESS_BASE (#563)"
    assert "${base}manifest.json" in config, "link do manifest deve derivar de VITEPRESS_BASE"
    manifest = _manifest()
    assert not manifest["start_url"].startswith("/"), "start_url deve ser relativo ao escopo"
    for icon in manifest["icons"]:
        assert not icon["src"].startswith("/"), "ícones do manifest devem ser relativos"


def test_fontes_locais_sem_dominios_do_google():
    # #574: nada de Google Fonts no config/tema; fontes vêm do Fontsource local.
    config = (REPO_ROOT / "docs" / ".vitepress" / "config.ts").read_text(encoding="utf-8")
    theme_index = (REPO_ROOT / "docs" / ".vitepress" / "theme" / "index.ts").read_text(encoding="utf-8")
    for source in (config, theme_index):
        assert "fonts.googleapis.com" not in source
        assert "fonts.gstatic.com" not in source
    assert "@fontsource-variable/" in theme_index
    assert (PUBLIC / "fonts" / "LICENSES.md").is_file(), "docs/public/fonts/LICENSES.md ausente (#574)"


def test_manifesto_interno_fora_do_publico():
    # #565: a fila interna de geração não é publicada no site.
    assert not (PUBLIC / "cenas" / "manifesto_pendentes.json").exists()
    assert not (PUBLIC / "cenas" / "regerar.txt").exists()
    dados = REPO_ROOT / "scripts" / "data"
    assert (dados / "manifesto_pendentes.json").is_file()
    build = (REPO_ROOT / "scripts" / "build_scene_manifest.py").read_text(encoding="utf-8")
    assert '"scripts" / "data"' in build


def test_android_aponta_para_site_publicado_em_https():
    config = json.loads((REPO_ROOT / "capacitor.config.json").read_text(encoding="utf-8"))
    assert config["server"]["url"] == "https://juninmd.github.io/ecos-de-baia-cinzenta/"
    assert config["server"].get("cleartext") is False
