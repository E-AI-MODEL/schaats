# Schaatsradius

Een lokale browserapp voor het vergelijken van de **lengteronding van noren** met een instelbare radius. Telefoon vast in een houder, het glijgedeelte en een gecontroleerde meetreferentie in beeld.

**Status: proefversie 0.1.** De app is nog niet fysiek gevalideerd. De getoonde radius is een schatting. Gebruik een fysieke rondingsmeter voor controle. De app geeft geen slijpgoedkeuring of aanwijzingen voor materiaalafname.

## Wat werkt

- Camera openen op HTTPS of localhost, of een originele foto lokaal openen.
- Doelradius instellen van 5 tot 100 meter.
- Slijpsteen/slijptafel en slijpmachine kiezen. Bij machinaal gebruik eerst stilstand bevestigen.
- Een fysiek gecontroleerde rechthoek met vier punten aanwijzen voor schaal en perspectief in één vlak.
- Begin, einde en een middenpunt op de ijzerrand aanwijzen. De app volgt de contrastovergang en wijst beelden met onvoldoende zichtbaar randcontrast af.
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
- Wijs de uiteinden van het glijgedeelte en een punt op de rand in het midden aan. Laat de afgeronde punten buiten het meetgedeelte.
- Meet en controleer de lijn. Handen, steen, schaduwen, reflecties of machineonderdelen mogen geen andere rand laten volgen.
- Herhaal met dezelfde fysieke eindpunten en vergelijk met een fysieke meter.

De profielrichting wordt vanuit het meetvlak vastgelegd, onafhankelijk van welk uiteinde je eerst aanwijst. Een melding wijst op een tegengestelde gemeten boog. Het doel wordt alleen in hoogte en kanteling uitgelijnd, nooit in ronding aangepast. Een nieuwe rand, kalibratie of foto wist een eerdere vergelijking.

## Grenzen

De vlakcorrectie is geen lenskalibratie. Lensfouten, diepteverschil, referentiefouten, korte meetlengte, trillingen, onscherpte en verkeerde randselectie kunnen een onjuiste radius opleveren. De beeldsignatuur kan niet elke verplaatsing of afdekking herkennen. De gebruiker moet de getekende rand controleren. Er is geen garantienauwkeurigheid of gevalideerde tolerantie.

De radiusschatting gebruikt een kwadratische benadering rond het midden van het gekozen profiel. De doelboog zelf gebruikt de exacte cirkelgeometrie. De weergegeven decimalen zijn rekenuitkomsten, geen bewezen meetnauwkeurigheid. Het vergrote diagram is een vormvergelijking na vrije hoogte- en kantelingsuitlijning, geen kaart van te verwijderen materiaal.

Geen automatische OCR, correctie van lensvervorming, betrouwbare zijdelingse buigmeting, scherptecontrole, braamdetectie, snijkanthoogtemeting, slijpdrukadvies of machinebesturing. Bewust variabele rondingen vragen een eigen doelprofiel en worden in deze versie niet ondersteund.

Beelden verlaten het apparaat niet. Er is geen uploadfunctie of externe request in de app. Browseropslag kan gewist worden; exporteer je metingen. De JSON bevat meetpunten en kalibratiegegevens, niet het bronbeeld.

## Kennis, validatie en publicatie

- [Kennis en onderbouwing](docs/kennis-en-bouwplan.md)
- [Fysieke meetproef](docs/meetproef.md)

De app is statisch: publiceer `index.html`, `style.css`, `src/`, `icon.svg`, `manifest.webmanifest` en optioneel `.htaccess` samen. Alle appverwijzingen zijn relatief, zodat dezelfde bestanden ook in een submap werken.

De websitekopie in `E-AI-MODEL/website` wordt gekoppeld aan een specifieke commit uit deze repo. Werk die kopie en het publicatierecord samen bij. De kennisdocumenten en tests horen bij deze repo en worden niet als appbestanden gepubliceerd.
