# Lahko slepi upravljajo pametne inštalacije?

Povzetek raziskovalne naloge (Šolski center Velenje, Elektro in računalniška šola, 2026; področje: elektrotehnika, elektronika in robotika; Mladi raziskovalci za razvoj Šaleške doline).

## Namen

Ugotoviti, ali lahko slepe in slabovidne osebe samostojno upravljajo pametne inštalacije in katere prilagoditve so pri tem potrebne: glasovno upravljanje, zvočne povratne informacije, Braillov izpis in enostaven vmesnik. Pri tem nas zanimajo tudi stroški.

## Pregled trga

| Sistem | Pomočnik | Prednosti | Zakaj ni primeren za naš namen |
|---|---|---|---|
| Amazon Echo | Alexa | največ podprtih naprav, tisoče »skills«, širok razpon cen | slaba podpora slovenščini, nenatančni glasovni ukazi |
| Google Nest | Google Assistant | dobro razume naravni jezik, integracija z Googlovimi storitvami | slaba podpora slovenščini; brez vizualne potrditve uporabnik ne ve, ali je bil ukaz izveden |
| Apple HomePod | Siri | vrhunski zvok, zasebnost, HomeKit | deluje dobro le v Applovem okolju, slaba podpora slovenščini |

Uporabni so tudi pametna stikala in senzorji (Philips Hue, Bosch Smart Home, IKEA, SmartThings, Aqara), pametne ključavnice (Nuki, August, Yale Linus) in aplikacije za slepe (Be My Eyes, Seeing AI, Aira). **Noben komercialni sistem nima Braillovega izpisa.**

## Hipoteze in rezultati

| # | Hipoteza | Rezultat |
|---|---|---|
| I | Slepi in slabovidni bodo uporabljali naš modul, ker omogoča upravljanje v slovenščini ter posreduje stanje prek Braillovega izpisovalnika in glasu. | **Delno potrjena.** Sistem so znali upravljati brez vida, glasovni ukazi v slovenščini pa še niso delovali povsem zanesljivo. |
| II | Braillov izpisovalnik je mogoče izdelati kot lastno, cenovno dostopno rešitev. | **Potrjena.** BrailleBot je stabilno prikazoval temperaturo, uro in stanje sistema. |
| III | Sistem je prilagodljiv in ga je mogoče razširiti z novimi senzorji (npr. za krmiljenje toplotne postaje). | **Potrjena.** Modularna zasnova omogoča dodajanje komponent brez večjih posegov. |
| IV | Sistem je boljši in cenejši od primerljivih komercialnih sistemov. | **Potrjena.** Stane približno 300 €, komercialni sistemi pa 400–800 €, pa še Braillovega izpisa nimajo. |

## Zasnova sistema

Pet komponent:

1. **Krmilna enota.** Raspberry Pi kot centralni krmilnik (Flask strežnik), mikrokontrolerji ESP32 pa zbirajo podatke senzorjev in jih po Wi-Fi pošiljajo na Pi. Za krmilno enoto sva izdelala lastno ohišje.
2. **Senzorji.** ENS160+AHT21 (temperatura, vlaga, kakovost zraka: AQI, eCO2, TVOC), ultrazvočni senzor (prisotnost in brezdotično prižiganje luči z roko), RFID čitalnik.
3. **Izvršni členi.** Rele za luč in servomotor (npr. vrata ali žaluzije).
4. **Zaslon.** Okrogel 4-palčni HDMI zaslon na dotik (Waveshare) za videče spremljevalce in nastavitve.
5. **Braillov izpisovalnik.** BrailleBot, izdelan po odprtokodnem projektu Mukesha Sankhle. Majhni servomotorji dvigujejo in spuščajo šest pik v Braillovi celici. Je glavni vmesnik za slepe.

```
 ESP32 + senzorji  --Wi-Fi, HTTP POST /sensors-->  Raspberry Pi (Flask)
   rele, servo, RFID                                 |-- GUI na zaslonu (index.html)
                                                     '-- BrailleBot (Braillov izpis)
```

## Težave med razvojem

- **Povezljivost.** Raspberry Pi je ob vsakem ponovnem zagonu dobil drug IP naslov, zato ga ESP-ji niso več našli. Rešitev je **statični IP** za Raspberry Pi.
- **BrailleBot.** Prvotni mehanizem ni premikal pik dovolj natančno, ena pika pa se ni premikala enakomerno. Prenos gibanja od servomotorja do pike je bilo treba predelati. Po popravkih je izpis stabilen in ponovljiv.

## Stroški

| Komponenta | Opis | Cena |
|---|---|---|
| Raspberry Pi | krmilna enota | 70 € |
| Mikrokontrolerji ESP | več kosov za zajem senzorjev | 30 € |
| Senzorji | temperatura, gibanje, svetloba | 25 € |
| Releji in servomotorji | izvršni členi | 35 € |
| Braillov izpisovalnik | servomotorji, mehanski deli, 3D-tisk | 60 € |
| Zaslon | 4-palčni HDMI | 50 € |
| Dodatni material | kabli, napajalniki, ohišje | 30 € |
| **Skupaj** | | **≈ 300 €** |

Pri serijski izdelavi bi bili stroški še nižji.

## Preizkus z uporabniki

Prototip sva preizkusila v **Medobčinskem društvu slepih in slabovidnih Celje**. Člani so tipali Braillov izpis, spremljali stanje sistema ter prižigali in ugašali luč.

**Odziv je bil zelo pozitiven:**
- ideja pametne inštalacije, prilagojene slepim, je dobrodošla,
- tipni Braillov izpis je razumljiv in uporaben,
- vidijo velik potencial za večjo samostojnost,
- pohvalili so, da sistem uporablja brajico, saj jo sodobne naprave pogosto zanemarjajo v prid govoru. Projekt po njihovem mnenju opozarja tudi na pomen brajice za pismenost.

**Predlog za izboljšavo:** namesto 6-točkovne uporabiti **8-točkovno Braillovo celico**, ki omogoča več znakov, ustreza računalniški brajici in je združljiva z obstoječimi Braillovimi vrsticami.

## Nadaljnji razvoj

- zanesljivejše glasovno upravljanje v slovenščini,
- prehod na 8-točkovno Braillovo celico,
- testiranje z več uporabniki.

## Zaključek

Slepi in slabovidni lahko upravljajo pametne inštalacije, če je sistem prilagojen njihovim potrebam: brajica, jasne povratne informacije in enostaven vmesnik. Braillov izpisovalnik je ključna komponenta, modularna in poceni zasnova pa kaže, da je tak pristop tehnično in ekonomsko smiseln.

## Viri

1. Amazon – Echo & Alexa, https://www.amazon.com/echo
2. Google – Nest & Google Assistant, https://store.google.com
3. Apple – HomePod, https://www.apple.com/homepod
4. Sankhla, M. (2023). BrailleBot – odprtokodni Braillov prikazovalnik, https://www.thingiverse.com
5. Raspberry Pi Documentation, https://www.raspberrypi.org/documentation
6. Espressif – ESP32 Technical Reference Manual, https://www.espressif.com
7. Adafruit – ENS160 in AHT21, https://learn.adafruit.com
8. Waveshare – 4-inch HDMI Round Touch Display, https://www.waveshare.com
9. Medobčinsko društvo slepih in slabovidnih Celje – praktično testiranje (2026)
10. Microsoft Seeing AI, https://www.microsoft.com/seeing-ai
11. Be My Eyes, https://www.bemyeyes.com

Video testiranja BrailleBota: https://youtube.com/shorts/oFQYJaNQbYc
