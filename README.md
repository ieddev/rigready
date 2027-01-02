# RigReady

**English** · [Nederlands](README.nl.md) · [Deutsch](README.de.md)

Finds your transceiver, checks its settings and gets your ham radio software working.

RigReady asks what you want to do, finds your transceiver on USB, reads its menu, tests receiving and transmitting, and
then shows exactly what to enter in your program. It never changes the menus or the frequency of your transceiver itself.

![The menus of an FT-991A: one of them must be changed](docs/images/menus.png)

**This is a first test version:** FT8 with WSJT-X, JTDX, MSHV, WS or WSJT-Z, JS8 with JS8Call, Hell, PSK and RTTY with Fldigi, KOGGE with KOGGE Chat (beta, on Linux in Wine), SSTV with MMSSTV or YONIQ (Windows) or QSSTV (Linux) and packet with AX25Chat, new and partly untested, with the Icom IC-7300, IC-7610 and IC-9700 and the Yaesu FT-991, FT-991A and FT-818. A transceiver that flrig or CAT4OM already controls works too, while that program stays open (not yet tried with a real one).
The IC-7300MK2, FTX-1, FT-710, FTDX101D/MP, FTDX3000, FT-817, FT-857, FT-897 and Xiegu G90 are in it from their manuals and still need a tester. Other rigs may be found too, but RigReady cannot check their menus yet. Your program can also run through Ham Radio Deluxe (new, not tested with a real rig yet).
CW and phone come later.

## Installing

- **Windows 10 and 11:** download `RigReady-setup-….exe` from [Releases](https://github.com/ieddev/rigready/releases) and start it.
  Windows may warn that the publisher is unknown: choose *More info*, *Run anyway*.
- **Linux (Debian, Ubuntu, Mint):** download `rigready_…_all.deb` from [Releases](https://github.com/ieddev/rigready/releases) and
  double-click it, or type `sudo apt install ./rigready_*_all.deb` in the folder where it is. The Windows version does not work in Wine.

The [manual](docs/PROCEDURE.en.md) explains every screen.

## Without a transceiver

`python3 app/rigready.py --demo` shows all screens with a simulated FT-991A (also: `ic7300`, `ic7300mk2`, `ic9700`, `ic7610`, `ft897`, `ft710`, `ftdx101`, `ftdx1200`, `g90`, `digirig`, `aioc`, `busy`, `none`).

## Contents

| Folder | What |
|---|---|
| `common/` | Finding the transceiver, reading menus, sound and keying, without texts for the user. Meant to become the shared source for AX25Chat and Noodnet too |
| `common/data/` | Which menus matter per transceiver, see [docs/MENUS.md](docs/MENUS.md) |
| `app/` | The window, the screens, and per program what to enter |
| `lang/` | All texts: `nl.json`, `en.json`, `de.json` |
| `install/` | Windows installer and Linux package |
| `docs/` | Manual (Dutch, English, German) and test plan (Dutch) |
| `tests/` | `python3 -m unittest discover -s tests`, also with simulated transceivers through the real Hamlib |

## Licence and origin

Code: [EUPL-1.2](LICENSE). Documentation: [CC BY-SA 4.0](docs/LICENSE). Made by Gert de Haan (PD3PAM) and Claude.AI.
The search comes from [AX25Chat](https://github.com/ieddev/AX25Chat). RigReady uses
[Hamlib](https://github.com/Hamlib/Hamlib) (LGPL), [pywebview](https://pywebview.flowrl.com) (BSD) and
[sounddevice](https://python-sounddevice.readthedocs.io) with PortAudio (MIT).
