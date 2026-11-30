# GAMA – pametna inštalacija za slepe in slabovidne

**Lahko slepi upravljajo pametne inštalacije?** Raziskovalna naloga, Šolski center Velenje, Elektro in računalniška šola, 2026.

Avtorja: Gašper Jelenko in Janez Matevž Atelšek · Mentor: Peter Vrčkovnik, dipl. inž. el.

> *EN: GAMA is a low-cost (~€300), modular smart-home prototype for blind and visually impaired people. ESP32 sensor nodes send data over Wi-Fi to a Raspberry Pi, which shows it on a touchscreen and outputs it on a self-built servo-driven Braille display (BrailleBot). Tested with the Intermunicipal Association of the Blind and Visually Impaired, Celje (Slovenia).*

## Zakaj

Komercialni sistemi (Alexa, Google Nest, HomePod) slabo razumejo slovenščino in **nimajo Braillovega izpisa**, zato slepi uporabnik ne more zanesljivo preveriti, ali se je ukaz izvedel. GAMA stanje doma prikaže tudi na tipni Braillovi celici.

## Kako deluje

```
 ESP32 + senzorji  --Wi-Fi, HTTP POST /sensors-->  Raspberry Pi (Flask)
   ENS160+AHT21, ultrazvok, RFID                      |-- GUI na okroglem zaslonu
   rele (luč), servo (vrata)                          '-- BrailleBot (Braillov izpis)
```

- **ESP32** meri temperaturo, vlago in kakovost zraka (AQI, eCO2, TVOC). Luč se prižge ali ugasne, ko roko približaš ultrazvočnemu senzorju (manj kot 25 cm). Vrata odpre RFID kartica. Podatki gredo na Pi vsaki 2 sekundi.
- **Raspberry Pi** zbira podatke (`/sensors`, `/latest`), skrbi za Wi-Fi nastavitve (hotspot `GAMA-SETUP`), jezik (sl/en) in prikaz na zaslonu.
- **BrailleBot**: servomotorji dvigujejo pike v Braillovi celici, da uporabnik s tipanjem prebere temperaturo, uro ali stanje sistema.

## Struktura

| Mapa | Vsebina |
|---|---|
| [`esp32/esp_sensors/`](esp32/esp_sensors) | koda za ESP32 (senzorji, rele, RFID, servo) |
| [`raspberry-pi/`](raspberry-pi) | Flask strežnik `app.py` in GUI `templates/index.html` |
| [`src/pametni_dom/braille.py`](src/pametni_dom/braille.py) | pretvorba slovenskega besedila (č, š, ž, števila) v Braillovo pisavo |
| [`docs/raziskava.md`](docs/raziskava.md) | povzetek raziskave: hipoteze, rezultati, stroški, preizkus z uporabniki |
| [`docs/smernice.md`](docs/smernice.md) | smernice za načrtovanje inštalacij za slepe |

## Zagon

**ESP32** (Arduino IDE): namesti knjižnice *MFRC522*, *Adafruit AHTX0*, *ScioSense ENS160* in knjižnico za servo. Kopiraj `secrets.example.h` v `secrets.h`, vpiši Wi-Fi podatke in IP naslov Raspberry Pija, nato naloži kodo.

**Raspberry Pi:**
```bash
cd raspberry-pi
pip install -r requirements.txt
python app.py          # posluša na :5000
```
Raspberry Pi mora imeti **statični IP**, sicer ga ESP-ji po ponovnem zagonu ne najdejo.

## Rezultati

| Hipoteza | Rezultat |
|---|---|
| Slepi bodo uporabljali modul s slovenščino, Braillovim izpisom in govorom | delno potrjena (glas v slovenščini še ni povsem zanesljiv) |
| Braillov izpisovalnik je mogoče izdelati poceni | potrjena |
| Sistem je modularen in razširljiv | potrjena |
| Sistem je cenejši od komercialnih (~300 € proti 400–800 €) | potrjena |

Člani **Medobčinskega društva slepih in slabovidnih Celje** so prototip sprejeli zelo pozitivno, posebej Braillov izpis. 🎥 [Video testiranja BrailleBota](https://youtube.com/shorts/oFQYJaNQbYc)

## Načrt

- [ ] 8-točkovna Braillova celica (predlog uporabnikov)
- [ ] zanesljivo glasovno upravljanje v slovenščini
- [ ] testiranje z več uporabniki
- [ ] krmiljenje toplotne postaje

## Dodatno

V `src/pametni_dom/napovedovalec.py` je še eksperimentalni glasovni napovedovalec za Home Assistant. Spremembe v domu izgovori na glas, po želji pa jih izpiše tudi v brajici.

```bash
pip install -r requirements.txt pytest
PYTHONPATH=src pytest
```

## Zahvala

Mentorju Petru Vrčkovniku in Medobčinskemu društvu slepih in slabovidnih Celje za sodelovanje in testiranje. BrailleBot temelji na odprtokodnem projektu Mukesha Sankhle.

## Licenca

MIT
