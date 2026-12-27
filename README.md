# Schaatsradius

Een lokale browserapp voor het vergelijken van de **lengteronding van noren** met een instelbare radius. Telefoon vast in een houder, het glijgedeelte en een gecontroleerde meetreferentie in beeld.

**Status: proefversie 0.2.** De app is nog niet fysiek gevalideerd. De getoonde radius is een schatting. Gebruik een fysieke rondingsmeter voor controle. De app geeft geen slijpgoedkeuring of aanwijzingen voor materiaalafname.

## Wat werkt

- Camera openen op HTTPS of localhost, of een originele foto lokaal openen.
- Doelradius instellen van 5 tot 100 meter.
- Slijpsteen/slijptafel en slijpmachine kiezen. Bij machinaal gebruik eerst stilstand bevestigen.
- Een fysiek gecontroleerde rechthoek met vier punten aanwijzen voor schaal en perspectief in één vlak.
- Camera en foto zoeken automatisch één doorlopende contrast-rand in een zichtbare meetstrook. Zet het begin/einde van het glijgedeelte op de strookranden. Controleer en bevestig de kandidaat op het stilstaande, gekalibreerde beeld. Meerdere sterke randen, afdekking, laag contrast of een onderbroken rand worden afgewezen. Handmatig drie punten kiezen blijft mogelijk.
- Gemeten en gewenste vorm over het beeld tekenen; vormverschillen in een vergroot diagram tonen.
- Bij een vaste camera opnieuw meten na meerdere stabiele beelden. Grotere beeldveranderingen pauzeren de meting.
- Twaalf recente metingen lokaal bewaren, vergelijken en als JSON exporteren of importeren.
- Een expliciet gemarkeerd rekenvoorbeeld met een exact berekende 23 m-boog openen.

## Starten en controleren

Geen externe browserbibliotheken, accounts of API-sleutels nodig. Node 22+ voor de reken- en beeldtests; Python 3 voor de lokale server.

```sh
npm run check
npm test
npm start
```

Open http://localhost:8080. Open de gepubliceerde HTTPS-URL op je telefoon voor cameratoegang; een gewoon HTTP-adres op je thuisnetwerk voldoet meestal niet.

## Meetvolgorde

- Kies doelradius, schaats en slijpmethode. Bij een machine meet je tijdens stilstand.
- Open camera, plaats telefoon en schaats star en zet het beeld vast.
- Vul de gemeten breedte en hoogte van de referentierechthoek in. Referentie en snijrand moeten in hetzelfde meetvlak liggen. De referentie moet gecontroleerd recht en maatvast zijn.
- Wijs de hoeken linksboven, rechtsboven, rechtsonder en linksonder aan.
- Plaats de uiteinden van het glijgedeelte op de linker- en rechtergrens van de meetstrook; laat de afgeronde punten buiten dit gebied. De camera zoekt de rand automatisch. Controleer de gestippelde lijn op het bevroren beeld en bevestig; handmatig aanwijzen blijft mogelijk.
- Meet en controleer de lijn. Handen, steen, schaduwen, reflecties of machineonderdelen mogen geen andere rand laten volgen.
- Herhaal met dezelfde fysieke eindpunten en vergelijk met een fysieke meter.

De profielrichting wordt vanuit het meetvlak vastgelegd, onafhankelijk van welk uiteinde je eerst aanwijst. Een melding wijst op een tegengestelde gemeten boog. Het doel wordt alleen in hoogte en kanteling uitgelijnd, nooit in ronding aangepast. Een nieuwe rand, kalibratie of foto wist een eerdere vergelijking.

## Grenzen

Automatische herkenning is een beeldcontrast-kandidaat in een horizontale meetstrook (10–90% beeldbreedte; 40–60% beeldhoogte), geen bewijs van snijrandidentiteit. Kalibratie en visuele bevestiging zijn vereist. Een schaduw of reflectie kan lijken op een rand; herpositioneer of kies handmatig. Synthetische tests controleren herkenning, afwijzingen en vaste beeldcoördinaten tijdens vierpuntstaps; een tolerantie voor een synthetische fixture is geen fysieke meetnauwkeurigheid.

De vlakcorrectie is geen lenskalibratie. Lensfouten, diepteverschil, referentiefouten, korte meetlengte, trillingen, onscherpte en verkeerde randselectie kunnen een onjuiste radius opleveren. De beeldsignatuur kan niet elke verplaatsing of afdekking herkennen. De gebruiker moet de getekende rand controleren. Er is geen garantienauwkeurigheid of gevalideerde tolerantie.

De radiusschatting gebruikt een kwadratische benadering rond het midden van het gekozen profiel. De doelboog zelf gebruikt de exacte cirkelgeometrie. De weergegeven decimalen zijn rekenuitkomsten, geen bewezen meetnauwkeurigheid. Het vergrote diagram is een vormvergelijking na vrije hoogte- en kantelingsuitlijning, geen kaart van te verwijderen materiaal.

Geen OCR van liniaalcijfers of automatische schaalbepaling, geen correctie van lensvervorming, betrouwbare zijdelingse buigmeting, scherptecontrole, braamdetectie, snijkanthoogtemeting, slijpdrukadvies of machinebesturing. Bewust variabele rondingen vragen een eigen doelprofiel en worden in deze versie niet ondersteund.

Beelden verlaten het apparaat niet. Er is geen uploadfunctie of externe request in de app. Browseropslag kan gewist worden; exporteer je metingen. De JSON bevat meetpunten en kalibratiegegevens, niet het bronbeeld.

## Kennis, validatie en publicatie

- [Kennis en onderbouwing](docs/kennis-en-bouwplan.md)
- [Fysieke meetproef](docs/meetproef.md)

De app is statisch: publiceer `index.html`, `style.css`, `src/`, `icon.svg`, `manifest.webmanifest` en optioneel `.htaccess` samen. Alle appverwijzingen zijn relatief, zodat dezelfde bestanden ook in een submap werken.

De websitekopie in `E-AI-MODEL/website` wordt gekoppeld aan een specifieke commit uit deze repo. Werk die kopie en het publicatierecord samen bij. De kennisdocumenten en tests horen bij deze repo en worden niet als appbestanden gepubliceerd.
