"""Pretvorba slovenskega besedila v Braillovo pisavo (Unicode, 6-točkovni zapis).

Izhod lahko prikaže Braillova vrstica (npr. prek BRLTTY ali NVDA) ali pa ga
krmilna enota pošlje na Braillov izpisovalnik. Zapis je nekrajšan (1. stopnja),
velike črke se zapišejo kot male, števila dobijo številski znak ⠼.
"""

from __future__ import annotations

_CRKE = {
    "a": "⠁", "b": "⠃", "c": "⠉", "č": "⠡", "d": "⠙", "e": "⠑", "f": "⠋",
    "g": "⠛", "h": "⠓", "i": "⠊", "j": "⠚", "k": "⠅", "l": "⠇", "m": "⠍",
    "n": "⠝", "o": "⠕", "p": "⠏", "q": "⠟", "r": "⠗", "s": "⠎", "š": "⠱",
    "t": "⠞", "u": "⠥", "v": "⠧", "w": "⠺", "x": "⠭", "y": "⠽", "z": "⠵",
    "ž": "⠮",
}
_LOCILA = {
    " ": "⠀", ".": "⠲", ",": "⠂", ":": "⠒", ";": "⠆", "!": "⠖", "?": "⠢",
    "-": "⠤", "°": "⠴",
}
_STEVKE = {str(i): _CRKE[c] for i, c in enumerate("jabcdefghi")}
STEVILSKI_ZNAK = "⠼"


def v_braille(besedilo: str) -> str:
    """Vrne besedilo v Braillovi pisavi. Neznani znaki se izpustijo."""
    izhod: list[str] = []
    v_stevilu = False
    for znak in besedilo.lower():
        if znak in _STEVKE:
            if not v_stevilu:
                izhod.append(STEVILSKI_ZNAK)
                v_stevilu = True
            izhod.append(_STEVKE[znak])
            continue
        if znak in (",", ".") and v_stevilu:
            izhod.append(_LOCILA[znak])  # decimalna vejica ostane v številu
            continue
        v_stevilu = False
        if znak in _CRKE:
            izhod.append(_CRKE[znak])
        elif znak in _LOCILA:
            izhod.append(_LOCILA[znak])
    return "".join(izhod)


def razdeli_na_vrstice(braille: str, sirina: int = 40) -> list[str]:
    """Razdeli izpis na vrstice dane širine (tipične Braillove vrstice: 14, 20, 40, 80 celic)."""
    return [braille[i : i + sirina] for i in range(0, len(braille), sirina)] or [""]
