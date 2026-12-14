"""Draw the canonical pixel-art portrait of Aria (docs/public/personagens/aria_pixel.png).

Aria has no physical appearance: she only shows up as this sprite on screens.
Portraits are immutable, so the script refuses to overwrite an existing file.
"""
import sys
from pathlib import Path

from PIL import Image

ROWS = [
    "........................",
    "........................",
    "........hHHHHHHh........",
    "......hHHHHHHHHHHh......",
    ".....hHHHHHHHHHHHHh.....",
    ".....HHHHHHHHHHHHHH.....",
    "....hHHHHHHHhhHHHHHh....",
    "....HHHhSSSSSSSShHHH....",
    "....HHhSSSSSSSSSShHH....",
    "....HHSSSSSSSSSSSSHH....",
    "....HHSSBBSSSSAASSHH....",
    "....HHSSSSSSSSSSSSHH....",
    "....HHSSSSSSsSSSSSHH....",
    "....HHsSSSSSSSSSSsHH....",
    "....HHHsSSSMMSSSsHHH....",
    "....HHHHsSSSSSSsHHHH....",
    "....HHHHHssSSssHHHHH....",
    "...hHHHHHjJJJJjHHHHHh...",
    "...HHHHjJJJJJJJJjHHHH...",
    "..hHHjJJJJLJJLJJJJjHHh..",
    "..HHjJJJJJLJJLJJJJJjHH..",
    ".hHjJJJJJJLJJLJJJJJJjHh.",
    ".HjJJJJJJJLJJLJJJJJJJjH.",
    ".jJJJLJJJJLJJLJJJJLJJJj.",
    "jJJJJLJJJJLJJLJJJJLJJJJj",
    "jJJJJLJJJJLJJLJJJJLJJJJj",
    "jJJJJLJJJJLJJLJJJJLJJJJj",
]
PALETTE = {
    ".": (11, 20, 24), "H": (232, 238, 242), "h": (160, 176, 188),
    "S": (240, 214, 196), "s": (206, 170, 152), "M": (176, 110, 104),
    "B": (63, 169, 255), "A": (255, 176, 46),
    "J": (62, 67, 76), "j": (35, 39, 45), "L": (79, 195, 255),
}
PAD, SCALE, SCANLINE = 3, 16, 8


def draw() -> Image.Image:
    """Sprite on a dark screen, scaled with nearest neighbour, with dimmed scanlines."""
    width = len(ROWS[0])
    assert all(len(row) == width for row in ROWS)
    small = Image.new("RGB", (width + 2 * PAD, len(ROWS) + 2 * PAD), PALETTE["."])
    for y, row in enumerate(ROWS):
        for x, cell in enumerate(row):
            small.putpixel((x + PAD, y + PAD), PALETTE[cell])
    big = small.resize((small.width * SCALE, small.height * SCALE), Image.NEAREST)
    pixels = big.load()
    for top in range(0, big.height, SCANLINE):
        for y in (top, top + 1):
            for x in range(big.width):
                r, g, b = pixels[x, y]
                pixels[x, y] = (r * 3 // 4, g * 3 // 4, b * 3 // 4)
    return big


def main(destino: Path) -> None:
    if destino.exists():
        raise SystemExit(f"{destino} exists; portraits are immutable")
    draw().save(destino)


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "docs/public/personagens/aria_pixel.png"))
