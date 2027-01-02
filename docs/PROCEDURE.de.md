# Anleitung RigReady

Du brauchst: dein Funkgerät, ein USB-Kabel zum Computer und eine Antenne oder Dummyload.

## Starten

RigReady öffnet sich in einem eigenen Fenster. Geht das nicht, öffnet es sich im Browser; unter Windows kannst du das auch selbst im
Startmenü wählen (*RigReady (im Browser)*). Oben rechts wählst du Niederländisch, Englisch oder Deutsch. Hell oder dunkel folgt deinem
System. Zum Ausprobieren ohne Funkgerät wähle *RigReady (Beispiel ohne Funkgerät)* im Startmenü oder gib unter Linux `rigready --demo` ein.
Das Beispiel sucht nie nach deinem eigenen Gerät. Oben steht dann immer ein oranger Balken; mit *Mein echtes Gerät suchen* kommst du zum normalen RigReady.

Auf Linux brauchst du die `.deb`-Datei. Die Windows-Version startet dort manchmal auch, über Wine, findet dein Funkgerät dann aber nicht;
RigReady meldet das oben im Fenster.

## 1 Ziel

Wähle zuerst, was du machen willst, und dann mit welchem Programm. In dieser Version: FT8 oder FT4 mit WSJT-X, JTDX, MSHV, WS (früher WSJT-X
Improved) oder WSJT-Z. Du siehst, welche davon auf diesem Computer sind. Was mit *später* markiert ist, funktioniert noch nicht. Ein
anderes Programm kannst du jederzeit wählen: Klicke oben auf *Ziel*. WSJT-X und WSJT-Z speichern ihre Einstellungen am selben Ort;
was du in einem einträgst, gilt also auch im anderen.
Unter Windows sucht RigReady an den üblichen Stellen und über die Verknüpfungen auf dem Desktop und im Startmenü. Steht dort *nicht gefunden*,
obwohl du das Programm hast, starte es kurz oder wähle es einfach: Der Rest funktioniert genauso. MSHV hat keinen festen Ordner.
Hast du das Programm noch nicht, klicke auf *Herunterladen* neben *nicht gefunden*: Die Downloadseite des Herstellers öffnet sich im Browser. Damit ist das
Programm noch nicht gewählt; klicke dafür auf den Rest des Feldes.

Für **JS8** wählst du JS8Call. Für **Hell, PSK und RTTY** (und die anderen digitalen Betriebsarten) wählst du Fldigi. Dein Funkgerät steht dafür wie
bei FT8 in USB mit Ton vom Computer, also prüft RigReady dieselben Menüs.

Für **KOGGE** wählst du KOGGE Chat, ein Programm zum Chatten mit freiem Text. Es ist ein Windows-Programm und noch eine Beta. Unter Linux läuft es in Wine. Auch dafür prüft RigReady
dieselben Menüs wie für FT8. Die Versionsnummer im Namen der Datei ändert sich, deshalb führt der Link zur Downloadseite.

Für **SSTV** wählst du unter Windows MMSSTV oder YONIQ und unter Linux QSSTV. YONIQ wird meist über MMSSTV
installiert; RigReady sieht dann nur YONIQ. Wählst du ein anderes Ziel, bleibt das gefundene Funkgerät stehen, aber du beginnst wieder bei
den Menüs und Tests: Die sind je Ziel anders.

Für **Packet** (Chat, BBS und APRS) wählst du AX25Chat, unter Windows oder Linux. Es ist nur auf Niederländisch. Hast du es noch nicht, führt ein Link zur
Downloadseite. AX25Chat auf einem Raspberry Pi richtest du auf dem Pi selbst ein, nicht mit RigReady.

## 2 Verbindung

Der Port deines Funkgeräts kann nur von einem Programm gleichzeitig benutzt werden. Läuft ein Programm, das den Port belegen kann, zum
Beispiel Ham Radio Deluxe, dann nennt RigReady es. Schließe es zuerst. RigReady schließt nie selbst ein Programm.

**Nur dein FT8-Programm** ist die einfachste Wahl. Benutzt du **Ham Radio Deluxe** (HRD, nur unter Windows), dann behält HRD den Port und
dein FT8-Programm läuft über HRD. Die Schritte 3 bis 5 macht RigReady trotzdem selbst, bei geschlossenem HRD: So kann es deine Menüs lesen
und sicher testen. Auf der letzten Seite öffnest du HRD.

**AX25Chat** geht nicht über HRD: Es steuert das Funkgerät selbst, mit Hamlib. Ist AX25Chat noch offen, nennt RigReady es. Schließe es, bevor du suchst.

**JS8Call** geht auch über HRD. **Fldigi** nicht, aber über **flrig**. Mit *flrig* richtest du flrig zusammen mit
Fldigi neu ein; lass es dann bis zur letzten Seite geschlossen. *Nur Fldigi* ist einfacher.

**flrig oder CAT4OM läuft schon?** Wähle *Über flrig, das schon läuft* oder *Über CAT4OM, das schon läuft*. Dann bleibt dieses Programm offen. Siehe
*Über flrig oder CAT4OM, das schon läuft* weiter unten.

**KOGGE Chat** geht nicht über HRD: Es steuert das Funkgerät selbst und hält den COM-Port belegt, solange es läuft. Schließe es, bevor du suchst.

**MMSSTV** geht auch über HRD. **YONIQ** nicht: Es steuert das Funkgerät über OmniRig, und OmniRig will den Port für sich allein. Benutze also
OmniRig und HRD nicht gleichzeitig.

## 3 Gerät suchen

Schalte das Funkgerät ein und schließe eine Antenne oder Dummyload an: Manche Geräte senden ganz kurz, wenn ein Programm den Port öffnet.
RigReady probiert die bekannten Geräte und Geschwindigkeiten an jedem USB-Port (unter Windows auch an einem eingebauten COM-Port) und hört nach anderthalb Minuten auf. Danach siehst du
Gerät, Port, Geschwindigkeit und Soundkarte. Sind mehrere Geräte angeschlossen, wählst du eines aus.

- **Port ist belegt:** Schließe das genannte Programm und klicke auf *Erneut suchen*.
- **Interface ohne Funkgerät (SCU-17):** ein SCU-17 hat denselben USB-Chip wie ein FT-991A. Nur daran, dass keine Antwort kommt, merkt RigReady, dass kein Funkgerät
  daran hängt. Deshalb probiert es die Ports abwechselnd, und dein Gerät muss nicht warten. Das Interface darf angeschlossen bleiben.
- **Das reicht, weiter:** ist dein Gerät schon gefunden, während RigReady noch andere Ports probiert, musst du darauf nicht warten.
- **Port reagiert nicht:** ein USB-Gerät hielt die Suche auf und RigReady hat es übersprungen. Gehört es nicht zu deinem Funkgerät, ziehe es ab und suche noch einmal.
- **Yaesu HRI-200 (WIRES-X):** RigReady erkennt dieses Kästchen am Namen und sendet nichts dorthin, denn daran hängt ein anderes Funkgerät. Es darf angeschlossen bleiben.
- **Kein Funkgerät gefunden:** Du siehst, was gefunden wurde. Prüfe, ob das Gerät eingeschaltet und der Treiber installiert ist.
- **Nur eine Soundkarte (SignaLink):** Ein SignaLink regelt den Ton und das Senden, aber nicht die Steuerung (CAT). Schließe auch das CAT-Kabel deines Geräts an.
  Unter Windows darf das auch ein eingebauter COM-Port sein. Ohne CAT richtet RigReady dein Gerät nicht ein, es sagt aber, wie du WSJT-X, JTDX, JS8Call oder
  MSHV trotzdem benutzt.
- **Ansehen, was wir versucht haben:** jeder Versuch, mit der Antwort deines Funkgeräts oder des Computers. Nützlich zum Mitschicken.
- **In RigReady selbst ist etwas schiefgegangen:** unser Fehler, nicht dein Funkgerät. Klicke auf *Angaben senden*, dann können wir es beheben.
- **Welches Funkgerät ist es?** FT-817, 818, 857 und 897 geben dem Computer dieselbe Antwort. Wähle selbst, welches du hast. Sie haben kein eigenes USB;
  du brauchst dafür ein Interface mit CAT und Ton, zum Beispiel ein SCU-17.
- **Yaesu FT-710:** Anschluss und Einstellungen stehen weiter unten bei *Yaesu FT-710*.
- **Yaesu FTDX101D und FTDX101MP:** Anschluss und Einstellungen stehen weiter unten bei *Yaesu FTDX101D und FTDX101MP*.
- **Icom IC-7300MK2:** Anschluss und Einstellungen stehen weiter unten bei *Icom IC-7300MK2*.
- **Icom IC-7610:** Anschluss und Einstellungen stehen weiter unten bei *Icom IC-7610*.
- **Xiegu G90:** hat kein eigenes USB; lies *Xiegu G90* weiter unten, bevor du das Kabel anschließt.
- **DigiRig:** RigReady sieht den DigiRig, aber nicht, welches Funkgerät daran hängt. Ein FT-817, 818, 857 oder 897 mit CAT-Kabel wählst du selbst, siehe *Ein FT-817, 818, 857 oder 897 an einem
  DigiRig oder microHAM*. Für Packet und SSTV wählst du das Gerät selbst, siehe *Ein Funkgerät ohne
  CAT an einem DigiRig*. Ein Gerät, das nur FM kann, eignet sich nicht für FT8 auf den üblichen Frequenzen.
- **AIOC:** Auch den sieht RigReady, aber nicht, welches Handfunkgerät daran hängt. CAT probiert es dort nicht, denn davon kann das Gerät kurz senden.
  Wähle Packet und gib dein Gerät selbst an, siehe *Ein Handfunkgerät an einem AIOC*.
- **Wahrscheinlich von diesem Gerät:** Windows hat nicht mitgeteilt, zu welchem Gerät die Soundkarte gehört. Es ist die einzige, also stimmt es fast immer.
  Hat dein Gerät ein eigenes Kabel für die Steuerung und gibt es mehrere Soundkarten, wählst du selbst die richtige.
- **Sendet dein Interface selbst, wie ein SignaLink?** RigReady fragt das, wenn dein Gerät ein eigenes Kabel für die Steuerung hat. Ein SignaLink schaltet das
  Gerät auf Senden, sobald Ton aus dem Computer kommt, sieht für den Computer aber aus wie eine normale Soundkarte. Wähle *Ja* bei einem SignaLink oder einem anderen
  Interface, das bei Ton sendet: Der Test spielt dann nur den Ton ab, und dein Programm bekommt PTT auf VOX, oder in MSHV auf *PTT OFF*. Die Frequenz läuft weiter
  über CAT, außer bei MMSSTV und YONIQ: Die benutzen CAT auch zum Senden, dort bleibt CAT also aus. Weißt du es nicht, wähle *Nein*; du kannst es später ändern.
  Für AX25Chat fragt RigReady das nicht, denn das kann CAT nicht nur für die Frequenz benutzen.

### Gerät und Port selbst wählen

RigReady sucht immer zuerst selbst. Findet es nichts, steht unter der Meldung *Ich weiß selbst, welches Gerät und welcher Port es ist*. Wähle dort dein Gerät und den Port und klicke auf *Dieses Gerät probieren*.
RigReady probiert dann nur diesen Port, mit allen Geschwindigkeiten, die zum Gerät gehören.

- **Beim Port nicht sicher?** Dann probiere nicht einfach einen aus: An einem falschen Port kann ein Gerät ganz kurz senden. Schließe zuerst eine Antenne oder Dummyload an. In Windows siehst du die
  Ports im Geräte-Manager: Zieh das Kabel ab und schau, welcher verschwindet.
- **Welche Geräte:** alle, die RigReady kennt, und außerdem Geräte von Kenwood (wie TS-480, TS-590 und TS-890), Elecraft (K2, K3, K4, KX2, KX3), Icom (wie IC-7000, IC-7700 und IC-7800) und Xiegu. Sie laufen über Hamlib.
- **Welche nicht:** Geräte, die RigReady nicht sicher senden und wieder aufhören lassen kann, wie IC-706, IC-718, IC-756PRO und ältere Yaesu. Fehlt deins, klicke auf *Frag uns um Hilfe*.
- **DigiRig, microHAM und andere virtuelle Ports:** Dort bleibt RTS aus, weil das Gerät dadurch senden kann.
- **Icom und Xiegu:** Die CI-V-Adresse muss noch die ab Werk sein.
- **Menüs:** Bei einem Gerät, das RigReady noch nicht kennt, kann es die Menüs nicht prüfen.
- **Kein Datenmodus:** Kennt Hamlib bei deinem Gerät keinen Datenmodus, steht auf der Karte *Mode: None*. Stelle das Gerät dann selbst auf USB.

Ausprobiert mit simulierten Geräten (TS-590SG, IC-7000, FT-991A und FT-857), noch nicht mit einem echten.

## 4 Menüs

RigReady liest die Menüs aus, die für FT8, SSTV oder Packet wichtig sind. Was geändert werden muss, steht oben in Orange, mit dem Grund dazu. Ändere es am
Gerät und klicke auf *Erneut auslesen*. *Aus dem Handbuch* heißt: noch nicht mit einem echten Gerät verglichen.

RigReady ändert selbst keine Menüs. Eine Ausnahme steckt in Hamlib, dem Hilfsprogramm, das auch WSJT-X benutzt: Beim FT-991 und FT-991A
stellt es das Menü 032 CAT TOT auf 100 ms.

Manche Menüs kann der Computer nicht auslesen, zum Beispiel beim FT-817, 818, 857 und 897. Dann steht dort *selbst prüfen*. Prüfe sie am Gerät, bevor du testest.
Beim Test der Steuerung siehst du aber, ob DIG MODE (Menü 26 des FT-817 und 818, Menü 038 des FT-897) stimmt: Dort muss *DIG (USER-U)* stehen, nicht *DIG (RTTY)*.

### Tasten außerhalb des Menüs

Auch Tasten auf dem Bildschirm oder an der Front deines Geräts zählen. RigReady liest sie beim FT-991, FT-991A, FTDX3000, FT-710, FTDX101D/MP, IC-7300, IC-7300MK2, IC-7610 und IC-9700 aus, und nur wenn das Gerät auf
DATA-USB, DATA-LSB, USB-D oder LSB-D steht. Steht es anders, bittet RigReady dich, das zuerst zu ändern. RigReady verstellt sie nicht.
Für Packet und SSTV in FM-D liest RigReady beim IC-9700 eine eigene Liste: FILTER auf FIL1, und TSQL, TONE, DUP, NR, AN und VOX aus. P.AMP, ATT und MONI sind frei.
Mit TSQL empfängst du kein Packet, und mit DUP sendest du auf einer anderen Frequenz. Bei den anderen Geräten werden die Tasten für FM noch nicht ausgelesen. Antwortet dein Gerät bei einer Taste nicht, dann steht dort *selbst prüfen*.

| Yaesu | Icom | Empfehlung | Warum |
|---|---|---|---|
| WIDTH | FILTER (BW) | 3000 Hz (Icom und FT-710: oder breiter, FTDX3000: 2400 Hz) | Schmaler lässt Stationen weg. Kurz in Ordnung, wenn eine starke Station stört |
| R.FIL (FTDX101) | | 3 kHz oder 12 kHz | Kommt vor WIDTH; schmaler lässt Stationen weg |
| NAR | | OFF | Schaltet ein schmales Filter ein |
| DNR | NR | OFF | Rauschunterdrückung für Sprache verzerrt digitale Signale |
| DNF | AN (auto notch) | OFF | Hält ein digitales Signal für einen Pfeifton und entfernt es |
| NOTCH | MN (manual notch) | OFF | Schneidet ein Stück aus dem Empfang |
| CONTOUR | | OFF | Formt den Klang für Sprache |
| PROC | | OFF | Macht dein Signal breit und verzerrt |
| VOX | VOX | OFF | Sonst kann das Funkgerät bei jedem Ton von selbst senden |
| MIC EQ | | OFF | Equalizer für das Mikrofon |
| NB | NB | frei, am besten aus | Hilft nur bei tickenden Störungen |
| AGC | AGC | frei, am besten FAST | Nach einer starken Station hörst du die schwachen schnell wieder |
| IPO | P.AMP | frei | Vorverstärker: unten auf KW meist nicht nötig, weiter oben und auf VHF/UHF kann er helfen |
| ATT | ATT | frei, normalerweise aus | Nur an, wenn starke Stationen den Empfänger übersteuern |
| MONI | MONI | frei | Ein: du hörst selbst, was du sendest |

Wo du sie findest, steht in RigReady klein darüber. Beim FT-991(A) sind sie hinter *F(M-LIST)*. Beim IC-7300 und IC-9700 haben NB, NR und NOTCH eine eigene Taste (NOTCH wechselt
zwischen AN, MN und aus). Der Rest ist hinter *FUNCTION*. Beim FT-710 haben DNR, NAR, NB
und VOX eine eigene Taste; DNF, AGC, IPO und ATT stehen unten auf dem Bildschirm. Beim FTDX101 sind WIDTH, NOTCH und CONTOUR Drehknöpfe,
DNR, DNF, NB, MONI und VOX haben eine eigene Taste, und ATT, IPO, R.FIL und AGC stehen unten auf dem Bildschirm. Beim IC-7610 haben NR und NB eine eigene Taste, NOTCH und MONI sind auf dem Bildschirm hinter *MENU*, und ATT, P.AMP, AGC und VOX liegen bei den *Multi-function*-Tasten auf dem Bildschirm. COMP fehlt bei Icom: In USB-D lässt es sich nicht umschalten. Für die Filterbreite beim Icom berührst du das Filtersymbol (FIL) eine Sekunde und wählst *BW*.

### Daten von ied.nl

Welche Menüs wichtig sind und mit welcher Geschwindigkeit ein Gerät bei anderen funktionierte, holt RigReady beim Start und danach jeden Tag von ied.nl. So kann ein Gerät oder
Menü ohne neue Version dazukommen. Ohne Internet benutzt es die zuletzt geholte oder die eingebaute Liste. Dabei werden nur die Version, Windows oder Linux und eine zufällige
Nummer gesendet, um zu zählen, wie viele RigReady benutzen. Unter *Über* siehst du, welche Liste du hast.

## 5 Testen

1. **Steuerung** liest Frequenz und Betriebsart. Für FT8 muss das Gerät auf USB-D (Icom) oder DATA-USB (Yaesu) stehen.
   Für Packet ist es FM-D oder DATA-FM auf 2 m und 70 cm (PKT am FT-817, 818, 857 oder 897) und USB-D oder DATA-USB auf KW.
   Für SSTV hängt es vom Band ab: LSB-D oder DATA-LSB auf 80 und 40 Meter, USB-D oder DATA-USB auf den höheren KW-Bändern, und ab 28 MHz
   auch FM-D oder DATA-FM (auf 144,500 MHz üblich).
2. **Empfangen** hört 10 Sekunden zu. Der Pegel entspricht ungefähr der Anzeige in WSJT-X. 15 bis 70 dB sind gut; etwa 30 dB nur mit Rauschen
   sind ideal. In FM mit offener Rauschsperre (Packet, SSTV auf 2 m) ist das Rauschen viel lauter: dort sind bis 76 dB gut.
   Darüber funktioniert es noch, aber mit wenig Platz für starke Stationen; ab 80 dB, oder wenn der Ton ständig an die Grenze stößt, ist es zu
   laut. Stelle zuerst den Pegel im Menü des Geräts niedriger (bei Yaesu oft DATA OUT LEVEL). Ist er schon niedrig, stelle in Windows die
   Eingangslautstärke niedriger: Windows+R, `mmsys.cpl`, Reiter *Aufnahme*, Doppelklick auf die Soundkarte des Geräts, Reiter *Pegel*.
3. **Senden** lässt das Gerät 2 Sekunden einen Ton von 1500 Hz senden, auf der eingestellten Frequenz. Das geht nur, wenn du das
   Häkchen setzt, das Gerät in der richtigen Betriebsart ist, die Frequenz in einem Amateurband liegt und eine Soundkarte da ist. Der Befehl
   zum Aufhören wird schon vorher mitgegeben, also hört das Gerät auch auf, wenn RigReady mittendrin beendet wird. Meldet RigReady, dass
   es nicht sicher ist, ob das Gerät aufgehört hat, sieh am Gerät nach und schalte es notfalls aus.
   Fällt die Steuerung beim Senden aus, stoppt RigReady den Ton und gibt den Befehl zum Aufhören noch einmal. Der Ton dauert nie länger als 8 Sekunden.
   Eine Ursache kann Hochfrequenz auf den Kabeln sein: Versuche weniger Leistung, eine Dummyload oder einen Ferritkern um das CAT-Kabel. Sendet dein Interface bei
   Ton selbst, wie ein SignaLink, antworte in Schritt 3 mit *Ja* auf diese Frage.
   Hast du dort *Ja* gewählt, spielt RigReady nur 2 Sekunden den Ton ab und gibt keinen Sendebefehl. Danach fragt es dein Gerät, ob es aufgehört hat.
   Sendet das Gerät nicht, achte auf das PTT-Lämpchen des Interface: Bleibt es aus, kommt zu wenig Ton aus dem Computer; leuchtet es, prüfe das Kabel zum Gerät und
   die Steckbrücken. Sendet es ohne Leistung, drehe den TX-Regler des Interface weiter auf.
   Der Ton ist ungefähr so laut wie der von Fldigi. Sendet das Gerät ohne Leistung, stelle in Windows die Ausgabelautstärke der Soundkarte höher
   (Windows+R, `mmsys.cpl`, Reiter *Wiedergabe*, Doppelklick auf die Soundkarte des Geräts, Reiter *Pegel*) und prüfe im Lautstärkemixer, ob RigReady nicht
   leise oder stumm gestellt ist. Beim Test darf die ALC-Anzeige ausschlagen. Bei FT-991(A), FTDX3000, IC-7300 und IC-9700 liest RigReady beim Senden auch die Leistungsanzeige und die ALC. Die Leistungsanzeige
   steht beim Ergebnis, und alles kommt ins Protokoll, wenn du ein Problem meldest.
   Siehst du selbst keine Leistung, RigReady aber schon, prüfe, ob die Anzeige am Gerät auf PO steht und ob ein separates Messgerät am richtigen Antennenanschluss sitzt.
   **FT-991 und FT-991A:** Bleibt die ALC in DATA-USB auf null und kommt wenig oder keine Leistung, während es in normalem USB geht, stelle *DT GAIN* höher:
   Taste *F (M-LIST)*, mit *FWD* oder *BACK* zu *DT GAIN* blättern, auf *DT GAIN* tippen und an *MULTI* drehen. Das ist der Eingangspegel in DATA. RigReady kann ihn nicht auslesen. Drehe, bis die ALC sich gerade bewegt.
   Hängt eine Endstufe hinter deinem Gerät, schalte sie während des Tests auf Standby. Stelle den Sendepegel danach in dem Programm ein, das du benutzen wirst.

### Audioverbesserungen in Windows

Windows kann den Ton selbst bearbeiten, in Windows 11 zum Beispiel mit Voice Clarity. Das ist für Sprache und Musik gedacht und kann das Signal deines
Funkgeräts sehr leise machen oder ganz entfernen. Bei FT8 und FT4 merkst du das nicht immer: Starke Stationen kommen normal an, während du schwache verpasst.

RigReady liest unter Windows, ob die Audioverbesserungen für die Soundkarte deines Funkgeräts aus sind. Sind sie eingeschaltet oder hast du nie etwas gewählt,
siehst du in Schritt 5 und auf der Karte eine Warnung, auch wenn der Pegel gut ist. *Eingabe in Windows öffnen* und *Ausgabe in Windows öffnen* führen zur Seite deiner Soundkarte (sonst zu *Sound*); mit
*Noch einmal nachsehen* liest RigReady die Einstellung erneut. Schalte zuerst die Audioverbesserungen aus und stelle erst danach den Pegel ein: Ohne den
Filter kann er viel höher sein. Findet RigReady keinen Filter bei deiner Soundkarte, siehst du keine Warnung.
In Windows 11 23H2 gibt es diese Wahl beim Mikrofon zum Beispiel oft nicht; seit 24H2 gehört Voice Clarity zu Windows. Linux betrifft das nicht.

Schalte es für die Soundkarte deines Funkgeräts aus, bei der Eingabe (Empfang) und bei der Ausgabe (Senden):

- **Windows 11:** *Einstellungen*, *System*, *Sound*. Klicke unter *Eingabe* auf die Soundkarte deines Funkgeräts, oft *USB Audio CODEC*, und stelle
  *Audioverbesserungen* auf *Aus*. Mache unter *Ausgabe* dasselbe.
- **Windows 10 und 11:** Drücke Windows+R, gib `mmsys.cpl` ein und drücke Enter. Doppelklicke auf dem Reiter *Aufnahme* auf die Soundkarte deines Funkgeräts. Schalte auf dem
  Reiter *Verbesserungen* oder *Erweitert* die Verbesserungen aus. Mache auf dem Reiter *Wiedergabe* dasselbe. Gibt es diese Wahl nicht, hat diese Karte keine Verbesserungen.

Teste danach noch einmal. RigReady ändert diese Einstellung nicht selbst. Steckst du das Funkgerät an einen anderen USB-Anschluss, prüfe es erneut: Windows sieht es
oft als neue Soundkarte und schaltet die Audioverbesserungen wieder ein.

### Tests überspringen

Du darfst Tests überspringen. Die Karte sagt dann, was noch nicht getestet ist. Hat dein Gerät gesendet, aber du hast *Hat dein Funkgerät gesendet?* noch nicht
beantwortet, steht diese Frage auch auf der Karte. Ohne Antwort zählt der Sendetest nicht und du kannst nicht teilen.

### Teilen, was funktioniert hat

Hast du gesehen, dass das Gerät mit Leistung sendet, steht bei FT8 und SSTV oben *Dein … funktioniert!*, mit dem Knopf *Mein … teilen* und was gesendet wird und
was nicht. Nichts wird gesendet, bevor du auf diesen Knopf klickst, und du darfst es überspringen. Sind alle Tests gut, geht RigReady nach dem Teilen weiter zu Schritt 6, mit dem Dank oben. *Ansehen, was mitgeschickt wird* zeigt alles: Gerät, Geschwindigkeit, Betriebsart, Soundkarte, USB-Chip ohne Seriennummer, ausgelesene Menüeinstellungen, dein
Programm, Versionen und die zufällige Nummer. Dort kannst du auch die Firmware deines Geräts eintragen; dann geht sie mit. Bei Packet sagt
RigReady nur, dass dein Gerät funktioniert: AX25Chat fragt selbst nach dem Teilen, oben im Tab *Set*, und auch dort wird erst nach deinem Klick etwas gesendet.

**Auf die Teilnehmerliste.** Über dem Teilen-Knopf ist ein leeres Feld für dein Rufzeichen. Trägst du es ein, dann steht es mit deinem Funkgerät auf der
Teilnehmerliste auf ied.nl, für alle lesbar, nachdem der Betreuer es geprüft hat. Lässt du das Feld leer, wird dein Rufzeichen nicht gesendet; dein Test
zählt genauso. `/P` und Ähnliches lässt RigReady weg. RigReady speichert dein Rufzeichen nicht; beim nächsten Funkgerät trägst du es wieder ein. Hast du
schon früher geteilt oder möchtest du von der Liste herunter? Schreibe über das Kontaktformular auf ied.nl.

**Übersprungen?** Dann fragt RigReady beim nächsten Start noch einmal, bei Schritt 1. Mit *Mein … teilen* wird gesendet, was beim letzten Mal funktioniert hat,
ohne neuen Test. Nach *Nein, danke*, oder wenn du RigReady schließt, kommt die Frage zu diesem Test nicht wieder. Bis dahin steht das Ergebnis nur auf deinem eigenen Computer.

**Keine Antwort von ied.nl.** RigReady wartet 45 Sekunden. Kommt keine Antwort, ist es wahrscheinlich doch angekommen, und das steht dann auch da. Noch einmal teilen ist in
Ordnung: Du zählst nur einmal. Steht da, dass das Teilen nicht geklappt hat, gab es keine Verbindung oder der Server hat abgelehnt; versuche es später noch einmal.

**Noch einmal testen.** Liest eine neuere Version mehr Menüs eines Funkgeräts aus, das du schon geteilt hast, fragt RigReady bei Schritt 1 einmal, ob du noch einmal testen
möchtest. Mit *Noch einmal testen* stehen Ziel und Programm schon bereit; teilen musst du danach wieder selbst. Nach *Jetzt nicht* kommt die Frage nicht wieder, bis eine
spätere Version noch mehr Menüs ausliest. Welches Funkgerät du geteilt hast, merkt sich RigReady nur auf deinem eigenen Computer.

## 6 Fertig

Die Karte benutzt dieselben Wörter wie das gewählte Programm (*File*, *Settings*). Die meisten Werte wählst du dort aus einer Liste. Mit *Drucken oder als PDF
speichern* bewahrst du die Karte auf. Schließe RigReady, bevor du in deinem Programm auf *Test CAT* klickst.

MSHV ist anders: Dort füllst du zwei Fenster aus dem Menü *Options* aus, und die Reihenfolge zählt. Den Port wählst du zuletzt. Die Karte
für MSHV stammt aus dem Quellcode dieses Programms und wurde noch nicht mit einem echten Gerät getestet; das steht auch dabei.

Unter Linux heißt der Port zum Beispiel `/dev/ttyUSB0`. Diese Nummer kann sich ändern, wenn du das Kabel neu einsteckst; die Karte nennt deshalb auch den festen Namen.

War der Sendetest gut (*Ja, mit Leistung*), steht unter der Karte *Test fertig? So gehst du auf Sendung*: Dummyload abnehmen und Antenne anschließen (nie, während das Gerät
sendet), die Leistung zurückstellen, eine Endstufe erst wieder einschalten, wenn alles ohne sie funktioniert, und im Programm Empfang und Senden prüfen.

### JS8Call

Alles steht unter *File*, *Settings*. Der Reiter *Radio* hat selbst zwei Reiter: *CAT Control* für den Port und *Rig Options* für das Senden.

- **PTT Method** auf CAT lässt das Gerät über das USB-Kabel senden. **Mode** auf Data/Pkt stellt es auf USB-D oder DATA-USB. **Split Operation** auf
  Fake It verschiebt die Frequenz beim Senden ein wenig, damit der Ton immer gut ins Filter passt.
- **Modulation Soundcard** auf dem Reiter *Audio* ist die Soundkarte deines Funkgeräts. Die anderen Soundkarten auf diesem Reiter lässt du, wie sie sind.
- **Uhr:** Die deines Computers darf höchstens 2 Sekunden abweichen.
- **Frequenzen:** unter anderem 3,578, 7,078, 10,130, 14,078, 28,078, 50,318 und 144,178 MHz.
- **Sendepegel:** Der Regler ganz rechts im Hauptfenster hat keinen Namen. JS8Call sendet lange am Stück, nimm also höchstens die halbe Leistung.

Benutze JS8Call und WSJT-X nicht gleichzeitig am selben Funkgerät. Die Karte stammt aus dem Quellcode von JS8Call 3.0.3 und wurde noch nicht mit
einem echten Funkgerät getestet.

### Fldigi: Hell, PSK, RTTY

Alles steht unter *Configure*, *Config Dialog*. Links ist eine Liste mit Seiten. Klicke am Ende auf *Save*.

- **Rig** wählst du zuerst, denn danach trägt Fldigi selbst Werte ein. Hinter dem Namen steht noch, wie gut Hamlib das Gerät kennt, etwa *(Stable)*.
- **PTT via Hamlib command** lässt das Gerät über das USB-Kabel senden.
- **RTS/CTS flow control** ist an bei Geräten, die darauf warten, wie dem FT-991A. Hat deines nur ohne geantwortet, steht auf der Karte *RTS +12* an.
  Bei Icom bleiben *RTS +12* und *DTR +12* aus: Steht das Menü USB SEND auf RTS oder DTR, würde das Gerät sonst sofort senden.
- **Sideband** auf Rig mode: Fldigi übernimmt vom Gerät, ob es USB oder LSB ist.
- **Use Hamlib** und danach *Initialize* stellt die Verbindung her. Wird *Initialize* grau, hat es geklappt. Verschwindet das Häkchen, dann nicht.
- **Capture** und **Playback** sind die Soundkarte deines Funkgeräts.

Fldigi ändert die Betriebsart deines Funkgeräts nicht. Wähle selbst USB-D oder DATA-USB, auf jedem Band.

**Hell 105** heißt in Fldigi *FSK Hell-105* und steht unter *Op Mode*, *Hell*. Beide Stationen müssen USB benutzen, sonst stimmt das Bild nicht. Andere
Hell-Stationen findest du um 14,063 MHz und auch auf 3,578 bis 3,586, 7,080 bis 7,090 und 10,137 bis 10,144 MHz. Den Sendepegel in dB stellst du
unten rechts im Hauptfenster ein.

### Fldigi über flrig

flrig ist ein kostenloses Programm vom selben Autor. Es hält den Port deines Funkgeräts, und Fldigi fragt flrig nach der Frequenz und nach dem Senden.

- **Rig, Port, Baud:** Wähle zuerst das Gerät. Fehlt der Port in der Liste, klicke auf *Update*. Danach klickst du auf *Init*.
- **RTS +12 v** und **DTR +12 v:** flrig schaltet sie unter anderem bei IC-9700 und IC-705 selbst ein. Schalte sie aus: Steht das Menü USB SEND auf RTS
  oder DTR, würde das Gerät sofort senden.
- **PTT on CAT Serial Port: CAT** (Reiter *PTT-Generic*) lässt das Gerät über das USB-Kabel senden.
- **Use Hamlib** in Fldigi muss aus sein, sonst wollen zwei Programme denselben Port.
- **Addr** und **Port** (127.0.0.1 und 12345) stimmen schon, wenn flrig auf demselben Computer läuft.

**flrig ändert selbst Menüs.** Beim Verbinden stellt es die Einstellungen für VOX (Senden durch deine Stimme) auf eigene Werte, unter anderem die
VOX-Verzögerung des IC-7300 und Menü 142 des FT-991A. RigReady macht das nie. Benutzt du VOX, prüfe diese Einstellungen danach.

Die Karten für Fldigi und flrig wurden mit einem simulierten IC-7300 und FT-991A ausprobiert, noch nicht mit einem echten Funkgerät.

### KOGGE Chat

Alles steht unter *Einstellungen*, auf den Reitern *Funkgerät* und *Audio*. KOGGE Chat gibt es auf Niederländisch, Englisch und Deutsch; die Karte nennt die Namen in der Sprache von RigReady.

- **Marke und Modell** wählst du zuerst; KOGGE Chat trägt dann einen Teil selbst ein. Fehlt dein Funkgerät, geht es über Hamlib (rigctld). Dabei
  hilft RigReady noch nicht.
- **COM-Port, Baudrate und CI-V-Adresse** (nur Icom) vergleichst du mit der Karte. Die Baudrate muss dieselbe sein wie am Funkgerät. Auf der Karte steht die CI-V-Adresse ab Werk, 94 für den IC-7300 und A2 für den IC-9700.
  Hast du sie am Funkgerät geändert, trage diese Adresse ein.
- **PTT-Methode** auf CAT-Befehl lässt das Gerät über das USB-Kabel senden.
- **Audio-Eingang und Audio-Ausgang** sind die Soundkarte deines Funkgeräts, nicht die deines Laptops.
- **Datenmodus (USB-D / DATA-U)** soll eingeschaltet sein. Dein Funkgerät steht auf USB-D oder DATA-USB, auf allen Bändern, auch auf 2 m und 70 cm.
- **Frequenzen:** unter anderem 3,581, 7,051, 10,133, 14,083, 28,083, 50,320, 144,180 und 432,070 MHz. Du sendest 1000 bis 1480 Hz darüber.
- **Leistung:** Beginne mit 5 bis 10 Watt.

**Unter Linux** läuft KOGGE Chat in Wine. RigReady selbst benutzt du dort als normales Linux-Programm, nicht in Wine.

- **COM-Port:** Wine gibt den Anschlüssen eigene Nummern. `/dev/ttyUSB0` heißt dort zum Beispiel COM33 oder COM2. RigReady liest diese Nummer bei Wine und schreibt sie auf die Karte.
- **Wine kennt den Port noch nicht:** Wine vergibt die Nummern nur beim Start. Schließe das Funkgerät an, öffne KOGGE Chat, schließe es wieder und klicke in RigReady auf Zurück und wieder auf Weiter.
- **Die Nummer wechselt:** Wine zählt die Anschlüsse beim Start. Steckst du zum Beispiel ein DigiRig an oder ab, kann dein Funkgerät eine andere
  Nummer bekommen. Sieh dann noch einmal auf die Karte.
- **Zwei Nummern auf der Karte** (COM1 / COM34): Dann ist in Wine schon eine Nummer festgelegt. Beide funktionieren, wähle eine davon.
- **Die Nummer festlegen** geht auch, wenn du möchtest. Suche mit `ls /dev/serial/by-id/` den Namen deines Funkgeräts und gib ihm eine feste Nummer,
  die noch frei ist, zum Beispiel COM50. Setze diesen Namen anstelle von `usb-...` ein. Schließe zuerst alle Programme in Wine.
  ```
  wine reg add 'HKLM\Software\Wine\Ports' /v COM50 /d /dev/serial/by-id/usb-... /f
  ```
  Nimm hier nicht `/dev/ttyUSB0`: Dieser Name kann später zu einem anderen Gerät gehören, zum Beispiel zu deinem DigiRig. Warte dann ein paar Sekunden, damit auch Wine selbst endet. Öffne KOGGE Chat und wähle COM50. RigReady schreibt diese Nummer dann auch auf die Karte. Mit `wine reg delete 'HKLM\Software\Wine\Ports' /v COM50 /f` machst du es rückgängig.
- **Anderer Ordner:** RigReady sucht in `~/.wine` oder im Ordner von `WINEPREFIX`. Benutzt du einen anderen Ordner, sieh die Nummer selbst nach mit `ls -l <Ordner>/dosdevices`.
- **Soundkarte:** In Wine siehst du die Namen aus den Klangeinstellungen von Linux. RigReady sucht sie heraus und schreibt sie auf die Karte.
  Wähle diesen Namen, nicht den Windows-Standard oder *PulseAudio*: Die folgen dem Standard von Linux, und der kann sich ändern, wenn du zum Beispiel ein DigiRig ansteckst.
  Wähle auch nicht den Namen mit *Monitor* davor: Das ist der Ton, den der Computer selbst an diese Karte schickt. Prüfe die Auswahl, wenn du eine Soundkarte angesteckt oder abgezogen hast.
- **Die Soundkarte fehlt in der Liste:** Dann bietet Linux sie nicht an. Oft belegt sie ein anderes Programm für dein Funkgerät; RigReady nennt es, wenn es das sieht. Sonst ist ihr Profil aus: Öffne die PulseAudio-Lautstärkeregelung (`pavucontrol`), Reiter *Konfiguration*, und wähle ein Profil mit Ausgabe und Eingabe. Öffne KOGGE Chat danach erneut.

Empfangen und Senden mit KOGGE Chat in Wine funktioniert; das wurde mit einem IC-7300 getestet.

In der Datei mit den Einstellungen von KOGGE Chat können Passwörter stehen. RigReady öffnet diese Datei nicht; du trägst alles selbst ein. Der Entwickler von
KOGGE Chat hat es mit dem IC-7300 und dem IC-9700 getestet.

### SSTV mit MMSSTV

Alles steht unter *Option*, *Setup MMSSTV*. Auf dem Reiter *TX* bleibt *Port* auf NONE, und du klickst auf *Radio command*. Wähle dort zuerst die Marke
in der Liste unten: MMSSTV trägt dann die Befehle ein und ändert *xx*. Fülle erst danach den Rest aus.

- **xx** (Icom) ist die CI-V-Adresse. Auf der Karte steht die Werkseinstellung, 94 beim IC-7300 und A2 beim IC-9700. *Scan addr.* sucht nicht so weit;
  lass es aus.
- **Baud:** Die Liste endet immer bei 19200, unter jeder Windows-Version. Eine höhere Geschwindigkeit wie 115200 tippst du selbst in das Feld. MMSSTV
  merkt sie sich und zeigt sie danach an.
  Verringere besser nicht die Geschwindigkeit am Funkgerät: WSJT-X, JTDX, AX25Chat und andere Programme auf dem PC benutzen noch die alte und finden
  das Funkgerät dann nicht mehr. Willst du trotzdem 19200 benutzen, stelle beim IC-7300 *MENU > SET > Connectors > CI-V > CI-V USB Baud Rate* auf Auto.
  Laut Icom folgt das Gerät damit der Geschwindigkeit des Programms. Prüfe danach auch deine anderen Programme.
- **Welche Baud Rate am Funkgerät?** Für das USB-Kabel zählt *CI-V USB Baud Rate*. *CI-V Baud Rate* ist für die Buchse [REMOTE] und *CI-V DATA Baud Rate*
  (IC-9700) für die Buchse [DATA]. Dass die letzte nicht über 19200 geht, spielt für USB also keine Rolle.
- **DTR/RTS: PTT** ist bei Icom an. Sonst hält MMSSTV RTS ständig an, und das Gerät kann senden, wenn das Menü USB SEND auf RTS steht. Bei Yaesu ist
  es aus, weil das Gerät RTS eventuell zum Antworten braucht.
- **VFO polling** steht beim FT-991A auf NONE. MMSSTV liest die Frequenz dieses Geräts falsch und würde zum Beispiel 1,423 MHz statt 14,230 zeigen.

Die Betriebsart stellst du selbst am Funkgerät ein. MMSSTV ändert sie nicht.

### SSTV mit YONIQ

Installiere OmniRig und fülle es zuerst aus, auf dem Reiter *RIG 1*. Setze danach in YONIQ auf dem Reiter *TX* das Häkchen bei *Omni-Rig*. Die Speicher
M1 bis M9 verlangen normales LSB, USB oder FM. Stelle dein Gerät danach zurück auf die Datenbetriebsart, sonst sendet es vielleicht das Mikrofon.

Das wurde mit einem IC-9700 und YONIQ 1.13.3 getestet. MMSSTV wurde auch mit Icom getestet, mit Yaesu noch nicht.

### SSTV mit QSSTV (Linux)

Alles steht unter *Options*, *Configuration*, auf den Reitern *Sound* und *CAT*.

- **Audio Interface** steht von selbst auf PulseAudio. Dann nimmt QSSTV immer die Standard-Soundkarte des Computers. Wähle deshalb ALSA und in beiden
  Listen die Zeile, die mit `hw:CARD=` und dem Namen der Karte beginnt. Andere Programme können diese Karte dann nicht gleichzeitig benutzen.
- **Keine Zeile mit `hw:CARD=`**, nur eine mit `usbstream`? Dann hast du wahrscheinlich das Flatpak von QSSTV, mit einer eigenen Liste. `usbstream` funktioniert nicht
  mit deinem Gerät. Installiere das normale Paket (`sudo apt install qsstv`) und entferne das Flatpak; RigReady warnt, wenn es das sieht.
- **Enable PTT serial Interface** lässt das Funkgerät über RTS senden. Das ist für einen DigiRig ohne CAT. **Enable Hamlib Cat Interface** ist für ein
  Funkgerät mit CAT, wie den IC-7300. Schalte nur eines ein: Sind beide am selben Port an, schaltet QSSTV das erste aus.
- **PTT Control via** bleibt auf CAT (Voice port), auch in der Daten-Betriebsart. QSSTV schickt dann den normalen Sendebefehl, denselben wie RigReady
  beim Sendetest.
- **TX on Delay** ist die Zeit in Sekunden zwischen dem Einschalten des Senders und dem Ton. Mit 0.3 geht der Anfang des Bildes nicht verloren.
- **Auto Slant** auf dem Reiter *Receive* ist von selbst aus. Schalte es ein: Es richtet ein Bild gerade, wenn die Soundkarten von Sender und
  Empfänger nicht genau gleich schnell laufen. Ohne das siehst du einen schrägen Rand und verschobene Farben.
- **Die Frequenzliste** in QSSTV ändert auch die Betriebsart. Welche, wählst du auf dem Reiter *Frequencies* bei *Modulation*: nimm PKTLSB, PKTUSB oder PKTFM. Mit
  normalem LSB, USB oder FM sendet dein Gerät vielleicht das Mikrofon. PKTFM stellt einen FT-818 auf PKT.
- **Swap left and right channel** vertauscht beim Senden links und rechts. QSSTV gibt nur links Ton aus. Ein FT-818 an einem SCU-17 sendete dadurch nur einen
  Träger, und mit diesem Häkchen ging es. RigReady nennt es deshalb bei einem FT-817, 818, 857 oder 897 an einem SCU-17. Sendet ein anderes Gerät auch ohne
  Ton, probiere es dort ebenfalls.
- **Ist die Soundkarte belegt?** Oft hält PipeWire oder PulseAudio, der Ton von Linux selbst, sie fest. Das siehst du mit `fuser -v /dev/snd/*`. Schalte das Profil
  der Karte in `pavucontrol`, Reiter *Konfiguration*, aus, oder mit `pactl list short cards` und danach `pactl set-card-profile <Karte> off`. Programme in
  Wine, wie KOGGE Chat, brauchen das Profil wieder eingeschaltet.
- **Der CAT-Port** kann eine andere Nummer bekommen, wenn du das Kabel neu einsteckst, zum Beispiel ttyUSB0 statt ttyUSB1. Trage dann den festen Namen ein,
  den RigReady unter der Karte nennt.

Getestet mit QSSTV 9.5.8: ein FTM-200D an einem DigiRig und ein FT-818 mit CAT an einem SCU-17.

### Packet mit AX25Chat

AX25Chat hat selbst eine Suche, *Zoek mijn set*, und die findet dasselbe Gerät. Auf der Karte steht, was danach eingetragen ist, damit du vergleichen
kannst. Klappt die Suche nicht, trage es selbst ein unter *Set*, *Handmatig instellen*.

- **Menüs des FT-991 und FT-991A:** 074, 075, 077 und 079 sind für 2 m und 70 cm. RigReady zeigt sie immer, auch wenn dein Gerät gerade auf KW steht. 062,
  070, 072 und 073 sind für Packet auf KW.
- **079 FM PKT MODE** gehört auf 1200. Nur für 9600 Baud stellst du es auf 9600.
- **Handshake** bleibt auf *Standaard van het model* (Standard des Modells), außer die Karte sagt etwas anderes.
- **Modem** auf *Automatisch* folgt der Frequenz. Nach *Zoek mijn set* kann dort auch 1200 oder 300 Baud stehen, passend zu deinem Gerät. Auch das ist richtig.
- **TXDELAY** ist die Zeit in Millisekunden zwischen dem Einschalten des Senders und der Nachricht. 300 passt meistens; das UV-5R braucht 350.
- **Gerät in AX25Chat unbekannt:** Dann zeigt die Karte nur den Ton, mit einem Hinweis.

Menüs und Steuerung wurden mit AX25Chat an echten Geräten getestet. Die Karte von RigReady noch nicht.

### Yaesu FT-817 und FT-818

Diese Geräte haben kein eigenes USB. RigReady wurde mit einem FT-818 an einem SCU-17 getestet. Der Computer kann die Menüs nicht auslesen, prüfe sie also selbst:

| Menü | FT8, und SSTV auf KW | Packet, und SSTV in FM | Werkseinstellung |
|---|---|---|---|
| Betriebsart am Gerät | DIG | PKT | |
| 26 DIG MODE | USER-U (SSTV unter 10 MHz: USER-L) | | RTTY |
| 25 DIG MIC | etwa 50 | | 50 |
| 24 DIG DISP | 0 Hz | | 0 Hz |
| 27 DIG SHIFT | 0 Hz | | 0 Hz |
| 40 PKT RATE | | 1200 | 1200 |
| 39 PKT MIC | | etwa 50 | 50 |

PKT ist bei diesen Geräten FM mit dem Ton vom Computer; in normalem FM senden sie das Mikrofon. Nimm also PKT für SSTV auf 144,500 MHz und für Packet.

Der Test der Steuerung warnt, wenn PKT RATE auf 9600 steht. Stelle PKT RATE nur auf 9600, wenn du wirklich mit 9600 Baud arbeitest: Der Ton läuft dann anders durch das Gerät. Die Nummern des FT-817 stammen aus
dem Handbuch. Das FT-857 hat andere Nummern, siehe *Yaesu FT-857 und FT-897* weiter unten.

Nach dem Klick auf *Senden testen* dauert es ein paar Sekunden, bis das Gerät sendet. So lange wartet Hamlib bei diesen Geräten beim Öffnen des Ports.

### Yaesu FT-857 und FT-897

Auch diese Geräte haben kein eigenes USB. Die Nummern stammen aus den Handbüchern und wurden noch nicht an einem echten Gerät geprüft. Sie gelten auch für das FT-857D und FT-897D.
Der Computer kann die Menüs nicht auslesen, prüfe sie also selbst:

| Menü | FT8, und SSTV auf KW | Packet, und SSTV in FM | Werkseinstellung |
|---|---|---|---|
| Betriebsart am Gerät | DIG | PKT | |
| 019 CAT RATE | 4800, 9600 oder 38400: RigReady probiert alle drei | gleich | 4800 |
| 020 CAT/LIN/TUN | CAT | CAT | CAT |
| 036 DIG DISP | 0 Hz | | 0 Hz |
| 037 DIG GAIN | etwa 50 | | 50 |
| 038 DIG MODE | USER-U (SSTV unter 10 MHz: USER-L) | | RTTY-L |
| 039 DIG SHIFT | 0 Hz | | 0 Hz |
| 040 DIG VOX | 0 | | 0 |
| 071 PKT 1200 | | etwa 50 | 50 |
| 073 PKT RATE | | 1200 | 1200 |

Siehst du ein Menü nicht, stelle zuerst 001 EXT MENU auf ON.

### Ein FT-817, 818, 857 oder 897 an einem DigiRig oder microHAM

Bei diesen Interfaces kann das Öffnen des falschen Ports das Gerät senden lassen. RigReady sucht dort deshalb nicht von selbst; du wählst es in Schritt 3. Schließe eine Antenne oder
Dummyload an. Ein echtes FT-897 hinter einem microHAM wurde gefunden; Senden über RTS und der DigiRig wurden nur mit einem simulierten Gerät probiert.

- **DigiRig mit CAT-Kabel:** wähle *Yaesu FT-817, 818, 857, 897*. Du brauchst zwei Kabel: eines für Ton und Senden und eines für CAT. Der DigiRig muss auf *Logic Levels* stehen.
- **Virtueller Port, wie beim Router von microHAM (Windows):** unter *Ist dein Funkgerät hinter einem virtuellen Port?* zeigt RigReady die Ports, die ein anderes Programm angelegt hat.
  Wähle den Port, der im Router für CAT ist, nicht den für PTT. Der Router muss offen bleiben, auch wenn du danach mit deinem FT8-Programm arbeitest.
  An so einem Port sucht RigReady nur nach diesen vier Yaesus.
- **Soundkarte:** ein microHAM USB Interface III hat eine eigene Soundkarte (*USB Audio CODEC* oder *USB Audio Device*), ein USB Interface II nicht. RigReady schlägt eine einzelne USB-Soundkarte vor; stimmt sie nicht, wähle eine andere.
  Die Soundkarte im Windows-Computer selbst kann RigReady noch nicht auswählen.
- **Womit geht dein Funkgerät auf Senden?** RigReady fragt das bei einem virtuellen Port. Sieh im Router von microHAM nach, welcher Port hinter *PTT* steht. Steht dort ein Port mit RTS,
  wähle *RTS an* diesem Port: RigReady öffnet ihn nur für den Sendetest, und dein Programm bekommt PTT auf RTS mit diesem Port. MMSSTV und YONIQ benutzen dann nur diesen PTT-Port, ohne CAT.
  Steht bei PTT kein Port, wähle *Ein Befehl über CAT*.
- **Name der Soundkarte:** unter Windows zeigt RigReady die Namen aus den Soundeinstellungen. Gibst du einer Soundkarte dort einen eigenen Namen, etwa *FT-897*, siehst du ihn in RigReady.
- **Belegt:** schließe zuerst flrig, CAT4OM, OmniRig und andere Programme, die den Port benutzen, oder lass flrig oder CAT4OM offen und wähle das in Schritt 2. Den Router von microHAM lässt du offen.
- **RTS aus:** an einem DigiRig laufen CAT und Senden über denselben COM-Port, und RTS lässt das Gerät senden. Die Karte lässt RTS deshalb aus, oder nur beim Senden an (MMSSTV). QSSTV, KOGGE Chat und
  AX25Chat haben dafür keine Einstellung; damit kann das Gerät dauernd senden. RigReady warnt dann auf der Karte.
- **AX25Chat** zeigt virtuelle Ports noch nicht an.

### Yaesu FT-710

Ein erster FT-710 wurde gefunden und sendete mit JTDX unter Windows. Menüs und Tasten sind noch nicht mit einem echten Gerät verglichen; das Folgende stammt aus der Anleitung von Yaesu, dem Quellcode von Hamlib und einem Leitfaden anderer
Funkamateure.

- **Anschließen:** Installiere unter Windows zuerst den USB-Treiber von Yaesu. Benutze die quadratische USB-Buchse auf der Rückseite; Ton und Steuerung laufen über
  dieses eine Kabel. Die flache Buchse ist für Maus oder Tastatur.
- **Port:** Du siehst zwei. RigReady benutzt den *Enhanced COM Port* (CAT-1). Die Geschwindigkeit steht bei *CAT-1 RATE*, ab Werk 38400.
- **Menüs:** Drücke *FUNC* und wähle *RADIO SETTING*, *MODE PSK/DATA*. MOD SOURCE gehört auf USB oder AUTO, RPTT SELECT auf OFF. Bei AUTO kommt der Ton vom
  Computer, sobald dein Programm sendet, und vom Mikrofon, wenn du dessen Taste selbst drückst.
- **WIDTH:** Für DATA steht sie ab Werk auf 600 Hz. Dann hörst du nur einen kleinen Teil der FT8-Stationen. Stelle sie auf 3000 Hz oder breiter.
- **PRESET:** Diese Taste bei den Betriebsarten ist für FT8 gedacht und hat eigene Einstellungen. Halte sie kurz gedrückt und prüfe sie: RPTT SELECT steht dort ab
  Werk auf RTS und gehört auf OFF. Ob RigReady die Einstellungen von PRESET sieht, ist noch nicht getestet.
- **PROC und MIC EQ:** Diese liest RigReady bei diesem Gerät nicht aus. PROC funktioniert laut Anleitung nur in USB und LSB.
- **SSTV in FM auf 10 und 6 Metern:** Dafür zählen dieselben Menüs unter *MODE FM*. RigReady zeigt sie, wenn das Gerät über 28 MHz steht.
- **Namen in anderen Programmen:** Ob der FT-710 in MSHV, OmniRig und flrig genau so heißt, ist noch nicht geprüft.
- **AX25Chat** kennt den FT-710 noch nicht.

### Yaesu FTDX101D und FTDX101MP

Ein erster FTDX101MP wurde gefunden und sendete mit WSJT-X unter Windows. Menüs und Tasten sind noch nicht mit einem echten Gerät verglichen; das Folgende
stammt aus den Anleitungen von Yaesu, dem Quellcode von Hamlib und Leitfäden anderer Funkamateure. D und MP haben dieselben Menüs; der MP sendet mit 200 Watt, der D mit 100.

- **Anschließen:** Installiere unter Windows zuerst den USB-Treiber von Yaesu. Ton und Steuerung laufen über ein Kabel, an der USB-Buchse für den Computer auf der Rückseite.
- **Port:** Du siehst zwei. RigReady benutzt den *Enhanced COM Port*. Die Geschwindigkeit steht bei *CAT RATE*, ab Werk 4800; 38400 ist flotter.
- **Menüs:** Drücke *FUNC* und wähle *RADIO SETTING*, *MODE PSK/DATA*. DATA MOD SOURCE gehört auf REAR, REAR SELECT auf USB und RPTT SELECT auf DAKY.
  Achte vor allem auf REAR SELECT: Es steht ab Werk auf DATA, und dann kommt der Ton vom Computer nicht beim Funkgerät an.
- **DATA OUT SELECT:** Das Gerät hat zwei Empfänger. Auf MAIN hört der Computer den Hauptempfänger; mit dem arbeitet dein Programm.
- **WIDTH und R.FIL:** WIDTH steht für DATA ab Werk auf 500 Hz. Dann hörst du nur einen kleinen Teil der FT8-Stationen. Stelle sie auf 3000 Hz. Das Filter R.FIL
  kommt noch davor: Stelle es auf 3 kHz oder 12 kHz.
- **PRESET:** ist für FT8 gedacht, stellt das Gerät laut anderen Funkamateuren aber auf USB statt DATA-U. RigReady geht von DATA-U aus: Benutze PRESET dann nicht.
- **PROC und MIC EQ:** Diese liest RigReady bei diesem Gerät nicht aus. PROC funktioniert laut Anleitung nur in USB und LSB.
- **Leistung:** FT8 sendet lange mit voller Leistung. Reduziere sie, besonders beim MP.
- **SSTV in FM auf 10 und 6 Metern:** Dafür zählen dieselben Menüs unter *MODE FM*. RigReady zeigt sie, wenn das Gerät über 28 MHz steht.
- **Namen in anderen Programmen:** In flrig heißt es *FTdx101D* oder *FTdx101MP*. Ob MSHV und OmniRig es genau so nennen, ist noch nicht geprüft.
- **AX25Chat** kennt den FTDX101 noch nicht.

### Icom IC-7300MK2

Für RigReady ist das ein anderes Gerät als der IC-7300: Es hat eine andere CI-V-Adresse und andere Menünummern. Neu und noch nicht mit einem echten Gerät
getestet; das Folgende stammt aus dem CI-V-Handbuch von Icom und dem Quellcode von Hamlib.

- **Anschließen:** mit einem USB-Kabel. Windows zeigt zwei COM-Ports (A und B) und eine Soundkarte namens *USB Audio Device*. Die Steuerung läuft über Port A.
- **CI-V-Adresse:** ab Werk B6. Hast du sie auf 94 gestellt (die Adresse des IC-7300), stelle sie zurück auf B6; sonst findet RigReady das Gerät nicht.
- **Datenmodus:** Stelle es auf *USB-D*.
- **Menüs:** Sie stehen unter *MENU > SET > Connectors*. *DATA MOD* gehört auf USB und *USB SEND* auf OFF.
- **Dein Programm:** Wähle *Icom IC-7300MK2*, nicht *IC-7300*. Steht es nicht in der Liste, ist dein Programm zu alt: Hamlib kennt es erst ab Version 4.7.
- **AX25Chat** kennt dieses Gerät noch nicht.

### Icom IC-7610

Ein erster IC-7610 wurde gefunden, sendete unter Windows über CAT, und die Menüs und Tasten, die RigReady ausliest, wurden mit dem Bildschirm verglichen. Das Übrige
stammt aus der Anleitung und dem CI-V-Handbuch von Icom.

- **Anschließen:** Installiere unter Windows zuerst den USB-Treiber von Icom. Benutze auf der Rückseite die Buchse *USB 1*; Ton und Steuerung laufen über dieses eine Kabel.
- **Datenmodus:** Das Gerät hat drei: D1, D2 und D3. Stelle es auf *USB-D1*. RigReady prüft nur die Einstellung für D1.
- **Menüs:** Sie stehen unter *MENU > SET > Connectors*. Achte vor allem auf *DATA1 MOD*: Es steht ab Werk auf ACC, und dann kommt der Ton vom Computer nicht
  beim Funkgerät an. Stelle es auf USB. *USB SEND* gehört auf OFF und *CI-V USB Port* auf Unlink from [REMOTE].
- **CI-V-Adresse:** ab Werk 98.
- **SSTV in FM auf 10 und 6 Metern:** Auch dafür zählt DATA1 MOD. Die Tasten für FM liest RigReady bei diesem Gerät nicht aus.
- **Namen in anderen Programmen:** Ob MSHV, OmniRig und flrig es genau so nennen, ist noch nicht geprüft.

### Xiegu G90

Neu und noch nicht mit einem echten G90 getestet; das Folgende stammt aus der Anleitung des Geräts und dem Quellcode von Hamlib. Der G90 hat selbst kein USB. Für
Steuerung (CAT) und Ton brauchst du also Kabel oder ein Interface:

- **DE-19 von Xiegu:** Ton und Steuerung über ein USB-Kabel. RigReady findet beides.
- **Das blaue USB-Kabel des Geräts, mit einer eigenen USB-Soundkarte:** Das Kabel übernimmt nur die Steuerung. RigReady kann nicht sehen, welche Soundkarte zum
  Gerät gehört. Gibt es eine einzelne, nimmt RigReady diese (*wahrscheinlich von diesem Gerät*); gibt es mehrere, wählst du.
- **Das blaue USB-Kabel, mit dem Ton an den Buchsen des Computers selbst:** Unter Linux kannst du diese Soundkarte wählen (*Im Computer*). Hängt dein Gerät nicht
  daran, hört der Empfangstest vielleicht das Mikrofon deines Laptops; wähle dann die richtige. Unter Windows kennt RigReady die eingebaute Soundkarte nicht: Dort
  kannst du die Steuerung testen, aber nicht Empfangen und Senden.
- **DigiRig:** Wähle in Schritt 3 selbst *Xiegu G90*. RigReady sucht dort nicht von allein, denn beim Öffnen des Ports kann ein DigiRig das Gerät ganz kurz senden lassen.

Das Kabel für die Steuerung gehört in die Buchse an der Seite des Bedienteils. **Stecke das blaue Kabel erst in das Gerät, wenn es eingeschaltet ist, und ziehe es
ab, bevor du das Gerät wieder einschaltest.** Sonst denkt es vielleicht, dass neue Firmware kommt, und startet nicht mehr normal. Mit einem DE-19 passiert das nicht.

- **Menüs:** Der Computer kann sie nicht auslesen. RigReady nennt, was wichtig ist; prüfe es selbst am Gerät.
- **U-D:** Stelle das Gerät selbst auf U-D (oder L-D). RigReady sieht das ab Firmware 1.80. Mit älterer Firmware meldet der Test USB, und dann sendet RigReady nicht.
  Die Version steht im Systemmenü, Punkt 10.
- **Mode auf None:** In WSJT-X und verwandten Programmen steht *Mode* beim G90 auf *None*. Ältere Versionen von Hamlib können U-D nicht wählen.
- **Force Control Lines auf Low:** nur mit einem DigiRig. Mit RTS auf High würde das Gerät dauernd senden.
- **flrig** kennt den G90 zweimal. RigReady nennt *Xiegu-G90*. Wähle *Xiegu-G90v4*, wenn du in flrig auch U-D und L-D sehen willst; das ist noch nicht getestet.
- **AX25Chat** kennt den G90 noch nicht.

### Ein Funkgerät ohne CAT an einem DigiRig

Manche Funkgeräte geben dem Computer keine Antwort. Der DigiRig lässt sie nur senden und gibt den Ton weiter. RigReady findet dann den DigiRig, aber
nicht das Funkgerät. Wählst du Packet oder SSTV, gibst du bei der Suche selbst an, welches Gerät es ist. Das geht auch, wenn daneben ein Gerät mit CAT gefunden
wurde.

- **Yaesu FTM-200D:** RigReady nennt die Menüs, die zählen. Prüfe sie selbst am Gerät. Das wurde mit einem DigiRig für Packet und SSTV
  getestet.
- **Baofeng UV-5R:** nur für Packet. Auch hier nennt RigReady die Menüs, die zählen, getestet mit einem DigiRig und AX25Chat.
- **Anderes FM-Funkgerät:** RigReady kennt die Menüs nicht. Stelle das Gerät auf normales FM, schalte Stromsparen und Suchlauf aus und stelle die
  Lautstärke selbst ein.
- **Testen:** RigReady kann die Frequenz nicht lesen. Prüfe also selbst, ob dein Gerät auf einer freien Amateurfrequenz steht; das bestätigst du mit dem
  Häkchen. Höre auf einem anderen Empfänger mit und sieh nach, ob das Gerät nach 2 Sekunden wieder aufhört.
- **MMSSTV und YONIQ (Windows):** Wähle auf dem Reiter *TX* bei *Port* den Port des DigiRig. *Radio command* und *Omni-Rig* benutzt du nicht.

### Ein Handfunkgerät an einem AIOC

Der [AIOC](https://github.com/skuep/AIOC) (All-In-One-Cable) ist ein USB-Kabel mit Soundkarte und Sendeumschaltung für Handfunkgeräte wie das Quansheng UV-K5 und
das Baofeng UV-5R. RigReady unterstützt ihn seit 0.31 für Packet mit AX25Chat. Mit einem echten AIOC ist das noch nicht getestet.

- **Senden:** Der AIOC sendet, wenn an seinem Port DTR an und RTS aus ist. Ein Programm, das nur RTS schaltet oder DTR und RTS zugleich einschaltet, bringt ihn
  nicht zum Senden. Das gilt ab Firmware 1.2.0 des AIOC. Hast du diese Einstellung im AIOC selbst geändert, stelle sie zurück.
- **SSTV:** geht mit RigReady noch nicht. MMSSTV schaltet DTR und RTS zugleich ein, dann sendet der AIOC nicht. QSSTV kann RTS nicht getrennt ausschalten, ohne dass das Gerät auf Senden bleibt.
- **Quansheng UV-K5:** RigReady nennt die Menüs, die zählen, mit den Namen aus der Firmware von egzumer. Andere Firmware kann andere Namen haben.
- **Das Gerät sendet weiter oder die USB-Verbindung bricht ab:** Dein eigenes Signal kommt auf das USB-Kabel. Nimm wenig Leistung, eine abgesetzte Antenne
  und Ferrit am Kabel.

### MMSSTV über Ham Radio Deluxe

Dafür brauchst du die Hilfsdatei [HRDPTT](https://github.com/ja7ude/HRDPTT_vs2026), Version 0.60 oder neuer. Ältere Versionen können HRD 6.10 beim Senden
abstürzen lassen. Lege `HRDPTT.mmr` in den Ordner von MMSSTV und wähle bei *Radio command* den *Port* HRDPTT. Der Autor hat es mit MMTTY getestet.

### Über flrig oder CAT4OM, das schon läuft

Steuert flrig oder CAT4OM dein Gerät schon, dann wähle in Schritt 2 *Über flrig, das schon läuft* oder *Über CAT4OM, das schon läuft*. **Dieses Programm bleibt dann
offen.** RigReady fragt es nach Frequenz und Betriebsart und testet damit das Senden. Das geht mit WSJT-X, JTDX, WS, WSJT-Z, MSHV, JS8Call und Fldigi.

- **flrig:** Sorge dafür, dass flrig die Frequenz deines Geräts zeigt. Das Senden stellst du in flrig selbst ein, unter *Config > Setup > Transceiver > PTT-Generic*: über CAT oder
  mit RTS an einem eigenen Port, wie bei einem microHAM.
- **CAT4OM:** Schalte *Hamlib Rigctl emulation* ein, bei deinem Gerät und auch bei der Gruppe, in der es ist. Gib jedem Gerät eine eigene Gruppe. Der Port steht bei der Gruppe; trage
  denselben Port in Schritt 2 von RigReady ein. RigReady beginnt mit 4532. Starte danach CAT4OM und dein FT8-Programm neu. In CAT4OM steuert ein Programm; die anderen lesen nur mit.
  Schließe also vor *Senden testen* das Programm, das schon steuert.
- **Welches Gerät:** flrig teilt es selbst mit. CAT4OM nicht; wähle es dort aus der Liste.
- **Soundkarte:** Wähle sie selbst, wenn du mehrere hast. Trägt eine Karte in Windows den Namen deines Geräts, wie *FT-897*, schlägt RigReady diese vor.
- **Menüs:** Die kann RigReady so nicht auslesen. Du siehst, welche Einstellungen nötig sind, und prüfst sie selbst.
- **Senden testen:** Sieh am Gerät nach, ob es wirklich sendet und wieder aufhört. flrig und CAT4OM melden auch dann Erfolg, wenn das Gerät nicht mehr antwortet.
- **Anderer Port:** in Schritt 2, unter *Port dieses Programms*. flrig benutzt normalerweise 12345.
- Für ein anderes Programm, das wie `rigctld` von Hamlib arbeitet, wählst du auch CAT4OM.
- Teilen, was funktioniert hat, geht so nicht: RigReady weiß nicht, wie das Gerät selbst angeschlossen ist.

Ausprobiert mit dem echten flrig und mit `rigctld`, beide mit einem simulierten FT-897. CAT4OM selbst und ein echtes Gerät noch nicht.

### Über Ham Radio Deluxe

Oben auf der Karte steht, wie du HRD mit deinem Funkgerät verbindest. Klicke danach auf *HRD prüfen*. RigReady fragt HRD dann, welches
Funkgerät, welche Frequenz und Betriebsart es sieht und ob der Knopf *TX* da ist. Es fragt nur: RigReady sendet und ändert nichts über HRD.

- **Mode auf None:** Dein FT8-Programm sucht in HRD nach der Datenbetriebsart, kennt aber nicht jeden Namen. Bei einem unbekannten Namen wählt
  es normales USB, und dann sendet dein Funkgerät vielleicht das Mikrofon. Darum steht dort *None*, bis RigReady gesehen hat, dass das
  Programm den Namen kennt. Stelle dein Funkgerät dann selbst auf DATA-USB oder USB-D.
- **Senden** testest du in deinem FT8-Programm mit *Test PTT*. Benutze eine Dummyload und achte darauf, dass das Gerät wieder aufhört.
- **HRD lässt RigReady nicht zu:** Andere Programme kommen über Port 7809 herein. Prüfe, ob HRD Rig Control offen und verbunden ist.

Diese Angaben wurden noch nicht mit einem echten Funkgerät getestet.

### Nützlich dazu

Bei FT8 und FT4 stehen unter der Karte Programme, die gut dazu passen, mit einem Link zum Herunterladen oder *gefunden*, wenn du sie schon hast. Dieser Teil
wird nicht gedruckt.

- **GridTracker2** zeigt die Stationen auf einer Karte, **Log4OM** ist ein Logbuch. Wie sie neben deinem FT8-Programm laufen, steht weiter unten.

### GridTracker2 oder Log4OM daneben

Diese Programme kommen sich an zwei Stellen in die Quere:

- **Der Port deines Funkgeräts.** Nur dein FT8-Programm öffnet ihn. GridTracker2 öffnet den Port nur, wenn du dort *Rig Control* mit
  *Connect* benutzt; Log4OM, wenn CAT dort eingeschaltet ist. Lass das aus. Teilen geht über flrig oder CAT4OM, siehe oben; über OmniRig kommt später in RigReady.
- **Die Meldungen deines FT8-Programms** (UDP, Port 2237). Normalerweise kann nur ein Programm sie empfangen. Benutzt du eines, empfängt
  dieses sie. Benutzt du beide, empfängt GridTracker2 sie und gibt geloggte Verbindungen über Port 2236 an Log4OM weiter.

Unten auf der Karte steht, was du in jedem Programm einträgst. Ist eines der beiden offen, wenn RigReady nachsieht, ist dieser Teil schon
aufgeklappt. Nur was aufgeklappt ist, wird gedruckt. Diese Angaben sind noch nicht getestet.

## Aktualisieren

Kurz nach dem Start und danach jeden Tag sieht RigReady auf GitHub nach einer neuen Version. Über dich oder dein Funkgerät wird dabei nichts
gesendet. Gibt es eine, erscheint ein Fenster mit *Aktualisieren* und *Später*. Nach *Später* bleibt oben eine Leiste stehen. Selbst nachsehen
kannst du unter *Über*. Ohne Internet passiert nichts.

- **Windows:** RigReady lädt das Installationsprogramm herunter, schließt sich und startet es.
- **Linux:** RigReady lädt die `.deb` herunter und Linux fragt nach deinem Passwort. Klappt das nicht, siehst du den Befehl, um es selbst zu tun.
- **Meldung über ein Zertifikat:** Die Verbindung zu GitHub ließ sich nicht sicher prüfen. Prüfe das Datum des Computers. Auch ein Virenscanner,
  der sichere Verbindungen prüft, kann das auslösen. Lade die neue Version dann mit dem Browser von
  [der Release-Seite](https://github.com/ieddev/rigready/releases). Seit 0.36 überspringt RigReady abgelaufene Zertifikate, die noch in Windows stehen.

## Frage oder Problem

Deine Nachricht geht über ied.nl per E-Mail an die Entwickler. Trage deine E-Mail-Adresse ein, wenn du eine Antwort möchtest. *Ansehen, was
mitgeschickt wird* zeigt genau, was dabei ist: USB-Ports, gefundenes Gerät, Menüeinstellungen und Testergebnisse. Entferne das Häkchen, wenn
du das nicht möchtest. Klappt das Senden nicht, kannst du die Nachricht als Datei speichern.

## Gut zu wissen

- RigReady läuft nur auf deinem eigenen Computer. Andere Computer in deinem Netzwerk haben keinen Zugriff.
- Einstellungen (Sprache, E-Mail-Adresse, welches Funkgerät du geteilt hast) stehen in `%APPDATA%\RigReady` (Windows) oder `~/.local/share/rigready` (Linux).
- Unter Linux gibt das Paket demjenigen, der am Computer sitzt, Zugriff auf serielle USB-Geräte. Mitglied der Gruppe `dialout` musst du nicht sein.
- RigReady ist kostenlos und bleibt es. Möchtest du trotzdem etwas beitragen, findest du unter **Über** den Link *Mit PayPal spenden*. Er öffnet
  sich in deinem Browser; du zahlst bei PayPal selbst, an *Innovative Electronics & Datasystems* (Gert, PD3PAM). RigReady sieht nicht, ob du etwas gibst, und fragt nie danach.
