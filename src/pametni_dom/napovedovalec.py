"""Glasovni napovedovalec za Home Assistant.

Spremlja stanja naprav prek REST API-ja in spremembe izgovori na glas,
tako da slepa ali slabovidna oseba vedno ve, kaj se dogaja v domu.

Zagon:
    python -m pametni_dom.napovedovalec --config config.yaml
"""

from __future__ import annotations

import argparse
import time

import requests
import yaml

from .braille import razdeli_na_vrstice, v_braille
from .sporocila import PREDNOST_ALARM, sestavi_sporocilo


class Govor:
    """Izgovori sporočilo in ga po želji izpiše še v Braillovi pisavi."""

    def __init__(self, hitrost: int = 170, glas: str | None = None,
                 braille: bool = False, braille_sirina: int = 40):
        self._braille = braille
        self._braille_sirina = braille_sirina
        import pyttsx3  # uvoz tu, da testi ne potrebujejo zvoka

        self._motor = pyttsx3.init()
        self._motor.setProperty("rate", hitrost)
        if glas:
            self._motor.setProperty("voice", glas)

    def povej(self, besedilo: str) -> None:
        print(f"[govor] {besedilo}")
        if self._braille:
            for vrstica in razdeli_na_vrstice(v_braille(besedilo), self._braille_sirina):
                print(vrstica)
        self._motor.say(besedilo)
        self._motor.runAndWait()


def preberi_stanja(url: str, zeton: str, entitete: list[str]) -> dict[str, dict]:
    odgovor = requests.get(
        f"{url.rstrip('/')}/api/states",
        headers={"Authorization": f"Bearer {zeton}"},
        timeout=10,
    )
    odgovor.raise_for_status()
    vsa = {e["entity_id"]: e for e in odgovor.json()}
    return {eid: vsa[eid] for eid in entitete if eid in vsa} if entitete else vsa


def zazeni(nastavitve: dict) -> None:
    ha = nastavitve["home_assistant"]
    govor = Govor(**nastavitve.get("govor", {}))
    entitete = nastavitve.get("entitete", [])
    interval = nastavitve.get("interval_sekund", 2)

    prejsnja = preberi_stanja(ha["url"], ha["zeton"], entitete)
    govor.povej("Napovedovalec pametnega doma je pripravljen.")

    while True:
        time.sleep(interval)
        try:
            trenutna = preberi_stanja(ha["url"], ha["zeton"], entitete)
        except requests.RequestException:
            govor.povej("Povezava s pametnim domom je prekinjena.")
            continue
        sporocila = [
            s
            for eid, novo in trenutna.items()
            if (s := sestavi_sporocilo(prejsnja.get(eid), novo)) is not None
        ]
        # Alarmi najprej, nato ostalo.
        for s in sorted(sporocila, key=lambda s: -s.prednost):
            govor.povej(s.besedilo)
            if s.prednost == PREDNOST_ALARM:
                govor.povej(s.besedilo)  # alarm ponovimo
        prejsnja = trenutna


def main() -> None:
    parser = argparse.ArgumentParser(description="Glasovni napovedovalec za pametni dom")
    parser.add_argument("--config", default="config.yaml")
    args = parser.parse_args()
    with open(args.config, encoding="utf-8") as f:
        zazeni(yaml.safe_load(f))


if __name__ == "__main__":
    main()
