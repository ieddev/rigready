# Handleiding RigReady

Je hebt nodig: je set, een USB-kabel naar de computer en een antenne of dummyload.

## Starten

RigReady opent in een eigen venster. Lukt dat niet, dan opent het in de browser; op Windows kun je daar ook zelf voor kiezen via
het Startmenu (*RigReady (in de browser)*). Rechtsboven kies je Nederlands, Engels of Duits. Licht of donker volgt je systeem.
Wil je eerst kijken zonder set, kies dan *RigReady (voorbeeld zonder set)* in het Startmenu, of typ op Linux `rigready --demo`.
Het voorbeeld zoekt nooit naar je eigen set. Bovenaan staat dan steeds een oranje balk; met *Zoek mijn echte set* ga je naar het gewone RigReady.

Op Linux heb je het `.deb`-bestand nodig. De Windows-versie start daar soms ook, via Wine, maar vindt je set dan niet; RigReady meldt dat
bovenaan het scherm.

## 1 Doel

Kies eerst wat je wilt doen en daarna met welk programma. In deze versie: FT8 of FT4 met WSJT-X, JTDX, MSHV,
WS (heette eerst WSJT-X Improved) of WSJT-Z. Je ziet welke op deze computer staan. De keuzes met *later* erbij werken nog niet. Een ander programma kiezen kan altijd: klik
bovenaan op *Doel*. WSJT-X en WSJT-Z bewaren hun instellingen op dezelfde plek; wat je in de een invult, geldt dus ook in de ander.
Op Windows zoekt RigReady op de gebruikelijke plekken en via de snelkoppelingen op je bureaublad en in het Startmenu. Staat er *niet gevonden*
terwijl je het programma wel hebt, start het dan even of kies het gewoon: de rest werkt hetzelfde. MSHV heeft geen vaste map.
Heb je het programma nog niet, klik dan op *Downloaden* achter *niet gevonden*: de downloadpagina van de maker opent in je browser. Je kiest het programma
daarmee nog niet; dat doe je door op de rest van het vak te klikken.

Voor **JS8** kies je JS8Call. Voor **Hell, PSK en RTTY** (en de andere digitale modes) kies je Fldigi. Je set staat daarvoor net als bij FT8 in
USB met geluid van de computer, dus RigReady kijkt dezelfde menu's na.

Voor **KOGGE** kies je KOGGE Chat, een programma om met vrije tekst te chatten. Het is een Windows-programma en nog een bèta. Op Linux draait het in Wine. Ook hiervoor kijkt
RigReady dezelfde menu's na als voor FT8. Het versienummer in de naam van het bestand verandert, daarom gaat de link naar de downloadpagina.

Voor **SSTV** kies je op Windows MMSSTV of YONIQ, en op Linux QSSTV. YONIQ wordt meestal over MMSSTV heen
geïnstalleerd. RigReady ziet dan alleen YONIQ. Kies je een ander doel, dan blijft de gevonden set staan, maar begin je weer bij de menu's
en de tests: die zijn per doel anders.

Voor **Packet** (chatten, BBS en APRS) kies je AX25Chat, op Windows of Linux. Heb je het nog niet, dan staat er een link naar de downloadpagina.
AX25Chat op een Raspberry Pi stel je op de Pi zelf in; daar is RigReady niet voor.

## 2 Koppeling

De poort van je set kan maar door één programma tegelijk gebruikt worden. Draait er een programma dat de poort kan bezetten, zoals
Ham Radio Deluxe, dan noemt RigReady het. Sluit dat eerst. RigReady sluit nooit zelf een programma.

**Alleen je FT8-programma** is de eenvoudigste keuze. Gebruik je **Ham Radio Deluxe** (HRD, alleen op Windows), dan houdt HRD de poort en
loopt je FT8-programma via HRD. RigReady doet stap 3 tot en met 5 wel zelf, met HRD dicht: zo kan het je menu's lezen en veilig testen. Op de
laatste pagina open je HRD.

**AX25Chat** kan niet via HRD: het bestuurt de set zelf, met Hamlib. Staat AX25Chat nog open, dan noemt RigReady het. Sluit het voordat je zoekt.

**JS8Call** kan ook via HRD. **Fldigi** niet, maar wel via **flrig**. Met *flrig* stel je flrig samen met Fldigi nieuw in;
houd het dan dicht tot de laatste pagina. *Alleen Fldigi* is eenvoudiger.

**flrig of CAT4OM werkt al?** Kies *Via flrig, dat al werkt* of *Via CAT4OM, dat al werkt*. Dan blijft dat programma open. Zie
*Via flrig of CAT4OM, dat al werkt* verderop.

**KOGGE Chat** kan niet via HRD: het bestuurt de set zelf en houdt de COM-poort bezet zolang het draait. Sluit het voordat je zoekt.

**MMSSTV** kan ook via HRD. **YONIQ** niet: dat bestuurt de set via OmniRig, en OmniRig wil de poort voor zichzelf. Gebruik dus niet OmniRig en
HRD tegelijk.

## 3 Zoek mijn set

Zet de set aan en sluit een antenne of dummyload aan: sommige sets zenden heel even als een programma de poort opent. RigReady
probeert de bekende sets en snelheden op elke USB-poort (op Windows ook op een ingebouwde COM-poort) en stopt na anderhalve minuut. Daarna zie je de set, de poort, de
snelheid en de geluidskaart. Hangen er meer sets aan, dan kies je er één.

- **Poort is bezet:** sluit het genoemde programma en klik op *Opnieuw zoeken*.
- **Interface zonder set (SCU-17):** een SCU-17 heeft dezelfde USB-chip als een FT-991A. RigReady kan pas aan het uitblijven van antwoord merken dat er geen set aan
  hangt. Daarom probeert het de poorten om de beurt, zodat je set niet hoeft te wachten. Je mag de interface aangesloten laten.
- **Genoeg, ga verder:** is je set al gevonden terwijl RigReady nog andere poorten probeert, dan hoef je daar niet op te wachten.
- **Poort reageert niet:** een USB-apparaat hield het zoeken op, en RigReady sloeg het over. Is het je set niet, trek het dan los en zoek opnieuw.
- **Yaesu HRI-200 (WIRES-X):** RigReady herkent dit kastje aan zijn naam en stuurt er niets naartoe, want er hangt een andere set aan. Je mag het aangesloten laten.
- **Geen set gevonden:** je ziet wat er wel gevonden is. Kijk of de set aan staat en of de driver geïnstalleerd is.
- **Alleen een geluidskaart (SignaLink):** een SignaLink regelt het geluid en het zenden, maar niet de besturing (CAT). Sluit ook de CAT-kabel van je set aan.
  Die mag op Windows ook in een ingebouwde COM-poort. Zonder CAT stelt RigReady je set niet in; het zegt dan wel hoe je WSJT-X, JTDX, JS8Call of MSHV
  toch gebruikt.
- **Bekijk wat we geprobeerd hebben:** hier staat elke poging, met het antwoord van je set of van de computer. Handig om mee te sturen.
- **Er ging iets mis in RigReady zelf:** een fout van ons, niet van je set. Klik op *Stuur de gegevens*; dan kunnen we het oplossen.
- **Welke set is het?** De FT-817, 818, 857 en 897 geven de computer hetzelfde antwoord. Kies zelf welke je hebt. Zulke sets hebben geen eigen
  USB; je hebt er een interface met CAT en geluid voor nodig, zoals een SCU-17.
- **Yaesu FT-710:** aansluiten en instellen staat bij *Yaesu FT-710* verderop.
- **Yaesu FTDX101D en FTDX101MP:** aansluiten en instellen staat bij *Yaesu FTDX101D en FTDX101MP* verderop.
- **Icom IC-7300MK2:** aansluiten en instellen staat bij *Icom IC-7300MK2* verderop.
- **Icom IC-7610:** aansluiten en instellen staat bij *Icom IC-7610* verderop.
- **Xiegu G90:** heeft geen eigen USB; lees *Xiegu G90* verderop voordat je de kabel aansluit.
- **DigiRig:** RigReady ziet de DigiRig, maar niet welke set eraan hangt. Een FT-817, 818, 857 of 897 met CAT-kabel kies je zelf, zie *Een FT-817, 818, 857 of 897 aan een
  DigiRig of microHAM*. Voor packet en SSTV kies je de set zelf, zie *Een set zonder CAT aan een
  DigiRig*. Een set die alleen FM doet, is niet geschikt voor FT8 op de gebruikelijke frequenties.
- **AIOC:** ook die ziet RigReady, maar niet welke portofoon eraan hangt. RigReady probeert er geen CAT op, want daar kan de portofoon kort van gaan zenden.
  Kies packet en wijs je set zelf aan, zie *Een portofoon aan een AIOC*.
- **Waarschijnlijk van deze set:** Windows vertelde niet bij welke set de geluidskaart hoort. Het is de enige, dus het klopt bijna altijd.
  Heeft je set een losse kabel voor de besturing, dan kun je bij meer geluidskaarten zelf de goede kiezen.
- **Zendt je interface zelf, zoals een SignaLink?** RigReady vraagt dit als je set een losse kabel voor de besturing heeft. Een SignaLink zet de set op zenden
  zodra er geluid uit de computer komt, maar ziet er voor de computer uit als een gewone geluidskaart. Kies *Ja* bij een SignaLink of een andere interface die op
  geluid zendt: de test speelt dan alleen de toon af, en je programma krijgt PTT op VOX, of in MSHV op *PTT OFF*. De frequentie loopt gewoon via CAT, behalve bij
  MMSSTV en YONIQ: die gebruiken CAT ook om te zenden, dus daar blijft CAT uit. Weet je het niet, kies dan *Nee*; je kunt het later veranderen.
  Voor AX25Chat vraagt RigReady dit niet, want dat kan CAT niet alleen voor de frequentie gebruiken.

### Zelf je set en poort kiezen

RigReady zoekt altijd eerst zelf. Vindt het niets, dan staat onder de melding *Ik weet zelf welke set en poort het is*. Kies daar je set en de poort, en klik op *Probeer deze set*.
RigReady probeert dan alleen die poort, met alle snelheden die bij de set horen.

- **Weet je de poort niet zeker?** Probeer er dan niet zomaar een: op een verkeerde poort kan een set heel even zenden. Sluit eerst een antenne of dummyload aan. Op Windows zie je de
  poorten in Apparaatbeheer: trek de kabel los en kijk welke verdwijnt.
- **Welke sets:** alle sets die RigReady kent, en daarnaast sets van Kenwood (zoals TS-480, TS-590 en TS-890), Elecraft (K2, K3, K4, KX2, KX3), Icom (zoals IC-7000, IC-7700 en IC-7800) en Xiegu. Ze werken via Hamlib.
- **Welke niet:** sets die RigReady niet veilig kan laten zenden en weer stoppen, zoals de IC-706, IC-718, IC-756PRO en oudere Yaesu's. Mis je een set, klik dan op *Vraag ons om hulp*.
- **DigiRig, microHAM en andere virtuele poorten:** daar blijft RTS uit, omdat de set daardoor kan gaan zenden.
- **Icom en Xiegu:** het CI-V-adres moet nog dat van de fabriek zijn.
- **Menu's:** van een set die RigReady nog niet kent, kan het de menu's niet nakijken.
- **Geen datamode:** kent Hamlib bij jouw set geen datamode, dan staat op de kaart *Mode: None*. Je zet de set dan zelf in USB.

Geprobeerd met nagebootste sets (TS-590SG, IC-7000, FT-991A en FT-857), nog niet met een echte.

## 4 Menu's

RigReady leest de menu's uit die voor FT8, SSTV of packet tellen. Wat anders moet, staat bovenaan in oranje, met de reden erbij. Pas het aan op je
set en klik op *Opnieuw uitlezen*. *Uit de handleiding* betekent: nog niet vergeleken met een echte set.

RigReady verandert zelf geen menu's. Eén uitzondering zit in Hamlib, het hulpprogramma dat ook in WSJT-X zit: bij de FT-991 en
FT-991A zet dat menu 032 CAT TOT op 100 ms.

Sommige menu's kan de computer niet uitlezen, zoals bij de FT-817, 818, 857 en 897. Dan staat er *zelf nakijken*. Kijk ze na op de set voordat je test.
Bij *Test besturing* zie je wel of DIG MODE (menu 26 van de FT-817 en 818, menu 038 van de FT-897) goed staat: er hoort *DIG (USER-U)* te staan, niet *DIG (RTTY)*.

### Knoppen buiten het menu

Ook knoppen op het scherm of het front van je set tellen mee. RigReady leest ze uit bij de FT-991, FT-991A, FTDX3000, FT-710, FTDX101D/MP, IC-7300, IC-7300MK2, IC-7610 en IC-9700, en voor FT8 en andere programma's in SSB alleen als de set op
DATA-USB, DATA-LSB, USB-D of LSB-D staat. Staat hij anders, dan vraagt RigReady om dat eerst te doen. RigReady verandert ze niet.
Voor packet en SSTV in FM-D leest RigReady bij de IC-9700 een eigen lijst: FILTER op FIL1, en TSQL, TONE, DUP, NR, AN en VOX uit. P.AMP, ATT en MONI zijn vrij.
Met TSQL aan ontvang je geen packet, en met DUP aan zend je op een andere frequentie. Bij de andere sets worden de knoppen voor FM nog niet uitgelezen. Geeft je set op een knop geen antwoord, dan staat er *zelf nakijken*.

| Yaesu | Icom | Advies | Waarom |
|---|---|---|---|
| WIDTH | FILTER (BW) | 3000 Hz (Icom en FT-710: of breder, FTDX3000: 2400 Hz) | Smaller laat stations weg. Mag even, als één sterk station je stoort |
| R.FIL (FTDX101) | | 3 kHz of 12 kHz | Zit vóór WIDTH; smaller laat stations weg |
| NAR | | OFF | Zet een smal filter aan |
| DNR | NR | OFF | Ruisonderdrukking voor spraak vervormt digitale signalen |
| DNF | AN (auto notch) | OFF | Ziet een digitaal signaal als fluittoon en haalt het weg |
| NOTCH | MN (manual notch) | OFF | Haalt een stukje uit de ontvangst |
| CONTOUR | | OFF | Kleurt het geluid voor spraak |
| PROC | | OFF | Maakt je signaal breed en vervormd |
| VOX | VOX | OFF | Anders kan de set vanzelf gaan zenden bij elk geluid |
| MIC EQ | | OFF | Toonregeling voor de microfoon |
| NB | NB | vrij, liefst uit | Helpt alleen bij tikkende storing |
| AGC | AGC | vrij, liefst FAST | Na een sterk station hoor je de zwakke snel weer |
| IPO | P.AMP | vrij | Voorversterker: laag op HF meestal niet nodig, hoger en op VHF/UHF kan hij helpen |
| ATT | ATT | vrij, normaal uit | Alleen aan als sterke stations de ontvanger oversturen |
| MONI | MONI | vrij | Aan: je hoort zelf wat je uitzendt |

Waar je ze vindt, staat er in RigReady klein boven. Op de FT-991(A) zitten ze achter *F(M-LIST)*. Op de IC-7300 en IC-9700 hebben NB, NR en NOTCH een eigen toets (NOTCH wisselt
tussen AN, MN en uit). De rest zit achter *FUNCTION*. Op de FT-710 hebben DNR, NAR, NB en VOX een eigen
toets; DNF, AGC, IPO en ATT staan onderaan op het scherm. Op de FTDX101 zijn WIDTH, NOTCH en CONTOUR
draaiknoppen, hebben DNR, DNF, NB, MONI en VOX een eigen toets, en staan ATT, IPO, R.FIL en AGC onderaan op het scherm. Op de IC-7610 hebben NR en NB een eigen toets, staan NOTCH en MONI op het scherm achter *MENU*, en zitten ATT, P.AMP, AGC en VOX bij de *Multi-function*-toetsen op het scherm. COMP staat er bij Icom niet bij: die is in USB-D niet te schakelen. Voor de filterbreedte op de Icom houd je het filterpictogram (FIL) een seconde aan en kies je *BW*.

### Gegevens van ied.nl

Welke menu's tellen en met welke snelheid een set bij anderen werkte, haalt RigReady bij het starten en daarna elke dag op van ied.nl. Zo kan er een
set of menu bij komen zonder nieuwe versie. Zonder internet gebruikt het de laatst opgehaalde of de ingebouwde lijst. Bij het ophalen gaan alleen de versie, Windows of
Linux en een willekeurig nummer mee, om te tellen hoeveel mensen RigReady gebruiken. Bij *Over* zie je welke lijst je hebt.

## 5 Testen

1. **Besturing** leest de frequentie en de mode. Voor FT8 moet de set op USB-D (Icom) of DATA-USB (Yaesu) staan.
   Voor SSTV hangt het van de band af: LSB-D of DATA-LSB op 80 en 40 meter, USB-D of DATA-USB op de hogere HF-banden, en vanaf 28 MHz mag
   ook FM-D of DATA-FM (op 144,500 MHz is dat gebruikelijk).
   Voor packet is het FM-D of DATA-FM op 2 m en 70 cm (PKT op een FT-817, 818, 857 of 897), en USB-D of DATA-USB op HF.
2. **Ontvangen** luistert 10 seconden. Het niveau is ongeveer dat van de meter in WSJT-X. Van 15 tot 70 dB is goed; rond 30 dB met
   alleen ruis is het mooist. In FM met de squelch open (packet, SSTV op 2 m) is de ruis veel harder: daar is tot 76 dB goed.
   Daarboven werkt het nog, maar is er weinig ruimte voor sterke stations; vanaf 80 dB, of als het geluid telkens tegen de grens
   zit, is het te hard. Zet dan eerst het niveau in het menu van je set lager (bij een Yaesu vaak DATA OUT LEVEL). Staat dat al laag, zet dan in
   Windows het invoervolume lager: Windows+R, `mmsys.cpl`, tabblad *Opnemen*, dubbelklik op de geluidskaart van je set, tabblad *Niveaus*.
3. **Zenden** laat de set 2 seconden zenden met een toon van 1500 Hz, op de frequentie waar hij staat. Dat kan alleen als je het vinkje zet,
   de set in de goede mode staat, de frequentie in een amateurband ligt en er een geluidskaart is. De opdracht om te stoppen wordt
   vooraf al meegegeven, dus de set stopt ook als RigReady halverwege wordt afgesloten. Zie je de melding dat we niet zeker weten of
   de set gestopt is, kijk dan op de set en zet hem zo nodig uit.
   Valt de besturing weg tijdens het zenden, dan stopt RigReady de toon en geeft het nog eens de opdracht om te stoppen. De toon duurt nooit langer dan 8 seconden.
   Een oorzaak kan hoogfrequent op de kabels zijn: probeer minder vermogen, een dummyload of een ferrietkern om de CAT-kabel. Zendt je interface zelf zodra er
   geluid komt, zoals een SignaLink, antwoord dan in stap 3 *Ja* op die vraag.
   Heb je daar *Ja* gekozen, dan speelt RigReady alleen 2 seconden de toon af en stuurt het geen opdracht om te zenden. Daarna vraagt het je set of hij gestopt is.
   Zendt de set niet, kijk dan naar het PTT-lampje van de interface: blijft het uit, dan komt er te weinig geluid uit de computer; brandt het wel, kijk dan naar de
   kabel naar de set en de draadbruggen. Zendt hij zonder vermogen, draai dan de TX-knop van de interface verder open.
   De toon is ongeveer even hard als het geluid van Fldigi. Zendt de set zonder vermogen, zet dan in Windows het uitvoervolume van de geluidskaart
   hoger (Windows+R, `mmsys.cpl`, tabblad *Afspelen*, dubbelklik op de geluidskaart van je set, tabblad *Niveaus*) en kijk in de Volumemixer of RigReady
   niet zacht of gedempt staat. Bij de test mag de ALC-meter uitslaan. Bij de FT-991(A), FTDX3000, IC-7300 en IC-9700 leest RigReady tijdens het zenden ook de vermogensmeter en de ALC. De stand van de vermogensmeter
   staat bij de uitslag, en alles gaat mee in het logboek als je een probleem meldt.
   Zie je zelf geen vermogen en RigReady wel, kijk dan of de meter op je set op PO staat, en bij een losse meter of hij op de goede antenneaansluiting zit.
   **FT-991 en FT-991A:** blijft de ALC in DATA-USB op nul en komt er weinig of geen vermogen, terwijl het in gewoon USB wel werkt, zet dan *DT GAIN* hoger: knop
   *F (M-LIST)*, met *FWD* of *BACK* naar *DT GAIN* bladeren, op *DT GAIN* tikken en draaien aan *MULTI*. Dat is het ingangsniveau in DATA. RigReady kan het niet uitlezen. Draai tot de ALC net beweegt.
   Staat er een eindtrap achter je set, zet die dan tijdens de test op stand-by. Stel het zendniveau daarna af in het programma dat je gaat gebruiken.

### Audioverbeteringen in Windows

Windows kan het geluid zelf bewerken, in Windows 11 bijvoorbeeld met Voice Clarity. Dat is bedoeld voor spraak en muziek en kan het signaal van je set
heel zacht maken of laten wegvallen. Bij FT8 en FT4 merk je dat niet altijd: sterke stations komen gewoon binnen, terwijl je zwakke stations mist.

RigReady leest op Windows of Audioverbeteringen uit staan voor de geluidskaart van je set. Staan ze aan, of heb je er nooit iets gekozen, dan zie je in stap 5
en op de kaart een waarschuwing, ook als het niveau goed is. Met *Invoer in Windows openen* en *Uitvoer in Windows openen* ga je naar het scherm van je geluidskaart (lukt dat niet, dan naar *Geluid*); met *Kijk opnieuw* leest RigReady
de stand nog eens. Zet Audioverbeteringen eerst uit en regel daarna pas het niveau: dat kan zonder het filter veel hoger zijn. Vindt RigReady
geen filter bij je geluidskaart, dan zie je geen waarschuwing. Zo heeft de microfoon in Windows 11 23H2 de keuze vaak niet; vanaf 24H2 hoort Voice Clarity bij
Windows. Op Linux speelt dit niet.

Zet het uit voor de geluidskaart van je set, bij de invoer (ontvangen) en bij de uitvoer (zenden):

- **Windows 11:** *Instellingen*, *Systeem*, *Geluid*. Klik bij *Invoer* op de geluidskaart van je set, vaak *USB Audio CODEC*, en zet *Audioverbeteringen*
  op uit. Doe bij *Uitvoer* hetzelfde.
- **Windows 10 en 11:** druk op Windows+R, typ `mmsys.cpl` en druk op Enter. Dubbelklik op het tabblad *Opnemen* op de geluidskaart van je set. Zet op het tabblad
  *Verbeteringen* of *Geavanceerd* de verbeteringen uit. Doe op het tabblad *Afspelen* hetzelfde. Zie je zo'n keuze niet, dan heeft deze kaart geen verbeteringen.

Test daarna opnieuw. RigReady verandert deze instelling niet zelf. Steek je de set in een andere USB-poort, kijk het dan opnieuw na: Windows ziet hem vaak als een
nieuwe geluidskaart en zet Audioverbeteringen weer aan.

### Tests overslaan

Je mag tests overslaan. De kaart zegt dan wat nog niet getest is. Zond je set wel, maar klikte je nog geen antwoord aan bij *Ging je set zenden?*, dan staat
die vraag ook op de kaart. Zonder antwoord telt de zendtest niet en kun je niet delen.

### Delen wat werkte

Zag je de set zenden met vermogen, dan staat bij FT8 en SSTV bovenaan *Je … werkt!*, met de knop *Deel mijn …* en wat er wel en niet meegaat. Er gaat niets
weg voordat je op die knop klikt, en overslaan mag. Zijn alle tests goed, dan gaat RigReady na het delen door naar stap 6, met het bedankje bovenaan.
*Bekijk wat we meesturen* laat alles zien: set, snelheid, mode, geluidskaart, USB-chip zonder serienummer, uitgelezen menustanden, je programma, versies en het willekeurige
nummer. Daar kun je ook de firmware van je set invullen; dan gaat die ook mee. Bij packet zegt
RigReady alleen dat je set werkt: AX25Chat vraagt daar zelf om het delen, bovenaan het tabblad *Set*, en ook daar gaat er pas iets weg na je klik.

**Op de deelnemerslijst.** Boven de deelknop staat een leeg veld voor je roepnaam. Vul je die in, dan komt hij met je set op de lijst met
deelnemers op ied.nl te staan, voor iedereen te lezen, nadat de maker hem heeft nagekeken. Laat je het veld leeg, dan gaat je roepnaam niet mee en telt je
test net zo goed. `/P` en dergelijke laat RigReady weg. RigReady bewaart je roepnaam niet; bij een volgende set vul je hem opnieuw in. Deelde je al
eerder, of wil je van de lijst af, stuur dan een berichtje via het contactformulier op ied.nl.

**Overgeslagen?** Dan vraagt RigReady het bij de volgende start nog één keer, bij stap 1. Met *Deel mijn …* gaat weg wat er de vorige keer werkte, zonder
opnieuw te testen. Na *Nee, bedankt*, of als je RigReady sluit, komt de vraag voor die test niet terug. Tot die tijd staat het resultaat alleen op je eigen computer.

**Geen antwoord van ied.nl.** RigReady wacht 45 seconden. Komt er dan geen antwoord, dan is het waarschijnlijk wel aangekomen, en dat staat er ook. Nog eens delen
mag: je telt maar één keer mee. Staat er *Delen lukte niet*, dan was er geen verbinding of weigerde de server het; probeer het later nog eens.

**Nog eens testen.** Leest een nieuwere versie meer menu's uit van een set die je eerder deelde, dan vraagt RigReady bij stap 1 één keer of je nog
eens wilt testen. Met *Nog eens testen* staan je doel en programma al klaar; delen doe je daarna weer zelf. Na *Nu niet* komt de vraag niet terug, tot een latere
versie er weer menu's bij leest. Welke set je deelde, onthoudt RigReady alleen op je eigen computer.

## 6 Klaar

De kaart gebruikt dezelfde woorden als het programma dat je koos (*File*, *Settings*). De meeste waarden kies je daar uit een lijst. Met *Afdrukken of bewaren
als PDF* bewaar je de kaart. Sluit RigReady voordat je in je programma op *Test CAT* klikt.

MSHV werkt anders: daar vul je twee schermen uit het menu *Options* in, en de volgorde telt. De poort kies je als laatste. De kaart voor
MSHV komt uit de broncode van dat programma en is nog niet met een echte set getest; dat staat er ook bij.

Op Linux heet de poort bijvoorbeeld `/dev/ttyUSB0`. Dat nummer kan veranderen als je de kabel opnieuw aansluit; de kaart noemt daarom ook de vaste naam.

Kreeg je met *Ja, met vermogen* een geslaagde zendtest, dan staat onder de kaart *Test klaar? Zo ga je de lucht in*: dummyload los en antenne aansluiten (nooit terwijl
de set zendt), het vermogen terugzetten, een eindtrap pas weer aan als alles zonder werkt, en in je programma kijken of ontvangen en zenden goed gaan.

### JS8Call

Alles staat in *File*, *Settings*. Het tabblad *Radio* heeft zelf twee tabbladen: *CAT Control* voor de poort en *Rig Options* voor het zenden.

- **PTT Method** op CAT laat de set zenden via de USB-kabel. **Mode** op Data/Pkt zet de set in USB-D of DATA-USB. **Split Operation** op Fake It
  verschuift de frequentie iets bij het zenden, zodat de toon altijd goed in het filter valt.
- **Modulation Soundcard** op het tabblad *Audio* is de geluidskaart van je set. De andere geluidskaarten op dat tabblad laat je staan.
- **Klok:** die van je computer mag hoogstens 2 seconden afwijken.
- **Frequenties:** onder meer 3,578, 7,078, 10,130, 14,078, 28,078, 50,318 en 144,178 MHz.
- **Zendniveau:** de schuif helemaal rechts in het hoofdvenster heeft geen naam. JS8Call zendt lang achter elkaar, dus gebruik hoogstens het
  halve vermogen.

Gebruik JS8Call en WSJT-X niet tegelijk op dezelfde set. De kaart komt uit de broncode van JS8Call 3.0.3 en is nog niet met een echte set getest.

### Fldigi: Hell, PSK, RTTY

Alles staat in *Configure*, *Config Dialog*. Links staat een lijst met pagina's. Klik aan het eind op *Save*.

- **Rig** kies je als eerste, want Fldigi vult daarna zelf waarden in. Achter de naam staat nog of Hamlib de set goed kent, zoals *(Stable)*.
- **PTT via Hamlib command** laat de set zenden via de USB-kabel.
- **RTS/CTS flow control** staat aan bij sets die daarop wachten, zoals de FT-991A. Antwoordde je set alleen zonder, dan staat op de kaart *RTS +12* aan.
  Bij Icom blijven *RTS +12* en *DTR +12* uit: staat het menu USB SEND op RTS of DTR, dan zou de set anders meteen zenden.
- **Sideband** op Rig mode: Fldigi neemt van de set over of het USB of LSB is.
- **Use Hamlib** en daarna *Initialize* maakt de verbinding. Is *Initialize* grijs, dan is het gelukt. Verdwijnt het vinkje, dan niet.
- **Capture** en **Playback** zijn de geluidskaart van je set.

Fldigi zet de mode van je set niet om. Kies zelf USB-D of DATA-USB, op elke band.

**Hell 105** heet in Fldigi *FSK Hell-105* en staat in *Op Mode*, *Hell*. Beide stations moeten USB gebruiken, anders klopt het beeld niet. Kijk
voor andere Hell-stations rond 14,063 MHz, en verder op 3,578 tot 3,586, 7,080 tot 7,090 en 10,137 tot 10,144 MHz. Het zendniveau in dB regel je
rechtsonder in het hoofdvenster.

### Fldigi via flrig

flrig is een gratis programma van dezelfde maker. Het houdt de poort van je set, en Fldigi vraagt flrig om de frequentie en om te zenden.

- **Rig, poort, Baud:** kies eerst de set. Staat de poort er niet bij, klik dan op *Update*. Daarna klik je op *Init*.
- **RTS +12 v** en **DTR +12 v:** flrig zet die bij onder meer de IC-9700 en IC-705 zelf aan. Zet ze uit: staat het menu USB SEND op RTS of DTR, dan
  zou de set meteen gaan zenden.
- **PTT on CAT Serial Port: CAT** (tabblad *PTT-Generic*) laat de set zenden via de USB-kabel.
- **Use Hamlib** in Fldigi moet uit, anders willen twee programma's dezelfde poort.
- **Addr** en **Port** (127.0.0.1 en 12345) staan al goed als flrig op dezelfde computer draait.

**flrig verandert zelf menu's.** Bij het verbinden zet het de instellingen voor VOX (zenden op je stem) op zijn eigen waarden, onder meer de VOX-vertraging
van de IC-7300 en menu 142 van de FT-991A. RigReady doet dat nooit. Gebruik je VOX, kijk die instellingen daarna dan na.

De kaarten voor Fldigi en flrig zijn geprobeerd met een nagebootste IC-7300 en FT-991A, nog niet met een echte set.

### KOGGE Chat

Alles staat in *Instellingen*, bij *Transceiver* en *Audio*.

- **Merk en Model** kies je als eerste; KOGGE Chat vult dan zelf al een deel in. Staat je set er niet bij, dan kan het via Hamlib (rigctld). Daar helpt
  RigReady nog niet mee.
- **COM-poort, Baudrate en CI-V-adres** (alleen Icom) vergelijk je met de kaart. De baudrate moet gelijk zijn aan die van je set. Op de kaart staat het CI-V-adres van de fabriek, 94 voor de IC-7300 en A2
  voor de IC-9700. Heb je het op je set veranderd, vul dan dat adres in.
- **PTT-methode** op CAT-commando laat de set zenden via de USB-kabel.
- **Audio-ingang en Audio-uitgang** zijn de geluidskaart van je set, niet die van je laptop.
- **Data-mode (USB-D / DATA-U)** hoort aan te staan. Je set staat op USB-D of DATA-USB, op alle banden, ook op 2 m en 70 cm.
- **Frequenties:** onder meer 3,581, 7,051, 10,133, 14,083, 28,083, 50,320, 144,180 en 432,070 MHz. Je zendt 1000 tot 1480 Hz daarboven.
- **Vermogen:** begin met 5 tot 10 watt.

**Op Linux** draait KOGGE Chat in Wine. RigReady zelf gebruik je daar gewoon als Linux-programma, niet in Wine.

- **COM-poort:** Wine geeft de poorten eigen nummers. `/dev/ttyUSB0` heet daar bijvoorbeeld COM33 of COM2. RigReady leest dat nummer bij Wine en zet het op de kaart.
- **Wine kent de poort nog niet:** Wine deelt de nummers alleen uit als het start. Sluit de set aan, open KOGGE Chat, sluit het weer en klik in RigReady op Terug en weer op Verder.
- **Het nummer wisselt:** Wine telt de poorten als het start. Sluit je bijvoorbeeld een DigiRig aan of haal je hem los, dan kan je set een ander
  nummer krijgen. Kijk dan opnieuw op de kaart.
- **Twee nummers op de kaart** (COM1 / COM34): in Wine is dan al een nummer vastgezet. Allebei werken ze, kies er één.
- **Het nummer vastzetten** kan ook, als je dat wilt. Zoek met `ls /dev/serial/by-id/` de naam van je set op en geef hem een vast nummer dat nog
  vrij is, bijvoorbeeld COM50. Vul op de plek van `usb-...` die naam in. Sluit eerst alle programma's in Wine.
  ```
  wine reg add 'HKLM\Software\Wine\Ports' /v COM50 /d /dev/serial/by-id/usb-... /f
  ```
  Gebruik hier niet `/dev/ttyUSB0`: die naam kan later van een ander apparaat zijn, bijvoorbeeld je DigiRig. Wacht dan een paar tellen, zodat Wine zelf ook stopt. Open KOGGE Chat en kies COM50. RigReady zet dat nummer dan ook op de kaart. Met `wine reg delete 'HKLM\Software\Wine\Ports' /v COM50 /f` maak je het ongedaan.
- **Andere map:** RigReady kijkt in `~/.wine`, of in de map van `WINEPREFIX`. Gebruik je een andere map, zoek het nummer dan zelf op met `ls -l <map>/dosdevices`.
- **Geluidskaart:** in Wine zie je de namen uit de geluidsinstellingen van Linux. RigReady zoekt die op en zet ze op de kaart.
  Kies die naam, niet *Windows-standaard* of *PulseAudio*: die volgen de standaard van Linux, en die kan veranderen als je bijvoorbeeld een DigiRig aansluit.
  Kies ook niet de naam met *Monitor* ervoor: dat is het geluid dat de computer zelf naar die kaart stuurt. Kijk de keuze na als je een geluidskaart hebt aangesloten of losgehaald.
- **Geluidskaart staat er niet bij:** dan biedt Linux hem niet aan. Vaak houdt een ander programma voor je set hem bezet; RigReady noemt dat als het dat ziet. Anders staat zijn profiel uit: open PulseAudio-volumeregeling (`pavucontrol`), tabblad *Configuratie*, en kies een profiel met uitvoer én invoer. Open KOGGE Chat daarna opnieuw.

Ontvangen en zenden met KOGGE Chat in Wine werkt; dat is getest met een IC-7300.

In het bestand met instellingen van KOGGE Chat kunnen wachtwoorden staan. RigReady opent dat bestand niet; je vult alles zelf in. De maker van KOGGE Chat
heeft het getest met de IC-7300 en de IC-9700.

### SSTV met MMSSTV

Alles staat in *Option*, *Setup MMSSTV*. Op het tabblad *TX* blijft *Port* op NONE en klik je op *Radio command*. Kies daar eerst het merk in
de lijst onderaan: MMSSTV vult dan zelf de opdrachten in en verandert *xx*. Vul daarna pas de rest in.

- **xx** (Icom) is het CI-V-adres. Op de kaart staat de fabrieksinstelling, 94 voor de IC-7300 en A2 voor de IC-9700. *Scan addr.* zoekt niet zo ver;
  laat dat uit.
- **Baud:** de lijst houdt altijd op bij 19200, op elke Windows-versie. Een hogere snelheid, zoals 115200, typ je zelf in het vakje. MMSSTV onthoudt
  die en toont hem daarna.
  Verlaag liever niet de snelheid op de set: WSJT-X, JTDX, AX25Chat en andere programma's op die pc staan op de oude snelheid en vinden de set dan
  niet meer. Wil je toch 19200 gebruiken, zet bij de IC-7300 *MENU > SET > Connectors > CI-V > CI-V USB Baud Rate* dan op Auto. Volgens Icom volgt de set
  daarmee de snelheid van het programma. Controleer daarna ook je andere programma's.
- **Welke Baud Rate op de set?** Voor de USB-kabel telt *CI-V USB Baud Rate*. *CI-V Baud Rate* is voor de aansluiting [REMOTE] en *CI-V DATA Baud Rate*
  (IC-9700) voor de aansluiting [DATA]. Dat die laatste niet hoger gaat dan 19200, maakt voor USB dus niet uit.
- **DTR/RTS: PTT** staat bij Icom aan. Anders houdt MMSSTV RTS altijd aan, en kan de set gaan zenden als het menu USB SEND op RTS staat. Bij Yaesu
  staat het uit, omdat de set RTS nodig kan hebben om te antwoorden.
- **VFO polling** staat bij de FT-991A op NONE. MMSSTV leest de frequentie van deze set verkeerd en zou bijvoorbeeld 1,423 MHz tonen in plaats van 14,230.

De mode zet je zelf op de set. MMSSTV verandert die niet.

### SSTV met YONIQ

Installeer OmniRig en vul dat eerst in, op het tabblad *RIG 1*. Zet daarna in YONIQ op het tabblad *TX* het vinkje bij *Omni-Rig*. De
geheugens M1 tot en met M9 vragen om gewone LSB, USB of FM. Zet je set daarna terug op de datamode, anders kan hij de microfoon uitzenden.

Dit is getest met een IC-9700 en YONIQ 1.13.3. MMSSTV is ook met Icom getest, met Yaesu nog niet.

### SSTV met QSSTV (Linux)

Alles staat in *Options*, *Configuration*, op de tabbladen *Sound* en *CAT*.

- **Audio Interface** staat vanzelf op PulseAudio. Dan neemt QSSTV altijd de standaardgeluidskaart van de computer. Kies daarom ALSA, en in beide
  lijsten de regel die begint met `hw:CARD=` en de naam van de kaart. Andere programma's kunnen die kaart dan niet tegelijk gebruiken.
- **Geen regel met `hw:CARD=`**, alleen een met `usbstream`? Dan heb je waarschijnlijk de Flatpak van QSSTV, met een eigen lijst. `usbstream` werkt niet met
  je set. Installeer het gewone pakket (`sudo apt install qsstv`) en verwijder de Flatpak; RigReady waarschuwt als hij die ziet.
- **Enable PTT serial Interface** laat de set zenden via RTS. Dat is voor een DigiRig zonder CAT. **Enable Hamlib Cat Interface** is voor een set met
  CAT, zoals de IC-7300. Zet er maar één aan: staan ze allebei aan op dezelfde poort, dan zet QSSTV de eerste uit.
- **PTT Control via** blijft op CAT (Voice port), ook in de datamode. QSSTV stuurt dan de gewone zendopdracht, dezelfde als RigReady bij *Test zenden*.
- **TX on Delay** is de tijd in seconden tussen het indrukken van de zender en het geluid. Met 0.3 valt het begin van het plaatje niet weg.
- **Auto Slant** op het tabblad *Receive* staat vanzelf uit. Zet het aan: het trekt een plaatje recht als de geluidskaarten van zender en
  ontvanger niet precies even snel lopen. Zonder dat zie je een schuine rand en verschoven kleuren.
- **De frequentielijst** in QSSTV zet ook de mode om. Welke, kies je op het tabblad *Frequencies* bij *Modulation*: neem PKTLSB, PKTUSB of PKTFM. Met gewoon
  LSB, USB of FM kan je set de microfoon uitzenden. PKTFM zet een FT-818 op PKT.
- **Swap left and right channel** verwisselt bij het zenden links en rechts. QSSTV geeft alleen links geluid. Met een FT-818 aan een SCU-17 zond de set
  daardoor alleen een draaggolf, en met dit vinkje werkte het. RigReady noemt het daarom bij een FT-817, 818, 857 of 897 aan een SCU-17. Zendt een andere set
  ook zonder geluid, probeer het dan ook.
- **De geluidskaart is bezet?** Vaak houdt PipeWire of PulseAudio, het geluid van Linux zelf, hem vast. Dat zie je met `fuser -v /dev/snd/*`. Zet het profiel van de
  kaart uit in `pavucontrol`, tabblad *Configuratie*, of met `pactl list short cards` en daarna `pactl set-card-profile <kaart> off`. Voor programma's in
  Wine, zoals KOGGE Chat, moet het profiel weer aan.
- **De CAT-poort** kan een ander nummer krijgen als je de kabel opnieuw insteekt, bijvoorbeeld ttyUSB0 in plaats van ttyUSB1. Vul dan de vaste naam in die
  RigReady onder de kaart noemt.

Getest met QSSTV 9.5.8: een FTM-200D aan een DigiRig, en een FT-818 met CAT aan een SCU-17.

### Packet met AX25Chat

AX25Chat heeft zelf ook *Zoek mijn set*, en dat vindt dezelfde set. Op de kaart staat wat er daarna ingevuld is, zodat je kunt vergelijken. Lukt het
zoeken niet, vul het dan zelf in bij *Set*, *Handmatig instellen*.

- **Menu's van de FT-991 en FT-991A:** 074, 075, 077 en 079 zijn voor 2 m en 70 cm. RigReady laat ze altijd zien, ook als je set nu op HF staat. 062, 070,
  072 en 073 zijn voor packet op HF.
- **079 FM PKT MODE** hoort op 1200. Alleen voor 9600 baud, zoals op 438,175 MHz, zet je hem op 9600.
- **Handshake** laat je op *Standaard van het model*, tenzij de kaart iets anders zegt.
- **Modem** op *Automatisch* volgt de frequentie. Na *Zoek mijn set* kan er ook 1200 of 300 baud staan, passend bij je set. Dat is ook goed.
- **TXDELAY** is de tijd in milliseconden tussen het indrukken van de zender en het bericht. 300 is meestal goed; de UV-5R heeft 350 nodig.
- **Set niet bekend in AX25Chat:** dan staat er alleen het geluid op de kaart, met een melding.

De menu's en de besturing zijn met AX25Chat op echte sets getest. De kaart van RigReady nog niet.

### Yaesu FT-817 en FT-818

Deze sets hebben zelf geen USB. RigReady is getest met een FT-818 aan een SCU-17. De computer kan de menu's niet uitlezen, dus loop ze zelf na:

| Menu | FT8 en SSTV op HF | Packet en SSTV in FM | Fabrieksstand |
|---|---|---|---|
| Mode op de set | DIG | PKT | |
| 26 DIG MODE | USER-U (SSTV onder 10 MHz: USER-L) | | RTTY |
| 25 DIG MIC | rond 50 | | 50 |
| 24 DIG DISP | 0 Hz | | 0 Hz |
| 27 DIG SHIFT | 0 Hz | | 0 Hz |
| 40 PKT RATE | | 1200 | 1200 |
| 39 PKT MIC | | rond 50 | 50 |

PKT is op deze set FM met het geluid van de computer; in gewoon FM zendt hij de microfoon uit. Gebruik dus PKT voor SSTV op 144,500 MHz en voor packet.

*Test besturing* waarschuwt als PKT RATE op 9600 staat. Zet PKT RATE alleen op 9600 als je echt met 9600 baud werkt: het geluid loopt dan anders door de set. De nummers van de FT-817 komen uit de
handleiding. De FT-857 heeft andere nummers, zie *Yaesu FT-857 en FT-897* hieronder.

Na de klik op *Test zenden* duurt het een paar tellen voor de set zendt. Zo lang wacht Hamlib bij deze sets bij het openen van de poort.

### Yaesu FT-857 en FT-897

Ook deze sets hebben zelf geen USB. De nummers komen uit de handleidingen en zijn nog niet op een echte set nagekeken. Ze gelden ook voor de FT-857D en FT-897D. De computer
kan de menu's niet uitlezen, dus loop ze zelf na:

| Menu | FT8 en SSTV op HF | Packet en SSTV in FM | Fabrieksstand |
|---|---|---|---|
| Mode op de set | DIG | PKT | |
| 019 CAT RATE | 4800, 9600 of 38400: RigReady probeert ze alle drie | zelfde | 4800 |
| 020 CAT/LIN/TUN | CAT | CAT | CAT |
| 036 DIG DISP | 0 Hz | | 0 Hz |
| 037 DIG GAIN | rond 50 | | 50 |
| 038 DIG MODE | USER-U (SSTV onder 10 MHz: USER-L) | | RTTY-L |
| 039 DIG SHIFT | 0 Hz | | 0 Hz |
| 040 DIG VOX | 0 | | 0 |
| 071 PKT 1200 | | rond 50 | 50 |
| 073 PKT RATE | | 1200 | 1200 |

Zie je een menu niet, zet dan eerst 001 EXT MENU op ON.

### Een FT-817, 818, 857 of 897 aan een DigiRig of microHAM

Bij deze interfaces kan het openen van een verkeerde poort de set laten zenden. RigReady zoekt daar daarom niet vanzelf; je kiest het zelf in stap 3. Sluit een antenne of
dummyload aan. Een echte FT-897 achter een microHAM is gevonden; zenden via RTS en de DigiRig zijn alleen met een nagebootste set geprobeerd.

- **DigiRig met CAT-kabel:** kies *Yaesu FT-817, 818, 857, 897*. Je hebt twee kabels nodig: een voor geluid en zenden, en een voor CAT. De DigiRig moet op *logic levels* staan.
- **Virtuele poort, zoals bij de Router van microHAM (Windows):** RigReady toont onder *Zit je set achter een virtuele poort?* de poorten die een ander programma heeft gemaakt.
  Kies de poort die in de Router voor CAT is, niet die voor PTT. De Router moet open blijven, ook als je daarna met je FT8-programma werkt.
  RigReady zoekt op zo'n poort alleen naar deze vier Yaesu's.
- **Geluidskaart:** een microHAM USB Interface III heeft zelf een geluidskaart (*USB Audio CODEC* of *USB Audio Device*), een USB Interface II niet. RigReady stelt een losse USB-geluidskaart voor; klopt die niet, kies dan een andere.
  De geluidskaart in een Windows-computer zelf kan RigReady nog niet kiezen.
- **Waarmee gaat je set zenden?** RigReady vraagt dit bij een virtuele poort. Kijk in de Router van microHAM welke poort achter *PTT* staat. Staat daar een poort met RTS,
  kies dan *RTS op* die poort: RigReady opent hem alleen voor de zendtest, en je programma krijgt PTT op RTS met die poort. MMSSTV en YONIQ gebruiken dan alleen die PTT-poort en geen CAT.
  Staat er geen poort bij PTT, kies dan *Een opdracht via CAT*.
- **Naam van de geluidskaart:** RigReady toont op Windows de namen uit de geluidsinstellingen. Geef je een geluidskaart daar een eigen naam, zoals *FT-897*, dan zie je die terug.
- **Bezet:** sluit eerst flrig, CAT4OM, OmniRig en andere programma's die de poort gebruiken, of laat flrig of CAT4OM open en kies dat in stap 2. De Router van microHAM laat je open.
- **RTS uit:** op een DigiRig lopen CAT en zenden over dezelfde COM-poort, en RTS laat de set zenden. De kaart zet RTS daarom uit, of alleen aan tijdens het zenden (MMSSTV). QSSTV, KOGGE Chat en
  AX25Chat hebben daar geen instelling voor; daarmee kan de set blijven zenden. RigReady waarschuwt dan op de kaart.
- **AX25Chat** laat virtuele poorten nog niet zien.

### Yaesu FT-710

Een eerste FT-710 is gevonden en zond met JTDX op Windows. De menu's en knoppen zijn nog niet met een echte set vergeleken; wat hier staat, komt uit de handleiding van Yaesu, de broncode van Hamlib en een gids van andere amateurs.

- **Aansluiten:** installeer op Windows eerst de USB-driver van Yaesu. Gebruik de vierkante USB-aansluiting achterop; geluid en besturing gaan over die ene
  kabel. De platte aansluiting is voor een muis of toetsenbord.
- **Poort:** je ziet er twee. RigReady gebruikt de *Enhanced COM Port* (CAT-1). De snelheid staat bij *CAT-1 RATE*, af fabriek 38400.
- **Menu's:** druk op *FUNC* en kies *RADIO SETTING*, *MODE PSK/DATA*. MOD SOURCE hoort op USB of AUTO, RPTT SELECT op OFF. Bij AUTO komt het geluid van
  de computer zodra je programma de set laat zenden, en van de microfoon als je die zelf indrukt.
- **WIDTH:** voor DATA staat die af fabriek op 600 Hz. Dan hoor je maar een klein deel van de FT8-stations. Zet hem op 3000 Hz of breder.
- **PRESET:** deze knop bij de modes is bedoeld voor FT8 en heeft eigen standen. Houd hem even ingedrukt en kijk ze na: RPTT SELECT staat er af fabriek op RTS
  en hoort op OFF. Of RigReady de standen van PRESET ziet, is nog niet getest.
- **PROC en MIC EQ:** die leest RigReady bij deze set niet uit. PROC werkt volgens de handleiding alleen in USB en LSB.
- **SSTV in FM op 10 en 6 meter:** daarvoor tellen dezelfde menu's bij *MODE FM*. RigReady toont ze als de set boven 28 MHz staat.
- **Namen in andere programma's:** of de FT-710 in MSHV, OmniRig en flrig precies zo heet, is nog niet nagekeken.
- **AX25Chat** kent de FT-710 nog niet.

### Yaesu FTDX101D en FTDX101MP

Een eerste FTDX101MP is gevonden en zond met WSJT-X op Windows. De menu's en knoppen zijn nog niet met een echte set vergeleken; wat hier staat, komt uit
de handleidingen van Yaesu, de broncode van Hamlib en gidsen van andere amateurs. De D en de MP hebben dezelfde menu's; de MP zendt met 200 watt, de D met 100.

- **Aansluiten:** installeer op Windows eerst de USB-driver van Yaesu. Geluid en besturing gaan over één kabel, op de USB-aansluiting voor de computer achterop.
- **Poort:** je ziet er twee. RigReady gebruikt de *Enhanced COM Port*. De snelheid staat bij *CAT RATE*, af fabriek 4800; 38400 werkt vlotter.
- **Menu's:** druk op *FUNC* en kies *RADIO SETTING*, *MODE PSK/DATA*. DATA MOD SOURCE hoort op REAR, REAR SELECT op USB en RPTT SELECT op DAKY.
  Let vooral op REAR SELECT: die staat af fabriek op DATA, en dan komt het geluid van de computer niet bij de set.
- **DATA OUT SELECT:** de set heeft twee ontvangers. Op MAIN hoort de computer de hoofdontvanger; daar werkt je programma mee.
- **WIDTH en R.FIL:** WIDTH staat voor DATA af fabriek op 500 Hz. Dan hoor je maar een klein deel van de FT8-stations. Zet hem op 3000 Hz. Het filter R.FIL
  zit daar nog vóór: zet dat op 3 kHz of 12 kHz.
- **PRESET:** is bedoeld voor FT8, maar zet de set volgens andere amateurs op USB in plaats van DATA-U. RigReady gaat uit van DATA-U: gebruik PRESET dan niet.
- **PROC en MIC EQ:** die leest RigReady bij deze set niet uit. PROC werkt volgens de handleiding alleen in USB en LSB.
- **Vermogen:** FT8 zendt lang achter elkaar op vol vermogen. Draai het vermogen terug, zeker op de MP.
- **SSTV in FM op 10 en 6 meter:** daarvoor tellen dezelfde menu's bij *MODE FM*. RigReady toont ze als de set boven 28 MHz staat.
- **Namen in andere programma's:** in flrig heet hij *FTdx101D* of *FTdx101MP*. Of MSHV en OmniRig hem precies zo noemen, is nog niet nagekeken.
- **AX25Chat** kent de FTDX101 nog niet.

### Icom IC-7300MK2

Dit is voor RigReady een andere set dan de IC-7300: hij heeft een ander CI-V-adres en andere menunummers. Nieuw en nog niet met een echte set getest; wat hier
staat, komt uit de CI-V-gids van Icom en de broncode van Hamlib.

- **Aansluiten:** met één USB-kabel. Windows laat twee COM-poorten zien (A en B) en een geluidskaart die *USB Audio Device* heet. De besturing gaat over poort A.
- **CI-V-adres:** af fabriek B6. Heb je hem op 94 gezet (het adres van de gewone IC-7300), zet hem dan terug op B6; anders vindt RigReady hem niet.
- **Datamode:** zet hem op *USB-D*.
- **Menu's:** ze staan bij *MENU > SET > Connectors*. *DATA MOD* hoort op USB en *USB SEND* op OFF.
- **Je programma:** kies *Icom IC-7300MK2*, niet *IC-7300*. Staat hij niet in de lijst, dan is je programma te oud: Hamlib kent hem pas vanaf versie 4.7.
- **AX25Chat** kent deze set nog niet.

### Icom IC-7610

Een eerste IC-7610 is gevonden en zond op Windows via CAT, en de menu's en knoppen die RigReady uitleest, zijn met het scherm van de set vergeleken. Wat hier verder staat, komt uit de
handleiding en de CI-V-gids van Icom.

- **Aansluiten:** installeer op Windows eerst de USB-driver van Icom. Gebruik achterop de aansluiting *USB 1*; geluid en besturing gaan over die ene kabel.
- **Datamode:** de set heeft er drie: D1, D2 en D3. Zet hem op *USB-D1*. RigReady kijkt alleen de instelling voor D1 na.
- **Menu's:** ze staan bij *MENU > SET > Connectors*. Let vooral op *DATA1 MOD*: die staat af fabriek op ACC, en dan komt het geluid van de computer niet bij
  de set. Zet hem op USB. *USB SEND* hoort op OFF en *CI-V USB Port* op Unlink from [REMOTE].
- **CI-V-adres:** af fabriek 98.
- **SSTV in FM op 10 en 6 meter:** daarvoor geldt DATA1 MOD ook. De knoppen voor FM leest RigReady bij deze set niet uit.
- **Namen in andere programma's:** of MSHV, OmniRig en flrig hem precies zo noemen, is nog niet nagekeken.

### Xiegu G90

Nieuw en nog niet met een echte G90 getest; wat hier staat, komt uit de handleiding van de set en de broncode van Hamlib. De G90 heeft zelf geen USB. Voor de
besturing (CAT) en het geluid heb je dus kabels of een interface nodig:

- **DE-19 van Xiegu:** geluid en besturing over één USB-kabel. RigReady vindt allebei.
- **De blauwe USB-kabel van de set, met een aparte USB-geluidskaart:** de kabel doet alleen de besturing. RigReady kan niet zien welke geluidskaart bij de set
  hoort. Is er één losse, dan kiest RigReady die (*waarschijnlijk van deze set*); zijn er meer, dan kies jij.
- **De blauwe USB-kabel, met het geluid op de aansluitingen van de computer zelf:** op Linux kun je die geluidskaart kiezen (*In de computer*). Hangt je set daar niet
  aan, dan hoort *Test ontvangen* misschien de microfoon van je laptop; kies dan de goede. Op Windows kent RigReady de ingebouwde geluidskaart niet: daar kun je de
  besturing testen, maar niet ontvangen en zenden.
- **DigiRig:** kies in stap 3 zelf *Xiegu G90*. RigReady zoekt daar niet vanzelf, want bij het openen van de poort kan een DigiRig de set heel even laten zenden.

De kabel voor de besturing hoort in de aansluiting aan de zijkant van het bedieningsdeel. **Stop de blauwe kabel pas in de set als die aanstaat, en haal hem eruit
voordat je de set weer aanzet.** Anders kan de set denken dat er nieuwe firmware komt en start hij niet meer gewoon op. Met een DE-19 speelt dit niet.

- **Menu's:** de computer kan ze niet uitlezen. RigReady noemt wat ertoe doet; kijk het zelf na op de set.
- **U-D:** zet de set zelf in U-D (of L-D). RigReady ziet dat vanaf firmware 1.80. Met oudere firmware meldt de test USB, en dan zendt RigReady niet.
  De versie staat in het systeemmenu, punt 10.
- **Mode op None:** in WSJT-X en verwante programma's staat *Mode* voor de G90 op *None*. Oudere versies van Hamlib kunnen U-D niet kiezen.
- **Force Control Lines op Low:** alleen met een DigiRig. Met RTS hoog zou de set blijven zenden.
- **flrig** kent de G90 twee keer. RigReady noemt *Xiegu-G90*. Kies *Xiegu-G90v4* als je in flrig ook U-D en L-D wilt zien; dat is nog niet getest.
- **AX25Chat** kent de G90 nog niet.

### Een set zonder CAT aan een DigiRig

Sommige sets geven de computer geen antwoord. De DigiRig laat ze alleen zenden en geeft het geluid door. RigReady vindt dan wel de DigiRig, maar
niet de set. Kies je packet of SSTV, dan wijs je bij *Zoek mijn set* zelf je set aan. Dat kan ook als er daarnaast een set met CAT gevonden is.

- **Yaesu FTM-200D:** RigReady noemt de menu's die tellen. Kijk ze zelf na op de set. Dit is met een DigiRig getest voor packet en SSTV.
- **Baofeng UV-5R:** alleen voor packet. Ook hier noemt RigReady de menu's die tellen, getest met een DigiRig en AX25Chat.
- **Andere FM-set:** RigReady kent de menu's niet. Zet de set op gewone FM, zet spaarstand en scannen uit, en stel het volume zelf af.
- **Testen:** RigReady kan de frequentie niet lezen. Kijk dus zelf of je set op een vrije amateurfrequentie staat; dat bevestig je met het vinkje.
  Luister mee op een andere ontvanger en kijk of de set na 2 seconden weer stopt.
- **MMSSTV en YONIQ (Windows):** kies op het tabblad *TX* bij *Port* de poort van de DigiRig. *Radio command* en *Omni-Rig* gebruik je niet.

### Een portofoon aan een AIOC

De [AIOC](https://github.com/skuep/AIOC) (All-In-One-Cable) is een USB-kabel met geluidskaart en zendschakelaar voor portofoons, zoals de Quansheng UV-K5 en
de Baofeng UV-5R. RigReady ondersteunt hem sinds 0.31 voor packet met AX25Chat. Met een echte AIOC is dit nog niet getest.

- **Zenden:** de AIOC zendt als op zijn poort DTR aan staat en RTS uit. Een programma dat alleen RTS schakelt, of DTR en RTS allebei tegelijk aanzet, laat hem
  niet zenden. Dit geldt vanaf firmware 1.2.0 van de AIOC. Heb je die instelling in de AIOC zelf veranderd, zet haar dan terug.
- **SSTV:** kan nog niet via RigReady. MMSSTV zet DTR en RTS tegelijk aan, dus dan zendt de AIOC niet. QSSTV kan RTS niet los uitzetten zonder dat de set blijft zenden.
- **Quansheng UV-K5:** RigReady noemt de menu's die tellen, met de namen uit de firmware van egzumer. Andere firmware kan andere namen hebben.
- **De set blijft zenden, of de USB-verbinding valt weg:** je eigen zendsignaal komt op de USB-kabel. Zet het vermogen laag, gebruik een losse antenne
  op afstand en doe ferriet om de kabel.

### MMSSTV via Ham Radio Deluxe

Daarvoor is het hulpbestand [HRDPTT](https://github.com/ja7ude/HRDPTT_vs2026) nodig, versie 0.60 of nieuwer. Oudere versies kunnen HRD 6.10 laten
vastlopen zodra je zendt. Zet `HRDPTT.mmr` in de map van MMSSTV en kies bij *Radio command* de *Port* HRDPTT. De maker heeft het getest met MMTTY.

### Via flrig of CAT4OM, dat al werkt

Bestuurt flrig of CAT4OM je set al, kies dan in stap 2 *Via flrig, dat al werkt* of *Via CAT4OM, dat al werkt*. **Dat programma blijft dan open.** RigReady
vraagt het om de frequentie en de mode, en test het zenden ermee. Het werkt met WSJT-X, JTDX, WS, WSJT-Z, MSHV, JS8Call en Fldigi.

- **flrig:** zorg dat je in flrig de frequentie van je set ziet. Zenden stel je in flrig zelf in, bij *Config > Setup > Transceiver > PTT-Generic*: via CAT, of
  met RTS op een aparte poort, zoals bij een microHAM.
- **CAT4OM:** zet *Hamlib Rigctl emulation* aan, bij je set én bij de groep waar die set in zit. Geef elke set een eigen groep. De poort staat bij de groep; vul
  diezelfde poort in stap 2 van RigReady in. RigReady begint met 4532. Start daarna CAT4OM en je FT8-programma opnieuw. In CAT4OM stuurt één programma; de andere lezen alleen mee.
  Sluit voor *Test zenden* dus het programma dat al stuurt.
- **Welke set:** flrig vertelt het zelf. CAT4OM niet; kies hem daar uit de lijst.
- **Geluidskaart:** kies die zelf als je er meer hebt. Heeft een kaart in Windows de naam van je set, zoals *FT-897*, dan stelt RigReady die voor.
- **Menu's:** die kan RigReady zo niet uitlezen. Je ziet welke standen nodig zijn en kijkt ze zelf na.
- **Test zenden:** kijk op de set of hij echt zendt en weer stopt. flrig en CAT4OM melden ook dat het gelukt is als de set niet meer antwoordt.
- **Andere poort:** in stap 2, onder *Poort van dat programma*. flrig gebruikt normaal 12345.
- Een ander programma dat werkt als `rigctld` van Hamlib kies je ook als CAT4OM.
- Delen wat werkte kan zo niet: RigReady weet niet hoe je set zelf is aangesloten.

Geprobeerd met de echte flrig en met `rigctld`, allebei met een nagebootste FT-897. CAT4OM zelf en een echte set nog niet.

### Via Ham Radio Deluxe

Bovenaan de kaart staat hoe je HRD met je set verbindt. Klik daarna op *Controleer HRD*. RigReady vraagt HRD dan welke set, frequentie en
mode het ziet en of de knop *TX* er is. Het vraagt alleen: RigReady zendt en verandert niets via HRD.

- **Mode op None:** je FT8-programma zoekt in HRD naar de datamode, maar kent niet elke naam. Bij een onbekende naam kiest het gewone USB, en
  dan kan je set de microfoon uitzenden. Daarom staat er *None* tot RigReady gezien heeft dat het programma de naam kent. Zet je set
  dan zelf op DATA-USB of USB-D.
- **Zenden** test je in je FT8-programma, met *Test PTT*. Gebruik een dummyload en kijk of de set ook weer stopt.
- **HRD laat RigReady niet toe:** andere programma's komen binnen via poort 7809. Kijk of HRD Rig Control open is en verbonden met je set.

Deze gegevens zijn nog niet met een echte set getest.

### Handig hierbij

Bij FT8 en FT4 staan onder de kaart programma's die er goed bij passen, met een downloadlink of *gevonden* als je ze al hebt. Dit blok wordt niet afgedrukt.

- **GridTracker2** toont de stations op een kaart, **Log4OM** is een logboek. Hoe je ze naast je FT8-programma laat werken, staat hieronder.
- **DDAC Exporter** is voor de Dutch Digital Activity Contest: elke maand op woensdagavond van 19.00 tot 22.00 uur, de eerste woensdag op 2 m, de tweede
  op 70 cm en de derde op 23 cm. Na afloop maakt het van je log het bestand dat je inlevert bij de ContestRobot van de VERON. Aan je set hoef je
  er niets voor in te stellen. Dit programma staat er alleen als RigReady op Nederlands staat.

### GridTracker2 of Log4OM ernaast

Deze programma's zitten elkaar op twee plekken in de weg:

- **De poort van je set.** Alleen je FT8-programma opent die. GridTracker2 opent de poort alleen als je daar *Rig Control* met *Connect*
  gebruikt; Log4OM als CAT daar aanstaat. Laat dat uit. Delen kan via flrig of CAT4OM, zie hierboven; via OmniRig komt later in RigReady.
- **De berichten van je FT8-programma** (UDP, poort 2237). Normaal kan maar één programma die ontvangen. Gebruik je er één, dan ontvangt
  dat ze. Gebruik je ze allebei, dan ontvangt GridTracker2 ze en stuurt het gelogde verbindingen via poort 2236 door naar Log4OM.

Onderaan de kaart staat per programma wat je invult. Is een van de twee open als RigReady ernaar kijkt, dan staat dat deel al open. Alleen
wat openstaat, wordt afgedrukt. Deze gegevens zijn nog niet getest.

## Bijwerken

RigReady kijkt kort na het starten en daarna elke dag op GitHub of er een nieuwe versie is. Daarbij gaat niets over jou of je set mee.
Is er een nieuwe, dan krijg je een venster met *Bijwerken* en *Later*. Na *Later* blijft er een balk bovenaan staan. Zelf kijken kan bij
*Over*. Zonder internet gebeurt er niets.

- **Windows:** RigReady haalt de installer op, sluit en start die.
- **Linux:** RigReady haalt het `.deb` op en Linux vraagt om je wachtwoord. Lukt dat niet, dan zie je de opdracht om het zelf te doen.
- **Melding over een certificaat:** de verbinding met GitHub kon niet veilig worden gecontroleerd. Kijk of de datum van de computer goed staat. Een
  virusscanner die beveiligde verbindingen controleert, kan dit ook geven. Haal de nieuwe versie dan met je browser op van
  [de releasepagina](https://github.com/ieddev/rigready/releases). Sinds 0.36 slaat RigReady verlopen certificaten over die nog in Windows staan.

## Vraag of probleem

Je bericht gaat via ied.nl per mail naar de makers. Vul je e-mailadres in als je antwoord wilt. *Bekijk wat we meesturen* laat
precies zien wat er meegaat: USB-poorten, gevonden set, menustanden en testuitslagen. Haal het vinkje weg als je dat niet wilt. Lukt
versturen niet, dan kun je het bericht als bestand bewaren.

## Goed om te weten

- RigReady werkt alleen op je eigen computer. Andere computers in je netwerk kunnen er niet bij.
- Instellingen (taal, e-mailadres, welke set je deelde) staan in `%APPDATA%\RigReady` (Windows) of `~/.local/share/rigready` (Linux).
- Op Linux geeft het pakket wie achter de computer zit toegang tot USB-serieel apparaten. Lid worden van de groep `dialout` hoeft niet.
- RigReady is gratis en blijft dat. Wil je toch iets bijdragen, dan staat bij **Over** de link *Doneren via PayPal*. Die opent in je browser; je
  betaalt bij PayPal zelf, aan *Innovative Electronics & Datasystems* (Gert, PD3PAM). RigReady ziet niet of je iets geeft en vraagt er nooit om.
