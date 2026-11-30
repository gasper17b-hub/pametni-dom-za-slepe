# Smernice za pametne inštalacije za slepe in slabovidne

Praktični nasveti za načrtovanje elektro in pametnih inštalacij, ki jih slepa ali slabovidna oseba lahko uporablja samostojno.

## 1. Osnovna načela

- **Vsako stanje mora biti slišno ali otipljivo.** Lučka LED sama po sebi ni dovolj.
- **Fizično stikalo ostane vedno.** Glasovno upravljanje je dodatek in ne nadomesti stikala.
- **Predvidljivost.** Stikala naj bodo povsod na enaki višini (npr. 105 cm) in na isti strani vrat.
- **Brez zaslona na dotik kot edinega vmesnika.**

## 2. Stikala in vtičnice

- Klasična stikala z izrazitim »klik« občutkom; tipalne oznake (npr. reliefna pika za luč, črta za žaluzije).
- Pametni moduli **za** obstoječimi stikali (npr. Shelly), da stikalo ostane.
- Vtičnice z otipljivo oznako za vklop in zvočnim potrditvenim signalom.

## 3. Varnost (najvišja prednost)

| Nevarnost | Rešitev | Opozorilo |
|---|---|---|
| Dim / CO | povezani detektorji | glasno + glasovni opis prostora |
| Poplava | senzor vode pod pomivalnikom, pralnim strojem, bojlerjem | glasovni alarm + samodejni ventil |
| Pozabljen štedilnik | merilnik porabe na štedilniku | opomnik po X minutah, samodejni izklop |
| Odprta vrata/okna | kontaktni senzorji | napoved ob odhodu od doma |

## 4. Vhod in obiskovalci

- Zvonec z **govorno napovedjo** v vseh prostorih (»Nekdo zvoni pri vhodnih vratih«).
- Pametna ključavnica z glasovno potrditvijo stanja (»Vrata so zaklenjena«).
- Govorni domofon, ki ne zahteva gledanja zaslona.

## 5. Glasovni vmesnik

- Lokalni glasovni asistent (Home Assistant Assist) za delo brez interneta.
- Ukaz »Kakšno je stanje doma?« → povzetek: odprta okna, prižgane luči, temperatura.
- Kratka, dosledna sporočila. Alarmi prekinejo ostala sporočila in se ponovijo.

## 6. Razsvetljava za slabovidne

- Visok kontrast in enakomerna osvetlitev, brez bleščanja.
- Orientacijske nočne luči v hodnikih in kopalnici (senzor gibanja).
- Nastavljiva barvna temperatura.

## 7. Braillov izpis

- Govor naj ne bo edini kanal. Uporabniki iz društva slepih so poudarili, da sodobne naprave **zanemarjajo brajico**, čeprav je ključna za pismenost.
- Uporabi **8-točkovno** celico namesto 6-točkovne: več znakov in združljivost z računalniško brajico ter Braillovimi vrsticami.
- Na Braillovem izpisu naj bodo kratki, ključni podatki: temperatura, ura, stanje luči in vrat.

## 8. Omrežje

- Centralna enota (npr. Raspberry Pi) potrebuje **statični IP**, sicer jo senzorski moduli po ponovnem zagonu izgubijo.
- Gesla ne smejo biti v kodi, ki se objavi.

## 9. Preverjanje

Pred predajo naj inštalacijo preizkusijo slepi uporabniki (npr. v sodelovanju z lokalnim društvom slepih in slabovidnih): vsako funkcijo mora znati uporabiti brez pomoči in brez gledanja.
