# Pametni dom za slepe 🦯🏠

Odprtokodni projekt za **dostopne pametne inštalacije** za slepe in slabovidne.

> *EN: Open-source toolkit and guidelines for accessible smart-home installations for blind and visually impaired people. Speaks device state changes out loud (Slovenian) using Home Assistant.*

## Kaj vsebuje

- **Glasovni napovedovalec**: Python program, ki spremlja Home Assistant in na glas pove vsako pomembno spremembo:
  - »Vhodna vrata: odprto.«
  - »Pozor! Zaznana voda: Kopalnica.«
  - »Zvonec: nekdo zvoni.«
  - Alarmi (dim, plin, voda) imajo prednost in se ponovijo.
- **Smernice** za načrtovanje inštalacij: [`docs/smernice.md`](docs/smernice.md)

## Hitri začetek

```bash
git clone https://github.com/<tvoj-username>/pametni-dom-za-slepe.git
cd pametni-dom-za-slepe
pip install -r requirements.txt
cp config.example.yaml config.yaml   # vpiši URL in žeton Home Assistanta
PYTHONPATH=src python -m pametni_dom.napovedovalec --config config.yaml
```

Govor deluje **brez interneta** (pyttsx3: eSpeak na Linuxu, SAPI na Windows, NSSpeech na macOS).

## Podprte naprave

| Tip | Primer sporočila |
|---|---|
| Luči, stikala | »Luč v dnevni je prižgana.« |
| Ključavnice | »Ključavnica je zaklenjena.« |
| Vrata / okna | »Okno v spalnici: odprto.« |
| Senzor vode | »Pozor! Zaznana voda: …« |
| Dim / plin / CO | »Alarm! … Takoj zapustite prostor.« |
| Zvonec | »Zvonec: nekdo zvoni.« |
| Temperatura | »Dnevna soba: 21 stopinj.« |

## Testi

```bash
pip install pytest
PYTHONPATH=src pytest
```

## Načrt

- [ ] WebSocket namesto periodičnega branja
- [ ] Ukaz »stanje doma« (glasovni povzetek)
- [ ] Opomnik za pozabljen štedilnik
- [ ] Podpora za Braillove vrstice

Prispevki so dobrodošli, še posebej povratne informacije slepih in slabovidnih uporabnikov.

## Licenca

MIT
