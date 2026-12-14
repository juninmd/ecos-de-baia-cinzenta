"""Regression: Aria has no body and no hologram; she only shows up as pixel art on screens."""

from scripts.art_gen import aria_visual, prompt_cena
from scripts.daily_telegram import characters
from scripts.daily_telegram.scenes import Scene

GABO = 'Gabriel "Gabo" Moretti'


def _db():
    return characters.get_db().characters


def test_aria_nunca_vira_ancora_de_rosto():
    db = _db()
    assert characters.pick_anchor([db["Aria"]]) is None
    assert characters.pick_anchor([db["Aria"], db[GABO]])["name"] == GABO
    for capitulo in (2, 57, 136, 168):
        elenco = prompt_cena.montar_elenco([db["Aria"], db[GABO]], capitulo)
        assert all(p["nome"] != "Aria" for p in elenco)


def test_capitulos_de_tela_pedem_pixel_art_dentro_da_tela():
    db = _db()
    cena = Scene(2, "Gabo consulta Aria no painel.", personagens=[db[GABO], db["Aria"]])
    for capitulo in aria_visual.TELAS:
        elenco = prompt_cena.montar_elenco(cena.personagens, capitulo)
        prompt = prompt_cena.texto_do_prompt(cena, "Teste", db[GABO], elenco, capitulo)
        assert "ARIA ON SCREEN ONLY" in prompt
        assert "pixel-art figure" in prompt
        assert "Never depict her as a woman" in prompt
        assert "hologram, a projection" in prompt


def test_fora_das_telas_aria_e_so_o_drive():
    db = _db()
    cena = Scene(2, "Gabo consulta Aria no comunicador.", personagens=[db["Aria"], db[GABO]])
    elenco = prompt_cena.montar_elenco(cena.personagens, 60)
    prompt = prompt_cena.texto_do_prompt(cena, "Teste", db[GABO], elenco, 60)
    assert "ARIA DRIVE ONLY" in prompt
    assert "ARIA ON SCREEN ONLY" not in prompt


def test_nenhuma_regra_antiga_de_holograma_sobrevive():
    assert not hasattr(aria_visual, "HOLOGRAMAS")
    for capitulo in (57, 60, 136, 168):
        texto = aria_visual.clausula([{"nome": "Aria"}], capitulo)
        assert "translucent volumetric hologram" not in texto
        assert "mature adult woman" not in texto


def test_cena_sem_aria_nao_recebe_clausula():
    gabo = _db()[GABO]
    cena = Scene(1, "Gabo espera sozinho.", personagens=[gabo])
    elenco = prompt_cena.montar_elenco(cena.personagens, 57)
    prompt = prompt_cena.texto_do_prompt(cena, "Teste", gabo, elenco, 57)
    assert "ARIA" not in prompt
    assert "computational drive" not in prompt


def test_mencao_posterior_a_destruicao_nao_autoriza_aparicao_ativa():
    aria = _db()["Aria"]
    cena = Scene(1, "Gabo lembra o silêncio de Aria.", personagens=[aria])
    elenco = prompt_cena.montar_elenco(cena.personagens, 170)
    prompt = prompt_cena.texto_do_prompt(cena, "Teste", None, elenco, 170)
    assert "do not add a live screen sprite" in prompt
