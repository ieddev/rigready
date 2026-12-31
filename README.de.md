# RigReady

[English](README.md) · [Nederlands](README.nl.md) · **Deutsch**

Findet dein Funkgerät, prüft seine Einstellungen und bringt deine Funksoftware zum Laufen.

RigReady fragt, was du machen möchtest, sucht dein Funkgerät an USB, liest sein Menü aus, testet Empfang und Senden und zeigt
danach genau, was du in deinem Programm einträgst. Menüs und Frequenz deines Geräts ändert RigReady nie selbst.

![Die Menüs eines FT-991A (hier auf Niederländisch): eines muss geändert werden](docs/images/menus.png)

**Dies ist eine erste Testversion:** FT8 mit WSJT-X, JTDX, MSHV, WS oder WSJT-Z, JS8 mit JS8Call, Hell, PSK und RTTY mit Fldigi (auch über flrig), KOGGE mit KOGGE Chat (Beta, unter Linux in Wine), SSTV mit MMSSTV oder YONIQ (Windows) oder QSSTV (Linux) und Packet mit AX25Chat, neu und teils noch ungetestet, mit Icom IC-7300, IC-7610 und IC-9700 sowie Yaesu FT-991, FT-991A und FT-818. IC-7300MK2, FTX-1, FT-710, FTDX101D/MP, FTDX3000, FT-817, FT-857, FT-897 und Xiegu G90 sind nach Handbuch enthalten und suchen noch Tester. Andere Geräte
werden manchmal auch gefunden, aber ihr Menü kann RigReady noch nicht prüfen. Dein Programm kann auch über Ham Radio Deluxe
laufen (neu, noch nicht mit einem echten Funkgerät getestet). CW und Sprechfunk kommen später.

## Installieren

- **Windows 10 und 11:** Lade `RigReady-setup-….exe` unter [Releases](https://github.com/ieddev/rigready/releases) herunter und starte
  es. Windows warnt eventuell vor einem unbekannten Herausgeber: Wähle *Weitere Informationen*, *Trotzdem ausführen*.
- **Linux (Debian, Ubuntu, Mint):** Lade `rigready_…_all.deb` unter [Releases](https://github.com/ieddev/rigready/releases) herunter
  und doppelklicke darauf, oder gib im selben Ordner `sudo apt install ./rigready_*_all.deb` ein. Die Windows-Version läuft nicht unter Wine.

Die [Anleitung](docs/PROCEDURE.de.md) erklärt jeden Bildschirm.

Der Inhalt der Ordner und die Lizenzen stehen in der [englischen README](README.md#contents).
