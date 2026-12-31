# RigReady

[English](README.md) · **Nederlands** · [Deutsch](README.de.md)

Vindt je set, kijkt de instellingen na en helpt je radiosoftware aan de gang.

RigReady vraagt wat je wilt doen, zoekt je set op USB, leest het menu uit, test ontvangen en zenden, en laat daarna precies
zien wat je in je programma invult. De menu's en de frequentie van je set past RigReady nooit zelf aan.

![De menu's van een FT-991A: één ervan moet anders](docs/images/menus.png)

**Dit is een eerste testversie:** FT8 met WSJT-X, JTDX, MSHV, WS of WSJT-Z, JS8 met JS8Call, Hell, PSK en RTTY met Fldigi (ook via flrig), KOGGE met KOGGE Chat (bèta, op Linux via Wine), SSTV met MMSSTV of YONIQ (Windows) of QSSTV (Linux) en packet met AX25Chat, nieuw en nog deels ongetest, met de Icom IC-7300, IC-7610 en IC-9700 en de Yaesu FT-991, FT-991A en FT-818. De IC-7300MK2, FTX-1, FT-710, FTDX101D/MP, FTDX3000, FT-817, FT-857, FT-897 en Xiegu G90 staan erin volgens de handleiding en zoeken nog een tester. Andere sets
worden soms ook gevonden, maar hun menu kan RigReady nog niet nakijken. Je programma kan ook via Ham Radio Deluxe lopen
(nieuw, nog niet met een echte set getest). CW en phone komen later.

## Installeren

- **Windows 10 en 11:** download `RigReady-setup-….exe` bij [Releases](https://github.com/ieddev/rigready/releases) en start het.
  Windows kan waarschuwen dat de uitgever onbekend is: kies *Meer informatie*, *Toch uitvoeren*.
- **Linux (Debian, Ubuntu, Mint):** download `rigready_…_all.deb` bij [Releases](https://github.com/ieddev/rigready/releases) en
  dubbelklik erop, of typ in de map waar het staat `sudo apt install ./rigready_*_all.deb`. De Windows-versie werkt niet onder Wine.

De [handleiding](docs/PROCEDURE.nl.md) legt elk scherm uit. Testen gaat met het [testplan](docs/TESTPLAN.md).

De inhoud van de mappen en de licenties staan in de [Engelse README](README.md#contents).
