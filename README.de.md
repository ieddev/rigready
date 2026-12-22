# RigReady

[English](README.md) · [Nederlands](README.nl.md) · **Deutsch**

Findet dein Funkgerät, prüft seine Einstellungen und bringt deine Funksoftware zum Laufen.

RigReady fragt, was du machen möchtest, sucht dein Funkgerät an USB, liest sein Menü aus, testet Empfang und Senden und zeigt
danach genau, was du in deinem Programm einträgst. Menüs und Frequenz deines Geräts ändert RigReady nie selbst.

![Die Menüs eines FT-991A (hier auf Niederländisch): eines muss geändert werden](docs/images/menus.png)

**Dies ist eine erste Testversion:** FT8 mit WSJT-X, WS oder WSJT-Z, mit Icom IC-7300 und IC-9700 sowie Yaesu FT-991 und FT-991A. Andere Geräte
werden manchmal auch gefunden, aber ihr Menü kann RigReady noch nicht prüfen. JTDX, Ham Radio Deluxe, Packet, CW und
Sprechfunk kommen später.

## Installieren

- **Windows 10 und 11:** Lade `RigReady-setup-….exe` unter [Releases](https://github.com/ieddev/rigready/releases) herunter und starte
  es. Windows warnt eventuell vor einem unbekannten Herausgeber: Wähle *Weitere Informationen*, *Trotzdem ausführen*.
- **Linux (Debian, Ubuntu, Mint):** `bash <(curl -sL https://raw.githubusercontent.com/ieddev/rigready/main/install/linux/install.sh)`

Die [Anleitung](docs/PROCEDURE.de.md) erklärt jeden Bildschirm.

Der Inhalt der Ordner und die Lizenzen stehen in der [englischen README](README.md#contents).
