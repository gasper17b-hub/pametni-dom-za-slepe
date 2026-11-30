"""Pretvorba sprememb stanj naprav v kratka, jasna govorna sporočila (slovensko)."""

from __future__ import annotations

from dataclasses import dataclass

# Prednost: višja številka = pomembnejše sporočilo (prekine ostale).
PREDNOST_INFO = 1
PREDNOST_OPOZORILO = 2
PREDNOST_ALARM = 3


@dataclass(frozen=True)
class Sporocilo:
    besedilo: str
    prednost: int = PREDNOST_INFO


def _ime(entiteta: dict) -> str:
    atributi = entiteta.get("attributes", {}) or {}
    return atributi.get("friendly_name") or entiteta.get("entity_id", "naprava")


def sestavi_sporocilo(staro: dict | None, novo: dict) -> Sporocilo | None:
    """Vrne govorno sporočilo za spremembo stanja ali None, če ni nič vredno omeniti."""
    entity_id: str = novo.get("entity_id", "")
    stanje = novo.get("state")
    if staro is not None and staro.get("state") == stanje:
        return None
    if stanje in (None, "unknown", "unavailable"):
        return Sporocilo(f"{_ime(novo)} ni dosegljiva.", PREDNOST_OPOZORILO)

    domena = entity_id.split(".", 1)[0]
    razred = (novo.get("attributes") or {}).get("device_class")
    ime = _ime(novo)

    if domena == "light":
        return Sporocilo(f"{ime} je {'prižgana' if stanje == 'on' else 'ugasnjena'}.")
    if domena == "switch":
        return Sporocilo(f"{ime} je {'vklopljeno' if stanje == 'on' else 'izklopljeno'}.")
    if domena == "lock":
        besede = {"locked": "zaklenjena", "unlocked": "odklenjena", "jammed": "zataknjena"}
        prednost = PREDNOST_OPOZORILO if stanje == "jammed" else PREDNOST_INFO
        return Sporocilo(f"{ime} je {besede.get(stanje, stanje)}.", prednost)
    if domena == "binary_sensor":
        vklop = stanje == "on"
        if razred == "moisture":
            return Sporocilo(f"Pozor! Zaznana voda: {ime}.", PREDNOST_ALARM) if vklop else Sporocilo(f"{ime}: suho.")
        if razred in ("smoke", "gas", "carbon_monoxide"):
            return Sporocilo(f"Alarm! {ime}. Takoj zapustite prostor.", PREDNOST_ALARM) if vklop else Sporocilo(f"{ime}: v redu.")
        if razred in ("door", "window", "opening", "garage_door"):
            return Sporocilo(f"{ime}: {'odprto' if vklop else 'zaprto'}.")
        if razred == "occupancy" and vklop:
            return Sporocilo(f"Nekdo je pri {ime}.", PREDNOST_OPOZORILO)
        if razred == "sound" and vklop:  # npr. zvonec
            return Sporocilo(f"{ime}: nekdo zvoni.", PREDNOST_OPOZORILO)
        return None
    if domena == "sensor" and razred == "temperature":
        enota = (novo.get("attributes") or {}).get("unit_of_measurement", "°C")
        return Sporocilo(f"{ime}: {stanje} {'stopinj' if enota == '°C' else enota}.")
    return None
