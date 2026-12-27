# Schaatsradius: kennis en bouwplan

Datum: 27 december 2026. Status: onderzocht ontwerp, nog geen gebouwde of fysiek gevalideerde meetapp.

## Wat Hans wil

Een telefoon in een vaste houder, met het schaatsijzer in beeld. De gewenste lengteronding is instelbaar, bijvoorbeeld 22 meter. De app moet geschikt kunnen worden voor handmatig slijpen in een slijptafel én voor gebruik bij een slijpmachine. Op het scherm staan de gemeten vorm, het doel en de afwijking. De gekozen radius is een persoonlijke instelling, geen automatisch advies over welke ronding het beste rijdt.

Het type schaats, telefoonmodel, slijptafel en machine zijn nog niet vastgesteld. De berekeningen hieronder gaan over een cirkelvormige lengteronding van een norenijzer. Een hockeyslijpholte is een andere maat en valt buiten deze berekeningen.

## Wat we weten

Viking noemt gemiddeld 20 tot 24 meter voor de ronding van zijn schaatsen [1]. Scherpte, lengteronding en zijdelingse buiging zijn afzonderlijke eigenschappen. Een goed passende cirkel bewijst niet dat het glijvlak vlak is, dat beide snijkanten even hoog zijn of dat bramen verwijderd zijn. Duosport beschrijft het vlak slijpen in een slijptafel en het afbramen afzonderlijk [2].

Een enkele radius voor het hele ijzer kan plaatselijke vlakke stukken verbergen. Ook bestaan bewust variabele profielen. De afgeronde uiteinden mogen niet automatisch als fout worden meegerekend [3].

De gevraagde beeldmeting is vooral computer vision: de snijrand en meetreferentie vinden en hun posities in millimeters bepalen. OCR kan cijfers op een referentie of digitaal meetinstrument lezen. Een analoge meetklok vraagt naaldherkenning en een gekalibreerde schaal, niet alleen OCR.

## Hoe klein het verschil is

Eigen berekening voor een cirkelboog, gemeten tussen twee eindpunten met onderlinge rechte afstand L. De pijlhoogte h is het grootste verschil tussen die rechte verbindingslijn en de boog:

`h = R - sqrt(R² - (L/2)²)`

Rekenkundig stabiele vorm:

`h = (L/2)² / (R + sqrt(R² - (L/2)²))`

Alle maten moeten dezelfde eenheid hebben. Omgekeerd geldt `R = L²/(8h) + h/2` voor een positieve cirkelboog.

| Meetlengte L | Pijlhoogte bij 22 m | Verschil tussen 22 m en 23 m |
| --- | ---: | ---: |
| 100 mm | 0,056818 mm | 0,002470 mm |
| 200 mm | 0,227274 mm | 0,009882 mm |
| 300 mm | 0,511370 mm | 0,022234 mm |
| 400 mm | 0,909110 mm | 0,039528 mm |

Voorbeeld: 400 mm ijzer over 3840 beeldpixels betekent ongeveer 0,104 mm per pixel. Het verschil tussen 22 en 23 meter is in pijlhoogte ongeveer 0,38 pixel. Metingen onder de pixelgrootte kunnen technisch mogelijk zijn, maar dat bewijst geen overeenkomstige fysieke nauwkeurigheid. Lensfouten, onscherpte, een kromme referentie en verkeerde uitlijning blijven bestaan. Extra beeldpixels of meer frames lossen zulke vaste fouten niet vanzelf op.

De hele ronding grof onderscheiden is makkelijker dan plaatselijke slijpfouten betrouwbaar meten. De uiteindelijke app mag pas decimalen en toleranties tonen die op echte ijzers zijn aangetoond.

## Voorgestelde meetopstelling

- Een starre telefoonhouder en een stilstaande, ondersteunde schaats. De camera kijkt loodrecht op het vlak waarin we de lengteronding meten.
- Een gecontroleerde lengtereferentie en referentiegeometrie vlak bij de snijrand en op dezelfde meetdiepte. Een gewone liniaal kan bij een eerste proef helpen, maar is zonder controle geen nauwkeurige rechtheidsreferentie.
- Eerst lensvervorming kalibreren, daarna perspectief en schaal bepalen. Alleen een bekend kaartje ergens in beeld is onvoldoende. Een vlakcorrectie herstelt geen diepteverschil tussen referentie en ijzerrand. OpenCV documenteert camerakalibratie en correctie van lensvervorming [4].
- Vastgelegde lens, resolutie, focus en zoom per kalibratie. Opnieuw controleren na wijzigingen of verplaatsing. Beschikbare camerabediening verschilt per telefoon en opnamewijze; Apple biedt onder meer het vastzetten van focus [5].
- Rustige, diffuse verlichting of een geschikte verlichte achtergrond, met duidelijke randcontrasten. Geen schaduw of reflectie verwarren met staal. Hou rekening met slijpstof, trillingen en beweging.
- Beide snijkanten afzonderlijk kunnen controleren waar de opstelling dat toelaat. Zijdelingse buiging kan bij een scheve camera de waargenomen ronding beïnvloeden.

Een vaste camera is eenvoudig in gebruik maar verdeelt zijn resolutie over het hele ijzer. Een camera op een geleider geeft meer detail per stukje, maar vraagt extra hardware en gecontroleerde koppeling van de deelmetingen. Dat is een eventuele vervolgrichting, geen verborgen vereiste voor Hans' gewenste vaste houder.

## Het scherm en de bediening

De gebruiker kiest een schaats, links of rechts, de slijpmethode en de doelradius in meters. De app controleert de invoer en ondersteunt minimaal een constante lengteradius. Een variabel profiel vraagt later eigen segmenten, overgangen en validatie.

Na kalibratie wijst de gebruiker voor- en achterkant en het te beoordelen glijgedeelte aan. De app toont:

- De gevonden ijzerrand over het camerabeeld, zodat verkeerde randherkenning zichtbaar is.
- De gewenste ronding en een apart, vergroot afwijkingsdiagram in millimeters. De vergrotingsfactor staat erbij; de vergroting mag niet worden verward met de werkelijke vorm.
- Een totaalbeeld én plaatselijke afwijkingen over een vermelde meetlengte. Geen schijnbaar exacte radius uit heel korte, onzekere stukjes.
- De toestand van de meting: bezig, geldig, onvoldoende zicht of opnieuw kalibreren.
- Voor- en nametingen en een vergelijking van links en rechts op dezelfde posities.

De doelboog krijgt een vaste, verklaarde uitlijning. Verschuiven of kantelen van de camera mag de vermeende slijpfout niet veranderen. De software mag het gemeten profiel niet vervormen om het op het doel te laten passen. Veel afvlakken van de meetcurve mag echte vlakke plekken niet verbergen.

Een afwijking is nog geen slijpinstructie. Om materiaalafname voor te stellen moeten we ook de positie van de doelboog, resterende ijzerhoogte en de beperking dat slijpen alleen materiaal verwijdert meenemen. Een dal is niet plaatselijk terug te slijpen tot extra staal. Tot dit is uitgewerkt en getoetst, toont de app alleen vormverschillen, zonder drukadvies of aantallen slijpbewegingen.

## Handmatig en machinaal gebruik

| Onderdeel | Slijpsteen en slijptafel | Slijpmachine |
| --- | --- | --- |
| Gebruik | Nulmeting, slijpen, steen weg, opnieuw meten | Nulmeting, bewerking, machine veilig stilzetten, opnieuw meten |
| Mogelijke blokkade | Tweede ijzer, houder, handen of steen schermen de rand af | Schijf, band, afscherming, koelmiddel of trillingen verstoren zicht |
| Gedrag app | Meting pauzeren bij afdekking; na vrij zicht opnieuw beoordelen | Eerst stilstaande controlemethode; meten tijdens draaien pas na aparte technische toets |
| Montage | Houder buiten de beweging van steen en handen | Houder buiten bewegende delen en uitgeworpen materiaal; afscherming behouden |
| Aansturing | Geen automatische druk- of slagaanwijzingen in eerste versie | Geen automatische machinebesturing in eerste versie |

De modus kiezen maakt een ongeschikte opstelling niet geschikt. Per slijptafel en machine moet blijken dat de meetrand zichtbaar en reproduceerbaar te meten is. Eén camerahoek kan ongeschikt zijn om beide ijzers in een slijptafel te controleren.

## Wat we eerst moeten bewijzen

Start met een meetproef, zonder staal weg te nemen. Vergelijk met een gecontroleerde fysieke rondingsmeter op vastgelegde posities. Meetklokresolutie is niet hetzelfde als nauwkeurigheid. Ook nulstelling, contactafstand, contactvorm, temperatuur en meetkracht tellen mee. EHS beschrijft juist stabiliteit, magneetinvloed en temperatuur als aandachtspunten [6].

Voorgestelde proef:

- Meet bekende referenties en meerdere echte ijzers, waaronder verschillende rondingen en een ijzer met een plaatselijke afwijking.
- Meet elk ijzer bijvoorbeeld tien keer. Verwijder en herplaats tussendoor telefoon en ijzer. Onderzoek ook opnieuw kalibreren en dezelfde opstelling laten staan afzonderlijk.
- Vergelijk zowel het totaalprofiel als lokale vensters met de fysieke meter. Gebruik overeenkomstige meetlengtes en posities.
- Test verkeerde camerahelling, referentie op andere hoogte, reflectie, schaduw, onscherpte, een vervuilde rand, een kromme liniaal, afdekking en beweging.
- Controleer dat de app onbruikbare beelden afwijst. Een oude meting blijft herkenbaar oud en verschijnt nooit als actuele meting.
- Leg per ondersteunde telefoon en opstelling de gevonden afwijking, herhaalbaarheid en onzekerheid vast. Bepaal daarna pas de toegestane fout en wat groen mag worden.

Een voorlopige producteis moet in millimeters over een vermelde meetlengte worden vastgelegd. Alleen ‘22 meter gehaald’ is te vaag. Meer precisie eisen dan de opstelling aantoonbaar levert, is geen bruikbare eis.

## Bestaand voorbeeld en alternatief

[Blade Inspect](https://ronding.app/) beschrijft telefoonmetingen met een liniaal, foto of video en optioneel een geleider. De ontwikkelaar meldt vergelijking met fysieke meetklokken. Ik heb geen eigen metingen of onafhankelijke verificatie van die claim uitgevoerd [7]. Het bestaan van deze app maakt de richting concreet, maar bewijst de nauwkeurigheid van onze vaste-cameraopstelling niet.

Een alternatief is een fysieke rondingsmeter uitlezen en de resultaten op de telefoon tonen. OCR kan daarvoor een digitaal display lezen; een wijzerplaat vraagt andere herkenning. De fysieke meter doet dan de maatvoering. Positie op het ijzer, nulstand, eenheden en meetgeometrie moeten nog steeds bekend zijn. Dit is een mogelijke terugvalroute wanneer de directe beeldmeting onvoldoende blijkt.

## Bouwvolgorde

Eerst een optische meetproef voor de vaste houder. Daarna een meetapp met instelbare radius, kalibratie, herkenbare meetstatus, profielvergelijking en opgeslagen voor- en nametingen. Vervolgens de bediening voor beide slijpmethoden toetsen. Slijpadvies volgt pas na fysieke validatie van zowel de meting als het correctiemodel.

Kies de apptechniek na een cameraproef op de beoogde telefoon. Een webapp is makkelijk te openen; controle over camera-instellingen moet op het apparaat worden aangetoond. Een native app kan extra camerabediening bieden, maar maakt de meetopstelling niet vanzelf nauwkeurig. Verwerk beelden bij voorkeur lokaal en bied export van bronbeeld, meetprofiel en kalibratiegegevens.

## Bronnen

[1] Viking, onderhoud: https://viking.nl/nl/faq/faq-gebruik-en-onderhoud/faq-gebruik-en-onderhoud-schaatsen/

[2] Duosport, schaatsmateriaal: https://www.duosport.nl/schaatsacademie/heeft-kennis-van-schaatsmateriaal/

[3] Schaatsen.nl, interviews met schaatsspecialisten over ronden: https://www.schaatsen.nl/nieuws/4-vragen-over-het-ronden-van-je-schaatsen/

[4] OpenCV, Camera Calibration: https://docs.opencv.org/4.13.0/dc/dbb/tutorial_py_calibration.html

[5] Apple, focus vergrendelen: https://developer.apple.com/documentation/avfoundation/avcapturedevice/setfocusmodelocked(lensposition:completionhandler:)

[6] EHS-StayBent, meetopstelling van rondingsmeter: https://ehs-staybent.com/products/staybent-radius-bend-gauge

[7] Blade Inspect, beschrijving door de ontwikkelaar: https://ronding.app/
