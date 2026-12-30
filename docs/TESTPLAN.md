# Testplan RigReady

Voor testers met een echte set. Gebruik een dummyload bij T8 en T9. Stuur wat niet klopt met *Vraag of probleem* in het programma.

| Nr | Wat je doet | Wat er hoort te gebeuren |
|---|---|---|
| T1 | Installeren en starten | Eigen venster, midden op het scherm, in de taal van je computer. In stap 1 staat nog niets aan |
| T2 | NL, EN en DE aanklikken; opnieuw starten | Alle teksten wisselen; de keuze blijft bewaard |
| T3 | FT8 aanklikken | WSJT-X, JTDX, MSHV, WS en WSJT-Z staan er, met *gevonden* bij wat op je computer staat. Verder kan pas na een keuze |
| T3b | WSJT-X openen (met je set ingesteld) en naar stap 2 gaan. Daarna ook met JTDX, MSHV, WS en WSJT-Z | RigReady noemt het programma dat open is, met de goede naam |
| T4 | WSJT-X open laten en zoeken | Melding dat de poort bezet is, met WSJT-X als naam |
| T5 | WSJT-X sluiten en opnieuw zoeken | Juiste set, COM-poort, snelheid en geluidskaart. De set zendt niet |
| T6 | Stap 4 bij een goed ingestelde set | Alles groen, waarden gelijk aan het scherm van de set. FT-991A: kijk vooral bij *uit de handleiding* |
| T7 | Eén menu expres verkeerd zetten en opnieuw uitlezen | Dat menu staat bovenaan in oranje; na herstellen weer groen |
| T8 | Test besturing en ontvangen | Frequentie klopt; niveau ongeveer gelijk aan de meter in WSJT-X |
| T9 | Test zenden in USB-D of DATA-USB | Na het vinkje zendt de set ongeveer 2 seconden met vermogen en stopt vanzelf |
| T10 | Set op FM zetten en Test zenden | De set zendt niet; RigReady vraagt om de goede mode |
| T11 | Test zenden en RigReady meteen sluiten | De set stopt toch na ongeveer 2 seconden |
| T12 | De kaart overnemen in het gekozen programma, RigReady sluiten, *Test CAT* | De knop wordt groen; de namen bij Audio staan letterlijk zo in de lijst |
| T12b | Hetzelfde met JTDX | Als T12. De velden heten in JTDX precies zoals op de kaart |
| T12c | Hetzelfde met MSHV, in de volgorde van de kaart; als laatste de Port | MSHV neemt de frequentie van de set over. Alle namen van schermen en velden kloppen. *START PTT TEST* zendt (dummyload!) |
| T13 | Kaart bewaren als PDF | Alleen de kaart, zonder knoppen |
| T14 | IC-7300 en IC-9700 tegelijk aansluiten | Beide gevonden, elk met de eigen geluidskaart |
| T15 | Een vraag versturen | Mail komt aan. Eerst *RigReady* toevoegen bij Setprofielen, Instellingen, programma's |
| T16 | Op Linux het `.deb` dubbelklikken en installeren, daarna T1 tot en met T13 | RigReady staat in het menu. Zelfde uitkomst, zonder opnieuw in te loggen; de poort heet daar `/dev/ttyUSB0` of zo |
| T17 | Op Linux alleen een DigiRig aansluiten en zoeken, met doel FT8 | Melding dat we de DigiRig zien, maar niet welke set eraan hangt |
| T18 | GridTracker2 openen (Rig Control uit) en naar stap 2 gaan | RigReady noemt GridTracker2, zegt dat het open mag blijven, en vindt de set |
| T19 | GridTracker2 naast WSJT-X, JTDX of MSHV volgens de kaart | GridTracker2 toont *RECEIVE* en de stations; het FT8-programma houdt de set |
| T20 | Log4OM ernaast volgens de kaart, zonder GridTracker2 | Een gelogde verbinding staat één keer in Log4OM |
| T21 | GridTracker2 en Log4OM allebei volgens de kaart | De verbinding staat één keer in Log4OM. Namen van menu's en velden kloppen |
| T22 | De Windows-installer op Linux openen (Wine) | Bovenaan staat dat dit de Windows-versie is, met een link naar de Linux-versie |
| T23 | Een oudere versie starten terwijl er een nieuwe op GitHub staat; *Later*, daarna *Bijwerken* in de balk | Popup binnen een halve minuut; na *Later* alleen de balk; na *Bijwerken* start de nieuwe versie. Op Linux vraagt het systeem om je wachtwoord |
| T24 | Op Linux het wachtwoordvenster annuleren | RigReady meldt dat er niets veranderd is en werkt gewoon door |
| T25 | Op Windows in stap 2 *Ham Radio Deluxe* kiezen, met HRD dicht alle stappen doen, daarna HRD openen, verbinden en *Controleer HRD* | Set, frequentie en mode zijn gelijk aan het scherm van de set. De set zendt niet en verandert niet. Stuur daarna een bericht met de gegevens mee: daarin staan de namen van de modes in HRD |
| T26 | *Controleer HRD* met HRD dicht, en met HRD open zonder verbinding met de set | Twee verschillende meldingen, die kloppen |
| T27 | De kaart via HRD overnemen in WSJT-X, JTDX of MSHV; *Test CAT* en met een dummyload *Test PTT* | Frequentie klopt; de set blijft in DATA-USB of USB-D, zendt en stopt weer |
| T28 | In stap 1 *SSTV* kiezen, op Windows en op Linux | Op Windows MMSSTV en YONIQ, met *gevonden* bij wat er staat. Op Linux alleen QSSTV |
| T29 | MMSSTV of YONIQ open laten en zoeken | RigReady noemt het programma (of OmniRig) dat de poort bezet houdt |
| T30 | Voor SSTV *Test zenden* op 40 m in USB-D, daarna in LSB-D | In USB-D zendt de set niet en vraagt RigReady om LSB-D; in LSB-D wel |
| T31 | FT-991A op 144,500 MHz, SSTV, stap 4 | Menu 074, 075 en 077 staan erbij, met dezelfde waarde als op de set |
| T32 | De kaart overnemen in MMSSTV en met een dummyload een plaatje zenden | Set zendt met vermogen en stopt na het plaatje. Icom: MMSSTV toont de frequentie. Alle namen van velden kloppen |
| T35 | IC-7300 op 115200, in MMSSTV bij *Baud* 115200 typen en op OK klikken | De set zendt; na opnieuw openen staat 115200 er nog |
| T33 | Hetzelfde met YONIQ via OmniRig | Als T32; YONIQ toont de frequentie. Kijk ook wat de mode doet als je M1 tot en met M9 gebruikt |
| T34 | MMSSTV via HRD met HRDPTT 0.60 | HRD blijft werken bij het zenden, de set zendt en stopt weer |
| T36 | Op Linux met de FTM-200D aan de DigiRig: SSTV, QSSTV, zoeken en *Yaesu FTM-200D* kiezen | Poort en geluidskaart van de DigiRig kloppen. Stap 4 toont de menu's; de namen en standen zijn gelijk aan die op de set |
| T37 | Daarna *Test ontvangen* en *Test zenden*, en meeluisteren op een andere set | De set zendt 2 seconden met een toon en stopt vanzelf. Ook als je RigReady tijdens het zenden sluit |
| T38 | De kaart overnemen in QSSTV en een plaatje van de FTM-200D naar een andere set zenden | De set zendt en stopt na het plaatje; het plaatje komt goed over. Alle namen van velden kloppen |
| T39 | QSSTV open laten na het zenden en in RigReady *Test zenden* | RigReady zegt dat de poort of de geluidskaart bezet is, en zendt niet |
| T40 | QSSTV met een set met CAT, zoals de IC-7300, volgens de kaart | QSSTV toont de frequentie; de set zendt in USB-D met vermogen en stopt weer |
| T41 | Een set met CAT en een DigiRig tegelijk aansluiten, SSTV kiezen en zoeken | Je kunt kiezen tussen de gevonden set en de set aan de DigiRig |
| T42 | YONIQ in een eigen map installeren (zoals `C:\Ham\YONIQ`) en in RigReady *SSTV* kiezen | YONIQ staat op *gevonden* |
| T43 | In stap 1 *Packet* kiezen, met en zonder AX25Chat op de computer, op Windows en op Linux | AX25Chat staat op *gevonden*, of er staat een link naar de downloadpagina |
| T44 | AX25Chat open laten en naar stap 2 gaan, daarna toch zoeken | RigReady noemt AX25Chat, en niet apart Direwolf of rigctld. Na het sluiten van AX25Chat vindt het de set |
| T45 | FT-991A, Packet, stap 4 | Menu 074, 075, 077 en 079 staan erbij, met dezelfde waarde als op de set, ook als de set op HF staat |
| T46 | IC-9700 op 144,900 MHz, Packet, *Test zenden* in USB-D en daarna in FM-D (dummyload) | In USB-D zendt de set niet en vraagt RigReady om FM-D; in FM-D wel |
| T47 | De kaart vergelijken met AX25Chat na *Zoek mijn set* en *Gebruiken en bewaren* | Bij *Handmatig instellen* staat hetzelfde: geluidskaart, set, poort, snelheid (bij Modem mag 1200 of 300 staan). Alle namen van velden kloppen |
| T48 | Packet met de FTM-200D of de UV-5R aan de DigiRig, tot en met een testuitzending in AX25Chat | Je kunt beide sets kiezen; de menu's kloppen met de set. AX25Chat vindt de DigiRig en kent de set bij *Welke set hangt eraan?* |
| T49 | De kaart voor FT8 bekijken, met en zonder DDAC Exporter en GridTracker2 op de computer | *Handig hierbij* toont *gevonden* of een werkende downloadlink. De contestavonden bij DDAC Exporter kloppen. In het Engels en Duits staat DDAC Exporter er niet bij |
| T50 | RigReady starten met internet en *Over* openen; daarna zonder internet opnieuw starten | Er staat een nummer en datum van ied.nl; zonder internet blijft dat staan. Alles werkt ook zonder internet |
| T51 | In wp-admin bij Setprofielen, Menu's een uitleg wijzigen en RigReady opnieuw starten | De nieuwe tekst staat in stap 4, zonder nieuwe versie |
| T52 | Na *Test zenden* op *Ja, met vermogen* klikken, *Bekijk wat we meesturen* openen en *Delen* | Geen roepnaam en geen serienummer. In wp-admin staat een nieuw profiel met Voor FT8 of SSTV; AX25Chat merkt er niets van |
| T53 | FTX-1 met FT8, stap 3 en 4 (PA2CV) | Gevonden als FTX-1. MOD SOURCE, RPTT SELECT, USB MOD GAIN en USB OUT LEVEL zijn gelijk aan het scherm van de set |
| T54 | FTDX3000 met FT8, stap 4 (PD3F) | Menu 067, 075 en 077 zijn gelijk aan het scherm van de set |
| T55 | FT-897D met een interface, FT8 (PD0MJC) | RigReady vraagt welke set het is. Namen van menu 036 tot en met 040 kloppen. *Test besturing* toont DIG (USER-U); met menu 038 op RTTY-L toont het DIG (RTTY) en zendt de set niet |
| T56 | In stap 1 *JS8* en *Hell, PSK, RTTY* kiezen, met en zonder JS8Call en Fldigi op de computer | De tegel *Hell, PSK, RTTY* noemt Fldigi. Het programma staat op *gevonden*, of er staat een werkende downloadlink |
| T57 | IC-7300, IC-9700 of FT-991A: de kaart overnemen in JS8Call, *Test CAT* en *Test PTT* (dummyload) | *Test CAT* wordt groen; de set zendt en stopt weer, in USB-D of DATA-USB. Alle namen van velden en tabbladen kloppen |
| T58 | Met JS8Call een bericht zenden en ontvangen | Het bericht komt over; de set stopt na het zenden |
| T59 | Stap 2 *Alleen Fldigi*: de kaart overnemen en op *Initialize* klikken | *Initialize* wordt grijs en Fldigi toont de frequentie van je set. De set zendt niet. Alle namen kloppen |
| T60 | *FSK Hell-105* kiezen, op *T/R* klikken met een dummyload, en meeluisteren met een andere set | De set zendt met vermogen en stopt weer; de tekst is leesbaar |
| T61 | Stap 2 *flrig*, met flrig nog open naar stap 3 gaan; daarna flrig sluiten en zoeken | RigReady noemt flrig als programma dat open is; daarna vindt het de set |
| T62 | De kaart overnemen in flrig en Fldigi, met een IC-9700 of FT-991A | *Connected* gaat branden, de set zendt niet bij het openen. Fldigi toont de frequentie en laat de set zenden en stoppen |
| T63 | Vóór en na het openen van flrig de VOX-menu's bekijken (IC-7300: VOX DELAY, FT-991A: menu 142) | Noteer welke waarde flrig ervan maakt |
| T64 | In stap 1 *KOGGE* kiezen, op Windows met en zonder KOGGE Chat, en op Linux | *gevonden*, of een link naar de downloadpagina (geen bestand). Op Linux staat erbij dat het in Wine draait |
| T65 | KOGGE Chat open laten met de set ingesteld, naar stap 2 gaan en toch zoeken | RigReady noemt KOGGE Chat; na het sluiten vindt het de set |
| T66 | IC-7300 of IC-9700: de kaart overnemen in KOGGE Chat en met een dummyload zenden | Alle namen van velden kloppen, ook als KOGGE Chat en RigReady op Engels of Duits staan. PTT-methode staat op CAT-commando. KOGGE Chat toont de frequentie; de set zendt in USB-D en stopt weer |
| T67 | Op Windows 11 Audioverbeteringen aanzetten bij de microfoon van de set, *Test ontvangen*, daarna uitzetten volgens de handleiding | De plek en de namen in Windows kloppen; het niveau is daarna goed |
| T68 | Op Linux met KOGGE Chat in Wine: de kaart bekijken met de set aangesloten, en overnemen | Het COM-nummer op de kaart staat ook in de lijst van KOGGE Chat en geeft verbinding met de set. Noteer hoe de geluidskaart daar heet |
| T69 | Daarna met KOGGE Chat in Wine zenden met een dummyload | De set zendt in USB-D en stopt weer |
| T70 | KOGGE Chat in Wine open laten en in RigReady zoeken | RigReady noemt KOGGE Chat als programma dat de poort bezet houdt |
| T71 | Op Linux de kaart van KOGGE Chat bekijken terwijl een ander programma het geluid van de set gebruikt, en nog eens nadat dat gesloten is | Eerst: *ziet de geluidskaart van je set nu niet*, met zo mogelijk de naam van dat programma. Daarna staat bij Audio dezelfde naam als in KOGGE Chat |
| T72 | Op Linux een tweede USB-apparaat met een poort (DigiRig) loshalen, KOGGE Chat opnieuw openen en de kaart bekijken; daarna weer aansluiten en herhalen | Het COM-nummer mag wisselen, maar staat steeds in de lijst van KOGGE Chat en geeft verbinding met de set |
| T73 | IC-7300 en IC-9700 op USB-D, FT8, stap 4 | Onder *Knoppen buiten het menu* staan FILTER (BW), NR, AN, MN, VOX, NB, AGC, P.AMP, ATT en MONI, met dezelfde stand als op de set |
| T74 | Daarna één voor één elke knop wijzigen op de set, en steeds *Opnieuw uitlezen* | RigReady volgt elke wijziging. De set zelf verandert niet door het uitlezen |
| T75 | Op de Icom in USB-D: is COMP op het scherm te schakelen? | Nee, op de IC-7300, IC-7610 en IC-9700 niet (29-12-2026). RigReady leest COMP daarom sinds 0.35 niet meer uit |
| T76 | De set op USB zetten (zonder D) en uitlezen; daarna op USB-D en *Opnieuw uitlezen* | Eerst vraagt RigReady om USB-D, zonder lijst met knoppen; daarna staat de lijst er |
| T77 | FT-991A op DATA-USB, stap 4: WIDTH, NAR, DNR, DNF, NOTCH, CONTOUR, PROC, MIC EQ, VOX, NB, AGC, IPO, ATT en MONI vergelijken, elk aan en uit | De stand is gelijk aan het scherm van de set. Let vooral op PROC en MIC EQ: daar spreken de handleiding en Hamlib elkaar tegen. Noteer waar *zelf nakijken* staat |
| T78 | FTDX3000 op DATA-USB, hetzelfde als T77 | De stand is gelijk aan het scherm van de set |
| T79 | Boven elke knop staat waar je hem vindt; loop dat na op de set (IC-7300, IC-9700, FT-991A) | De plek en de namen kloppen |
| T80 | Xiegu G90 aan een DE-19, FT8, zoeken | G90 gevonden op 19200 baud, geluidskaart *hoort bij deze set*. Noteer de firmware en het adres bij *CI-V* uit de gegevens die RigReady meestuurt |
| T81 | G90 met de blauwe USB-kabel en een aparte USB-geluidskaart; daarna met een tweede USB-geluidskaart erbij | Eerst *waarschijnlijk van deze set*; daarna kun je kiezen welke geluidskaart het is |
| T82 | G90 aan een DigiRig met een dummyload: zoeken, daarna zelf *Xiegu G90* kiezen | Bij het gewone zoeken blijft de poort van de DigiRig dicht. Na het kiezen wordt de set gevonden. Noteer of hij daarbij even zendt |
| T83 | G90, stap 4 en *Test besturing*, in U-D, L-D en USB | Namen en standen van de menu's kloppen met de set. RigReady toont U-D, L-D en USB; met firmware ouder dan 1.80 steeds USB of LSB |
| T84 | G90 op U-D met een dummyload: *Test zenden*; daarna op USB | In U-D zendt de set 2 seconden met vermogen en stopt. Op USB zendt RigReady niet |
| T85 | G90: de kaart overnemen in WSJT-X en zenden met een dummyload | Verbinding, frequentie en PTT werken. De set blijft in U-D, ook na het wisselen van band |
| T86 | Linux (Debian 13): G90 met de blauwe USB-kabel, het geluid via een aparte audio-interface | Een USB-geluidskaart wordt vanzelf gekozen; zit de interface op de aansluitingen van de computer, kies dan *In de computer*. *Test ontvangen* hoort de set, niet de microfoon. Noteer welke interface het is |
| T87 | FT-710 met FT8, zoeken (Windows en Linux) | Gevonden als *Yaesu FT-710* op de Enhanced COM Port, geluidskaart *hoort bij deze set*. Tijdens het zoeken zendt de set niet |
| T88 | FT-710, stap 4 op DATA-U, met PRESET uit: elk menu en elke knop vergelijken, WIDTH ook op de fabrieksstand | MOD SOURCE, RPTT SELECT, USB MOD GAIN en USB OUT LEVEL zijn gelijk aan het scherm; de knoppen ook. De plek erboven klopt |
| T89 | FT-710: PRESET aan, RPTT SELECT daar anders zetten dan in het gewone menu, en *Opnieuw uitlezen* | Noteer welke van de twee standen RigReady toont |
| T90 | FT-710 met een dummyload: *Test zenden*, daarna de kaart overnemen in WSJT-X en zenden | De set zendt met vermogen en stopt weer. Noteer of het ook met MOD SOURCE op AUTO werkt |
| T91 | FT-710: de naam van de set opzoeken in MSHV, OmniRig (YONIQ) en flrig | De naam is gelijk aan die op de kaart; noteer hem als hij anders is |
| T92 | FTX-1 op Ubuntu 24.04 (Hamlib 4.5) en Debian 13 (Hamlib 4.6): *Test besturing* en stap 4 | De set geeft antwoord; in 0.16 lukte dat niet |
| T93 | FTDX101D of FTDX101MP met FT8, zoeken (Windows en Linux) | Gevonden onder de juiste naam (D of MP) op de Enhanced COM Port, geluidskaart *hoort bij deze set*. Tijdens het zoeken zendt de set niet |
| T94 | FTDX101, stap 4 op DATA-U: elk menu en elke knop vergelijken, WIDTH ook op de fabrieksstand en R.FIL op elk filter dat erin zit | DATA MOD SOURCE, REAR SELECT, RPTT SELECT, DATA OUT SELECT, RPORT GAIN en DATA OUT LEVEL zijn gelijk aan het scherm; de knoppen ook. De plek erboven klopt |
| T95 | FTDX101: PRESET aanzetten en *Opnieuw uitlezen* | Noteer op welke mode de set dan staat (USB of DATA-U) en welke standen RigReady toont |
| T96 | FTDX101 met een dummyload en laag vermogen: *Test zenden*, daarna de kaart overnemen in WSJT-X en zenden | De set zendt met vermogen en stopt weer. Met REAR SELECT op DATA komt er geen vermogen |
| T97 | FTDX101: de naam van de set opzoeken in MSHV, OmniRig (YONIQ) en flrig | De naam is gelijk aan die op de kaart; noteer hem als hij anders is |
| T98 | Set delen met 0.19 of nieuwer, daarna bijwerken naar een versie die meer menu's van die set uitleest | Bij stap 1 vraagt RigReady één keer om nog eens te testen. *Nog eens testen* zet doel en programma klaar; na *Nu niet* en opnieuw starten komt de vraag niet terug |
| T99 | Windows: bijwerken naar 0.19 op een computer waar een versie vóór 0.18 al eens iets deelde | RigReady vraagt één keer om nog eens te testen, zonder de naam van de set. Op Linux komt die vraag niet, want daar is geen logboek |
| T100 | IC-9700 met Packet (Windows), set op 144,925 MHz in FM-D: *Test besturing*, *Test ontvangen* met de squelch open, *Test zenden* met een dummyload | Besturing is groen met *144,925 MHz, FM-D*. Ontvangen is goed bij het niveau dat in AX25Chat ook goed is (rond 70 dB). De set zendt 2 seconden |
| T101 | IC-9700 met Packet, set op FM-D, stap 4: elke knop in de lijst *Knoppen buiten het menu* omzetten (FIL2, TSQL, TONE, DUP-, NR, NOTCH, VOX) en *Opnieuw uitlezen* | De stand is gelijk aan het scherm, afwijkingen staan op *aanpassen*. Geen enkele knop staat op *zelf nakijken*. Op USB-D vraagt RigReady om FM-D |
| T102 | FT-818 met FT8, stap 4 | Menu 26, 25, 24 en 27 staan in de lijst met *zelf nakijken*, zonder *uit de handleiding* |
| T103 | FT-818 (Windows, SCU-17): *Test zenden* met een dummyload, en de tijd meten tussen de klik, het zenden en de vraag | Terwijl RigReady bezig is staat er dat de set zo gaat zenden. De set zendt ongeveer 2 seconden, en de vraag komt een paar tellen daarna |
| T104 | De vraag *Ging je set zenden?* niet beantwoorden en op *Verder* klikken | De vraag staat ook op de laatste pagina. Na *Ja, met vermogen* verdwijnt *Nog niet getest: zenden* en kun je delen |
| T105 | FT-818 met SSTV op 144,500 MHz: *Test besturing* in FM, in DIG en in PKT; daarna in PKT een plaatje zenden en ontvangen | In FM en DIG legt RigReady uit dat PKT hier FM is. In PKT komt het plaatje over; een andere set in FM hoort de toon |
| T106 | FT-818 op PKT, *Test besturing* met PKT RATE (menu 40) op 9600 en daarna op 1200 | Op 9600 toont RigReady PKT met een waarschuwing over PKT RATE, op 1200 is het groen |
| T107 | Linux met QSSTV als Flatpak: SSTV en QSSTV kiezen in stap 1 | RigReady waarschuwt voor de Flatpak en noemt het gewone pakket. Na het installeren daarvan en het verwijderen van de Flatpak is de waarschuwing weg en heeft QSSTV een regel *hw:CARD=* |
| T108 | FT-818 aan een SCU-17 met QSSTV: de kaart op de laatste pagina volgen, met PKTFM in de frequentielijst | De kaart noemt *Swap left and right channel*. Na het kiezen van 144,500 staat de set op PKT, en een plaatje komt met geluid over |
| T109 | Windows met een Yaesu HRI-200 (WIRES-X) aan USB naast een FT-991A of FTDX3000: zoeken met de HRI-200 aangesloten | De set wordt binnen een halve minuut gevonden. In de gegevens die RigReady meestuurt staat de HRI-200 als *other* en is zijn poort overgeslagen (*skipped_no_cat*). De set aan de HRI-200 merkt er niets van |
| T110 | FTDX3000 op DATA-USB, *Test ontvangen* met DATA OUT LEVEL op 25 en op 20 | Rond 77 dB meldt RigReady groen dat het geluid binnenkomt, maar aan de harde kant is. Lager, in het menu of met het invoervolume van Windows, geeft gewoon *goed* |
| T111 | FT-991A met een SCU-17 zonder set erbij aan USB (Windows), en andersom ingestoken: zoeken | De set wordt binnen ongeveer een halve minuut gevonden, hoe de COM-poorten ook genummerd zijn. Daarna staat *Gevonden* in beeld met *Genoeg, ga verder*; zonder klik is het zoeken binnen een minuut klaar |
| T112 | FT-818 aan een SCU-17 en een IC-9700, allebei aan: zoeken zonder op *Genoeg, ga verder* te klikken | Allebei de sets gevonden, en je kunt kiezen |
| T113 | Startmenu → *RigReady (voorbeeld zonder set)*, doorlopen tot en met zoeken, dan bovenaan *Zoek mijn echte set* | De oranje balk blijft in beeld, ook bij scrollen, en de gevonden set heet *Voorbeeld, geen echte set*. Na de klik is de balk weg en vindt *Zoeken* de echte set |
| T114 | Stap 1, *FT8* kiezen op een computer waar JTDX niet op staat: op *Downloaden* achter *niet gevonden* klikken, daarna op het vak zelf | De downloadpagina van JTDX opent in de gewone browser en het programma is nog niet gekozen. Een klik op de rest van het vak kiest JTDX |
| T115 | Echte set, FT8: *Test zenden*, dan *Ja, met vermogen* | Bovenaan staat *Je … werkt!* met één grote knop, wat er meegaat en wat niet. Na de klik staat er *Bedankt voor het delen!* en komt de melding bij Setprofielen binnen |
| T116 | T115 zonder te delen, RigReady sluiten en weer starten | Bij stap 1 komt één keer de vraag om alsnog te delen. *Deel mijn …* stuurt de vorige test, *Nee, bedankt* niets. Daarna nog eens starten: geen vraag meer |
| T117 | T116 met internet uit, dan op *Deel mijn …* klikken | *Delen lukte niet* staat in het venster. Met internet weer aan lukt dezelfde knop, ook na opnieuw starten |
| T118 | RigReady starten op een groot scherm (1920 × 1080) en op een kleine laptop, stap 1 met *FT8* gekozen | Het venster staat midden op het scherm (onder Wayland bepaalt Linux de plek) en valt nergens buiten beeld. Op het grote scherm staat stap 1 er helemaal in, zonder scrollen |
| T119 | FTM-200D aan de DigiRig of FT-818, doel *Packet*: *Test zenden*, dan *Ja* | Bovenaan staat *Je … werkt!* en dat AX25Chat zelf om het delen vraagt, zonder deelknop. In AX25Chat staat dat blok bovenaan het tabblad *Set*, als je deze instellingen nog niet deelde |
| T120 | Zoeken gaat sneller (0.30): een FT-818 aan een SCU-17 en een IC-9700 samen aan één Windows-pc | Beide gevonden, de FT-818 na ongeveer 20 seconden (eerst 40 of meer). Van de IC-9700 wordt eerst poort A geprobeerd |
| T121 | Quansheng UV-K5 (of UV-5R) aan een AIOC, op Windows of Linux, doel *Packet* met AX25Chat (0.31): *Zoek mijn set* | Klaar binnen enkele seconden, en de set zendt daarbij niet. Er staat *Welke set hangt aan je AIOC?* met de Quansheng UV-K5, de Baofeng UV-5R en *Andere FM-set* |
| T122 | T121, dan *Test ontvangen* met de squelch open en *Test zenden* | Er komt geluid binnen. De set zendt 2 seconden met een toon en stopt vanzelf; dat is op een andere ontvanger te horen |
| T123 | T121, stap 4: vergelijk de namen van de menu's met het scherm van de Quansheng, en noteer de firmware | De namen kloppen, of je geeft door welke anders heten |
| T124 | AIOC aangesloten, doel *FT8* of *SSTV* | RigReady zegt dat het de AIOC ziet, en dat die nu alleen voor packet kan |
| T125 | T115 (echte set), nu met je roepnaam in het veld *Op de deelnemerslijst?* (0.32, plugin 0.23.0) | Er staat *Bedankt voor het delen!* en dat je roepnaam op de lijst komt zodra hij is nagekeken. In wp-admin staat hij geel op het tabblad *Deelnemers* en je krijgt een mail. Na *Goedkeuren* staat hij met de set op de pagina |
| T126 | T125 met onzin in het veld (*gert*), en daarna met een leeg veld | Onzin: een rode regel, en er is niets gedeeld. Leeg: delen lukt en op het tabblad *Deelnemers* komt niets bij |
| T127 | IC-7610 met FT8, zoeken (Windows en Linux), kabel in USB 1 (0.33) | Gevonden als *Icom IC-7610*, geluidskaart *hoort bij deze set*. Tijdens het zoeken zendt de set niet |
| T128 | IC-7610, stap 4 op USB-D1: elk menu vergelijken met *MENU > SET > Connectors* op het scherm | DATA1 MOD, USB SEND, USB MOD Level, AF Output Level (bij USB AF/IF Output) en CI-V USB Port zijn gelijk aan het scherm. De plek erboven klopt |
| T129 | T128, dan DATA1 MOD op ACC zetten en *Opnieuw uitlezen*; daarna terug op USB | Bij ACC wordt DATA1 MOD oranje, bij USB weer goed |
| T130 | IC-7610, stap 4: elke knop buiten het menu vergelijken (filterbreedte, NR, NOTCH op AN en op MN, VOX, NB, AGC, P.AMP, ATT, MONI) | De standen zijn gelijk aan het scherm en de plek erboven klopt |
| T131 | IC-7610 op USB-D2, *Opnieuw uitlezen* | Noteer wat RigReady over de mode zegt, en of je programma de set daarna op D1 zet |
| T132 | IC-7610 met een dummyload en laag vermogen: *Test zenden*, daarna de kaart overnemen in WSJT-X en zenden | De set zendt met vermogen en stopt weer. Noteer de naam van de set in MSHV, OmniRig of flrig als je die gebruikt |
| T133 | IC-7300 of IC-9700, stap 4: USB MOD Level op een paar standen zetten (bijvoorbeeld 30, 50 en 75%) en telkens *Opnieuw uitlezen* (0.34) | RigReady toont hetzelfde percentage als de set |
| T134 | Windows-pc waar bijwerken eerst *certificate has expired* gaf (0.36): *Over*, *Controleren op updates* | De controle lukt. Zo niet, dan staat er uitleg over het certificaat met het adres van de releasepagina |
| T135 | Windows 11, FT8 (0.37): Audioverbeteringen bij Invoer aan op de geluidskaart van de set, stap 5 openen | Bovenaan staat de waarschuwing met de goede naam van de geluidskaart. Ook als *Test ontvangen* goed is, blijft hij staan |
| T136 | Daarna *Invoer in Windows openen* en *Uitvoer in Windows openen*, op beide schermen Audioverbeteringen uit, terug naar RigReady en *Kijk opnieuw* | Windows opent meteen het scherm van de goede geluidskaart, ook met twee sets aan de pc. De waarschuwing is weg en RigReady vraagt om *Test ontvangen* opnieuw te doen |
| T137 | Dezelfde band een kwartier FT8 met Audioverbeteringen aan en een kwartier uit | Noteer het aantal gelezen stations en de zwakste (dB): zo weten we hoeveel het scheelt |
| T138 | Windows 11 23H2, IC-7300 (0.38): de microfoon heeft daar geen keuze Audioverbeteringen | Geen waarschuwing over de invoer. Staan ze bij de uitvoer uit, dan is er helemaal geen waarschuwing |
| T139 | T115 met alle drie de tests goed (0.39): delen vanuit stap 5. Daarna met een nieuwe test nog eens, nu delen vanuit stap 6 | Beide keren sta je na het delen op stap 6, *Klaar*, met *Bedankt voor het delen!* bovenaan |
| T140 | FT-991A met een dummyload (0.40): dezelfde set waarbij *Test zenden* geen vermogen gaf en Fldigi wel; niets anders veranderen | De set zendt 2 seconden met vermogen en stopt. Zo niet: het uitvoervolume van de geluidskaart en RigReady in de Volumemixer noteren |
| T141 | IC-7300 of IC-9700 met een dummyload en laag vermogen (0.40): *Test zenden* | Zendt met vermogen en stopt vanzelf. De ALC-meter mag uitslaan |
| T142 | IC-7300 of IC-9700 met een dummyload (0.41): *Test zenden*, een keer op laag en een keer op half vermogen | RigReady toont na het zenden ongeveer het percentage van de vermogensmeter op de set; de set zendt niet langer dan voorheen en stopt vanzelf |
| T143 | FT-991A waarbij *Test zenden* geen vermogen gaf (0.41): *Test zenden*, antwoorden en dan *Vraag of probleem* | In het logboek staan bij *send* de vermogensmeter, de ALC, het ingestelde vermogen en de gebruikte uitvoer |
| T144 | FT-991A (0.42): *Test zenden*, en daarna *Ja, maar geen vermogen* antwoorden | Geen melding meer dat de set de opdracht niet aannam. RigReady noemt het vermogen dat de set aangeeft en vraagt om de meter en de antenneaansluiting na te kijken |
| T145 | Windows-pc met een ingebouwde COM-poort en een set met een eigen RS-232-aansluiting (bijv. FTDX1200) daarop (0.43): *Zoek mijn set* | De set wordt gevonden op die COM-poort; de USB-geluidskaart staat er als *waarschijnlijk van deze set* bij |
| T146 | Windows, alleen een SignaLink of andere USB-geluidskaart aangesloten, doel FT8 met MSHV en met WSJT-X (0.43) | RigReady legt uit dat CAT ontbreekt en hoe je het programma zonder CAT gebruikt. *Vraag of probleem* zet een ingebouwde COM-poort en overgeslagen poorten in het logboek |
| T147 | MSHV met een FTDX3000, FTDX10 of FT-818 (0.43) | De naam bij *RIG* op de kaart staat precies zo in de lijst van MSHV |
| T148 | FT-991A in DATA-USB met DT GAIN heel laag (0.44): *Test zenden* en *Ja, maar geen vermogen* antwoorden. Daarna DT GAIN hoger en opnieuw | Eerst de tip over DT GAIN; de weg via *F*, *DT GAIN* en *MULTI* klopt met de set. Daarna zendt de set met vermogen en beweegt de ALC |

## Met een echte set getest

| Datum | Set | Computer | Programma | Versie | Uitslag |
|---|---|---|---|---|---|
| 22-12-2026 | Icom IC-9700 | Windows | niet genoteerd | 0.1 | T1 tot en met T15 goed (PD3PAM) |
| 22-12-2026 | Icom IC-7300 | Linux | JTDX | 0.3-test1 | Set gevonden, menu gelezen, alles goed doorlopen (PD3PAM) |
| 22-12-2026 | Icom IC-7300 | Linux | JTDX met GridTracker2 | 0.3 | T18: GridTracker2 herkend, de tip over Rig Control klopt (PD3PAM) |
| 22-12-2026 | geen | Windows | geen | 0.4 naar 0.5 | T23: bijwerken vanuit RigReady werkt (PD3PAM) |
| 22-12-2026 | Icom IC-9700 | Windows 11 | MMSSTV 1.13A | 0.6 | T32: zenden werkt op 115200; ontvangen nog te testen (PD3PAM) |
| 22-12-2026 | Icom IC-7300 | Windows | MMSSTV 1.13A | 0.6 | T32: zenden werkt met de set op 19200; 115200 staat niet in de lijst van MMSSTV (PD3PAM) |
| 22-12-2026 | Icom IC-7300 | Windows | MMSSTV 1.13A | 0.6 | T35: 115200 zelf getypt, zenden werkt (PD3PAM) |
| 22-12-2026 | Yaesu FTM-200D aan DigiRig | Linux | QSSTV 9.5.8 | 0.7-test1 | T38: Martin 1 op 144,500 MHz komt scherp over (PD3PAM) |
| 22-12-2026 | Icom IC-9700 | Windows | MMSSTV 1.13A | 0.6.1 | T32: plaatje van de FTM-200D op 144,500 MHz scherp ontvangen (PD3PAM) |
| 22-12-2026 | Icom IC-9700 | Windows | YONIQ 1.13.3 | niet genoteerd | T33: plaatje ontvangen en gezonden (PD3PAM) |
| 22-12-2026 | Yaesu FTM-200D aan DigiRig | Linux | QSSTV 9.5.8 | 0.7-test1 | Robot 36 van de IC-9700 ontvangen; eerst iets scheef, met Auto Slant aan recht (PD3PAM) |
| 22-12-2026 | Icom IC-7300 | Windows | Fldigi | 0.10 | T59 en T60: werkt, Hell 105 gezonden; ontvangen nog te testen, geen signalen op de band. Met of zonder flrig niet genoteerd (PD3PAM) |
| 22-12-2026 | Icom IC-7300 | niet genoteerd | JS8Call | 0.10 | Werkt; nog geen JS8-station ontvangen (PD3PAM) |
| 22-12-2026 | niet genoteerd | Windows en Linux (Wine) | KOGGE Chat | zonder RigReady | Ontvangen werkt; zenden nog niet geprobeerd (PD3PAM) |
| 23-12-2026 | niet genoteerd | Windows | KOGGE Chat | niet genoteerd | Zenden werkt ook (PD3PAM) |
| 23-12-2026 | Icom IC-7300 en IC-9700 | niet genoteerd | niet genoteerd | niet genoteerd | Werkt goed op allebei; of er met KOGGE Chat gezonden is, is niet genoteerd (PD3RAH) |
| 23-12-2026 | Icom IC-7300 | Linux | KOGGE Chat (Wine) | 0.12 | Set gevonden, kaart geeft COM35. Ontvangen en zenden werken, nadat het profiel van de geluidskaart in Linux was aangezet (stond op Uit). ACC/USB AF Output Level 75% geeft -21 dB (PD3PAM) |
| 23-12-2026 | Icom IC-7300 | Linux | KOGGE Chat (Wine) | 0.13 | Naam van de geluidskaart klopt. De kaart gaf COM1; KOGGE Chat werkt op COM1 en op COM34. COM1 was in Wine vastgezet, allebei wijzen ze naar dezelfde poort; 0.14 noemt ze allebei (PD3PAM) |
| 23-12-2026 | Icom IC-7300, met een DigiRig ernaast | Linux | KOGGE Chat (Wine) | 0.13 | Ontvangen en Tune werken op een COM1 die in Wine is vastgezet op de naam van de set (by-id). Na het aansluiten van de DigiRig moest de geluidskaart in KOGGE Chat opnieuw gekozen worden (PD3PAM) |
| 23-12-2026 | Yaesu FT-991A | Windows | WSJT-X | 0.14 | Eerste melding via *Delen*: gevonden op 38400 baud, zenden met vermogen werkt. Menu 062, 070 en 072 staan zoals RigReady adviseert, 073 op 50. Niet gemeld: ontvangen, en of de waarden gelijk zijn aan het scherm |
| 23-12-2026 | Icom IC-9700 | niet genoteerd | niet genoteerd | 0.15 (testversie) | T73 en T74: knoppen wijzigen en opnieuw uitlezen werkt goed, ook MONI en COMP (PD3PAM) |
| 23-12-2026 | Icom IC-7300 | niet genoteerd | niet genoteerd | 0.15 (testversie) | Knoppen buiten het menu uitlezen werkt goed; welke knoppen er gewijzigd zijn, is niet genoteerd (PD3PAM) |
| 23-12-2026 | Yaesu FT-991A | Windows | MMSSTV | 0.15 | Eerste SSTV-melding via *Delen*: gevonden op 38400 baud, zenden met vermogen werkt via CAT in DATA-USB. Menu 062, 070, 072 en 077 staan zoals RigReady adviseert; 074 staat op MIC, dat telt alleen bij FM. 073 op 100, 075 op 50. Niet gemeld: ontvangen, en SSTV in FM |
| 23-12-2026 | Yaesu FT-710 | Windows | JTDX | 0.16 | Eerste melding van een FT-710 via *Delen*: gevonden op de CP2105 (ID0800) op 38400 baud met Hamlib 4.7.2, zenden met vermogen werkt via CAT in DATA-USB. De geluidskaart heet *USB Audio Device*. 0.16 las de menu's van deze set nog niet, dus T87 tot en met T91 blijven open. Niet gemeld: ontvangen |
| 23-12-2026 | Yaesu FT-710 | Windows | JTDX | 0.17 | Tweede melding via *Delen*, nu met uitgelezen menu's: MOD SOURCE = USB (EX010414 = 1), RPTT SELECT = OFF (EX010417 = 0), USB MOD GAIN = 50 (EX010415) en USB OUT LEVEL = 50 (EX010411). Het uitlezen werkt dus en de standen passen bij het advies. Ze zijn niet met het scherm van de set vergeleken, dus de menu's blijven *uit de handleiding* en T88 blijft open |
| 24-12-2026 | Yaesu FTDX101MP | Windows | WSJT-X | niet genoteerd | Eerste melding van een FTDX101MP via *Delen* (Hamlib-model 1044): gevonden op 38400 baud, zenden met vermogen werkt via CAT in DATA-USB. De geluidskaart heet *2- USB AUDIO CODEC*. RigReady kende de menu's van deze set nog niet, dus T93 tot en met T97 blijven open. Niet gemeld: ontvangen |
| 24-12-2026 | Icom IC-9700 | Windows | AX25Chat | niet genoteerd | Packet op 144,925 MHz in FM-D: RigReady herkende FM-D niet, dus *Test besturing* was oranje en *Test zenden* weigerde. Ruis met open squelch (70 dB) heette te hard. Opgelost in 0.20; T100 is nog te doen (PD3PAM) |
| 24-12-2026 | Icom IC-9700 | Windows | AX25Chat | 0.20 | Packet op FM-D werkt nu. Niet apart gemeld: de knoppen in stap 4, het niveau bij ontvangen en het zenden, dus T100 en T101 blijven open (PD3PAM) |
| 24-12-2026 | Yaesu FT-818 met SCU-17, met een IC-9700 ernaast | Windows | WSJT-X | 0.20 | Allebei de sets gevonden; FT-818 op COM8, 38400 baud, PTT via CAT, geluidskaart *4- USB Audio CODEC*. Besturing toont DIG, ontvangen 62 dB nadat het RX-volume op de SCU-17 lager stond, zenden met 5 W. De eerste keer telde de zendtest niet mee, de tweede keer wel; de set begint pas na een paar tellen. Menu 14, 24 tot en met 27, 39 en 40 kloppen met het scherm; PKT RATE stond op 9600 en packet op 1200 baud werkte toch (PD3PAM) |
| 24-12-2026 | Yaesu FT-818 met SCU-17 | Linux (Zorin 18.1) | QSSTV | 0.20 | Eerste QSSTV-test met een set met CAT: gevonden op ttyUSB1, 38400 baud, PTT via CAT, *USB Audio CODEC*. Ontvangen goed (60 dB ruis in FM). Zenden goed en gedeeld, maar in DIG (USER-U), dus in USB. De melding maakte niet duidelijk dat PKT hier FM is; Daarna in PKT: heldere toon te horen op de IC-9700, in DIG niets. Van T105 nog open: een heel plaatje, en de uitleg in 0.21 (PD3PAM) |
| 24-12-2026 | Yaesu FT-818 met SCU-17 | Linux (Zorin 18.1) | QSSTV | 0.21 | Op PKT toont RigReady mode *0* en zendt het niet. Nagebootst met de set op PKT RATE 9600: dan meldt hij een code die Hamlib niet kent. Opgelost in 0.22, zie T106. In QSSTV zendt de set nog zonder geluid (PD3PAM) |
| 24-12-2026 | Yaesu FT-818 met SCU-17 | Linux (laptop, HP EliteBook 2170p) | AX25Chat, QSSTV | niet genoteerd | *Test zenden* geeft met de vaste USB-kabel een hoorbare toon; op de andere Linux-pc met een langere kabel alleen een draaggolf, oorzaak nog onbekend. RigReady vond de eerste QSSTV niet, en die toonde alleen *usbstream:CARD=CODEC* (waarschijnlijk de Flatpak). Met het gewone pakket staat *hw:CARD=CODEC,DEV=0* er wel. Audio Interface stond nog op PulseAudio. Van T107 nog open: de waarschuwing in 0.23 (PD3PAM) |
| 24-12-2026 | Yaesu FT-818 met SCU-17 | Linux | QSSTV 9.5.8 | niet genoteerd | Zenden en ontvangen met QSSTV werken: Scottie 2 uit MMSSTV kwam scherp binnen, zenden gaf eerst alleen een draaggolf en werkt nu met *Swap left and right channel* aan en het PipeWire-profiel van de kaart uit. PKTFM in de frequentielijst zet de set op PKT. De CAT-poort ging na opnieuw insteken van ttyUSB1 naar ttyUSB0. Van T108 nog open: de kaart in 0.23 (PD3PAM) |
| 24-12-2026 | Yaesu FT-991A | niet genoteerd | niet genoteerd | niet genoteerd | Alles klopt; instellingen die met opzet anders stonden, werden netjes gemeld |
| 24-12-2026 | Yaesu FTDX3000 | Windows 10 | niet genoteerd | niet genoteerd | Instellingen en zenden goed. Ontvangen heette te hard: 77 dB met DATA OUT LEVEL op 25, en op 20 ook nog; ander programma werkt goed op 24. Aangepast in 0.24, zie T110 |
| 24-12-2026 | Yaesu FT-991A of FTDX3000, met een HRI-200 (WIRES-X) aan USB | Windows 10 | niet genoteerd | niet genoteerd | Met de HRI-200 aangesloten bleef RigReady zoeken zonder een set te vinden; zonder HRI-200 lukte het. Daarna één keer een melding over Hamlib. Aangepast in 0.24, zie T109 |
| 24-12-2026 | Yaesu FTDX3000, met een HRI-200 (WIRES-X) aan USB | Windows 10 | niet genoteerd | 0.24 | T109: set gevonden met de HRI-200 aangesloten. T110: ontvangen goedgekeurd op 69 dB met DATA OUT LEVEL op 25 en het invoervolume van Windows op 54. De melding *aan de harde kant* (boven 70 dB) is dus nog niet gezien |
| 25-12-2026 | Yaesu FT-991A, met een SCU-17 zonder set aan USB | niet genoteerd | niet genoteerd | niet genoteerd | De SCU-17 verstoorde het zoeken; de set werd pas gevonden nadat de SCU-17 twee keer was losgehaald. Aangepast in 0.25, zie T111 |
| 25-12-2026 | Yaesu FTDX3000, met een SCU-20 aan USB | Windows, versie niet genoteerd | niet genoteerd | 0.25 | Set gevonden met de SCU-20 aangesloten. Windows noemt de SCU-20 *Prolific USB to serial*, dus geen Silicon Labs-chip zoals in de SCU-17. |
| 26-12-2026 | Yaesu FT-991A, met twee SCU-17's aan USB (elk aan een FTM-400) | Windows 11 Home 26H2 (26300.10253) | niet genoteerd | 0.26 | T111: set direct gevonden, met beide SCU-17's aangesloten. Daarvoor, waarschijnlijk met 0.24, moesten ze los. Andersom ingestoken niet geprobeerd |
| 28-12-2026 | Yaesu FT-818 en Yaesu FTM-200D aan DigiRig | Linux | niet genoteerd | 0.29-test1 | Werkt op allebei. Gevraagd was de uitleg over delen bij Packet (T119); doel en antwoorden zijn niet apart gemeld (PD3PAM) |
| 28-12-2026 | Icom IC-9700 | Windows | niet genoteerd | niet genoteerd | Werkt; welke stappen en welk doel is niet gemeld (PD3PAM) |
| 28-12-2026 | Yaesu FT-991 (zonder A, ID0570) | Windows | Fldigi | 0.29 | Eerste melding van een FT-991 via *Delen*, twee keer door hetzelfde station: zenden met vermogen werkt (Hamlib 4.7.2, CP2105). Menu 062 op OTHERS, 070 op REAR, 072 op USB en 073 op 50. Niet gemeld: ontvangen, en of Fldigi zelf werkt met de kaart |
| 29-12-2026 | Icom IC-9700 | Linux | JTDX | 0.32-test1 | T125 deels: gedeeld met roepnaam vanuit stap 5. De roepnaam stond met deze set al op de lijst en kwam er niet dubbel bij. Goedkeuren van een nieuwe regel op ied.nl is nog niet geprobeerd (PD3PAM) |
| 29-12-2026 | Icom IC-7610 | Windows | WS | niet genoteerd | Eerste melding van een IC-7610 via *Delen* (Hamlib-model 3078): gevonden op 115200 baud, zenden met vermogen werkt via CAT in USB-D. De geluidskaart heet *USB Audio CODEC*. RigReady kende de menu's van deze set nog niet, dus T128 tot en met T132 staan nog open |
| 29-12-2026 | Icom IC-7610 | Windows | WS | 0.33 | Tweede melding via *Delen*, nu met uitgelezen menu's: DATA1 MOD = USB, USB SEND = OFF, USB MOD Level = 51%, AF Output Level = 50% en CI-V USB Port = Unlink from [REMOTE]. Alle vijf menu's geven antwoord en passen bij het advies; zenden met vermogen werkt (Hamlib 4.7.2, CP2102 met *IC-7610 A* in de naam). |
| 29-12-2026 | Icom IC-7610 | Windows | WS | 0.33 | Zelfde station, met het scherm vergeleken. T128 en T130: alles gelijk, op twee na. USB MOD Level stond op 50% en RigReady toonde 51% (verkeerd afgerond). COMP staat in USB-D1 altijd uit en kan niet aan, maar RigReady toonde ON. Beide aangepast in 0.34. T129 goed: met DATA1 MOD op ACC waarschuwt RigReady |
| 29-12-2026 | Icom IC-7300 en IC-9700 | niet genoteerd | geen | niet van toepassing | T75, op de set zelf bekeken in USB-D: de IC-7300 toont COMP, maar hij is niet te schakelen; de IC-9700 toont hem niet. Bij beide weggehaald in 0.35 (PD3PAM) |
| 30-12-2026 | Icom IC-9700 | Windows 11 25H2 | WS | 0.38 | FT8, T135 en T136 goed voor de invoer: met Voice Clarity aan komt de waarschuwing, de knop opent het goede scherm in Windows. Stond de set op FM-D, dan meldt RigReady dat uitlezen niet lukt; op USB-D wel. Besturing goed, ontvangen 60 dB, zenden met vermogen, gedeeld met roepnaam. Punt: na het delen was niet duidelijk in welke stap je was; aangepast in 0.39 (T139) (PD3PAM) |
| 30-12-2026 | Icom IC-7300 | Windows 11 23H2 | WS | 0.38 | FT8, T138 goed voor de invoer: geen waarschuwing, want deze Windows heeft de keuze bij de microfoon niet. Set gevonden, menu's goed, besturing goed, ontvangen 55 dB, zenden met vermogen, gedeeld met roepnaam. Ook hier was na het delen niet duidelijk in welke stap je was (T139, 0.39) (PD3PAM) |
| 30-12-2026 | niet genoteerd | Windows | niet genoteerd | 0.39 | T139 goed: na het delen springt het scherm niet meer heen en weer tussen stap 5 en 6 (PD3PAM) |
| 30-12-2026 | Yaesu FT-991A | Windows 11 | Fldigi | 0.39 | Set gevonden, menu's goed, ontvangen 63 dB, maar *Test zenden* gaf geen vermogen; Fldigi met de instellingen van de kaart wel. De testtoon was 9 dB zachter dan Fldigi standaard zendt. Aangepast in 0.40; T140 moet uitwijzen of dat de oorzaak was |
| 30-12-2026 | Icom IC-7300 | niet genoteerd | niet genoteerd | 0.40 | T141: *Test zenden* geeft vermogen, 50% van 100 watt. ALC niet gemeld (PD3PAM) |
| 30-12-2026 | Yaesu FT-991A | Windows 11 | Fldigi | 0.40 | T140 niet goed: ook met de hardere toon, en RigReady op 100 in de Volumemixer, geeft *Test zenden* geen vermogen; Fldigi wel. De oorzaak is nog niet bekend. In 0.41 leest RigReady daarom de meters van de set tijdens het zenden, zie T143 |
| 30-12-2026 | Icom IC-7300 of IC-9700 (niet genoteerd welke) | niet genoteerd | niet genoteerd | 0.41 | T142 op laag vermogen: set op 5%, meter van de set en RigReady allebei 5%. Ontvangen 62 dB, ALC vol. Telt niet: 0.41 las de cijfers bij een ALC van nul of vol verkeerd, dus die 5% kan ook het ingestelde vermogen zijn. T142 opnieuw doen met 0.42, het liefst ook op half vermogen (PD3PAM) |
| 30-12-2026 | Yaesu FT-991A | Windows 11 | Fldigi | 0.41 | T143: de set zendt, maar RigReady meldde ten onrechte dat hij de opdracht niet aannam. Hamlib 4.7.2 schrijft een ALC van nul als 0, en dat las RigReady als PTT uit. Goed gelezen: ALC 0, vermogensmeter ongeveer 9%, ingesteld op 15%. De set geeft dus vermogen; waarom dat niet te zien was, is nog niet bekend. Opgelost in 0.42, zie T144 |
| 30-12-2026 | Icom IC-9700 | niet genoteerd | niet genoteerd | niet genoteerd (0.42 was net uit) | T142 goed: vermogen ingesteld op 20, 30 en 50%, RigReady gaf 17, 25 en 50% aan. Dat wijkt iets af van de instelling, dus het is echt de meter. De stand van de PO-meter op de set zelf is niet gemeld (PD3PAM) |
| 30-12-2026 | Yaesu FT-991A | Windows 11 | Fldigi | niet genoteerd | Oorzaak van *geen vermogen* gevonden: DT GAIN stond te laag. In USB werkte het wel, in DATA-USB niet. Menu 070, 072, 106 en 109 stonden goed. Tip in 0.44, zie T148 |
| 30-12-2026 | Yaesu FT-991A | Windows 11 | Fldigi | 0.43 | T144 goed: geen onterechte melding meer. Met DT GAIN hoger geeft de set 16,6% bij 16% ingesteld, eerder ongeveer 9% bij 15%. De ALC sloeg vol uit. Gedeeld |
