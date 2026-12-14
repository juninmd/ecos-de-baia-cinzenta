"""Aria has no physical appearance: she only shows up as pixel art on screens.

Decisão do autor (13/12/2026): nada de corpo, avatar humano ou holograma. Aria é voz,
o drive físico e, nos três capítulos em que o texto mostra, uma figurinha em pixel
art dentro de uma tela (painel do Cobalt em 57, monitores do Ateliê em 136, visor do
deck de Valéria em 168). Substitui a regra dos hologramas do PR #626.
"""

TELAS = frozenset({57, 136, 168})
SEM_ANCORA = frozenset({"Aria"})

SPRITE = (
    "a tiny low-resolution pixel-art figure, about 24x28 visible square pixels, "
    "platinum hair in stepped pixels, charcoal high-neck jacket with blue seam lines, "
    "one blue pixel eye and one amber pixel eye"
)
DRIVE = (
    "a 7cm matte titanium and black polymer drive with a blue LED"
)
PROIBIDO = (
    "Never depict her as a woman, a photorealistic face, an avatar standing in the "
    "room, a hologram, a projection, an android or a child."
)


def tela(capitulo: float) -> bool:
    """Só os capítulos em que o texto mostra a figurinha podem desenhá-la."""
    return int(capitulo) in TELAS


def sem_ancora(personagem: dict) -> bool:
    """Aria não tem rosto: nunca serve de âncora image-to-image."""
    return personagem.get("name") in SEM_ANCORA


def filtrar(personagens: list, capitulo: float = 0) -> list:
    """Aria nunca entra como retrato de referência da cena, em capítulo algum."""
    return [p for p in personagens if not sem_ancora(p)]


def clausula(elenco: list, capitulo: float = 0) -> str:
    """Vale também quando Aria aparece com outro personagem como âncora."""
    if not any(p.get("nome") == "Aria" for p in elenco):
        return ""
    if capitulo > 169:
        return (
            ". ARIA CONTINUITY: Aria is destroyed in chapter 169. In present-time "
            "action, do not add a live screen sprite, a functioning drive, or her voice. "
            "A mention of her is not physical presence."
        )
    if not tela(capitulo):
        return (
            f". ARIA DRIVE ONLY: Aria is a voice inside {DRIVE}. {PROIBIDO} "
            "Show at most the small physical drive."
        )
    return (
        f". ARIA ON SCREEN ONLY: Aria appears only as {SPRITE}, displayed inside an "
        f"existing screen in the scene (car dashboard display, wall monitors or a "
        f"wrist cyberdeck display), flat on the glass with visible pixels and scanlines. "
        f"{PROIBIDO} Nothing of her leaves the screen."
    )
