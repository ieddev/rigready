# Menu data

`common/data/ft8.json` says which menus matter for FT8, and also for JS8, Hell, PSK, RTTY and KOGGE, per transceiver. No code is needed for a new menu or transceiver whose menus can be
read via CAT.

| Field | Meaning |
|---|---|
| `hamlib_model` | Model number in Hamlib (`rigctl -l`); must also be in `MODELS` in `common/rig_cat.py` |
| `command` | Yaesu: `EX070`. Icom: the CI-V command in hex, `1A050067` |
| `name` | Exactly as on the screen of the transceiver, with the menu number if it has one. Never translated |
| `path` | Where to find it if the menus have no number, for example `MENU > SET > Connectors` |
| `values` | Name per value: `{"0": "MIC", "1": "REAR"}`. Without `values` it is a level (Icom 0-255, shown as a percentage, rounded down like the transceiver does) |
| `good` | Values that are right; the first one is what we advise |
| `range` | For levels: lowest and highest good value (Icom in percent) |
| `from_hz` | Optional: only check this if the transceiver is on this frequency or higher, for menus that only matter for FM |
| `verified` | `true` only if the value read via CAT was compared with the screen of a real transceiver. A manual can be wrong: for menus 072 and 077 of the FT-991A it was |
| `why` | Why it matters, in `nl`, `en` and `de` |
| `note` | Per transceiver, optional: something the user should know, in three languages |

`common/data/sstv.json` holds what SSTV needs on top of that. `based_on` names the file whose checks count too.

`common/data/packet.json` does the same for packet: its own checks are for DATA-FM on 2 m and 70 cm, those of FT8 count on HF. They have no `from_hz`, because
the transceiver may be on another band while the menus are read.

`common/data/nocat.json` lists transceivers without CAT that hang on a DigiRig or AIOC (`cables`; without it only a DigiRig). The computer cannot read them, so each check has only `name`, `wanted`
and `why`, and the user looks at the transceiver. `goals` says for which goals it can be chosen. Only add one that was tried with a real transceiver, or give its checks `"verified": false`; the user then sees that nobody checked them yet.

A check without `command` is for a menu that cannot be read via CAT, as on the FT-818 and FT-897: give `wanted` instead, and the user looks at it. `verified` is then
`true` if someone compared the name, number and advice with the screen of a real transceiver.

The same data comes from ied.nl (`common/rig_profiles.py`), where it is edited in wp-admin. What the server has for a transceiver and an application replaces the entry here;
`based_on` stays as it is here. These files are used without internet, and for what the server does not have.

Without `good` and `range` the value is only shown. Commands only read. Never add a command with a value behind it: that would write to the menu.
RigReady
itself throws away a command from the server that is not a plain question for that model (`reads_only`), for example because it has one digit too many.
`firmware` (from ied.nl only) is shown next to the menu: from which firmware the transceiver has it.

## Buttons outside the menu

`common/data/knobs.json` lists the buttons and touch keys that matter in DATA-USB (USB-D), per transceiver and the same for every application: `knobs` has the fields of a check, with
`why` as a key of `texts`. They are read only if the transceiver is in one of `KNOB_MODES`, because the width has other values in other modes. The server does not have them, and they are not shared.
`knobs_fm` is the list for FM-D (packet, SSTV), so far only for the IC-9700. It is read only if the goal needs FM on that frequency. `bytes` is the number of data bytes in the answer, if
it is not 1: the CI-V command `04` answers with the mode and the filter.

`command` is the question without the closing `;`, or the CI-V command in hex. Take care: `PR0` asks an FT-991A for its processor, but on an FT-950, FT-2000 or FTDX5000 it switches the
processor off. So there is no general rule for what is safe; `test_buttons_only_ask` lists what is allowed.

The Yaesu manuals say that `PR0` and `PR1` answer 1 for OFF and 2 for ON. According to the source of Hamlib (`newcat.c`) that is an error, and it is 0 and 1. We follow Hamlib until it is seen on a real one.
For the FT-710 and FTDX101D/MP they are left out: their manuals say the same, and the processor only works in USB and LSB anyway.

For the IC-7610, COMP (`1644`) is left out: in USB-D it is always off on the screen, but the answer is the setting for SSB. The user cannot change it there either.
Whether the IC-7300 and IC-9700 do the same is not known yet (test T75).

`RF0` asks an FTDX101D/MP for its roofing filter. The answer has other numbers than the command that sets it, and the 300 Hz filter is the letter `A`; that counts as 10 in `values`.
