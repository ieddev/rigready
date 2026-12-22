# Menu data

`common/data/ft8.json` says which menus matter for FT8, and also for JS8, Hell, PSK, RTTY and KOGGE, per transceiver. No code is needed for a new menu or transceiver whose menus can be
read via CAT.

| Field | Meaning |
|---|---|
| `hamlib_model` | Model number in Hamlib (`rigctl -l`); must also be in `MODELS` in `common/rig_cat.py` |
| `command` | Yaesu: `EX070`. Icom: the CI-V command in hex, `1A050067` |
| `name` | Exactly as on the screen of the transceiver, with the menu number if it has one. Never translated |
| `path` | Icom: where to find it, for example `MENU > SET > Connectors` |
| `values` | Name per value: `{"0": "MIC", "1": "REAR"}`. Without `values` it is a level (Icom 0-255, shown as a percentage) |
| `good` | Values that are right; the first one is what we advise |
| `range` | For levels: lowest and highest good value (Icom in percent) |
| `from_hz` | Optional: only check this if the transceiver is on this frequency or higher, for menus that only matter for FM |
| `verified` | `true` only if the value read via CAT was compared with the screen of a real transceiver. A manual can be wrong: for menus 072 and 077 of the FT-991A it was |
| `why` | Why it matters, in `nl`, `en` and `de` |
| `note` | Per transceiver, optional: something the user should know, in three languages |

`common/data/sstv.json` holds what SSTV needs on top of that. `based_on` names the file whose checks count too.

`common/data/packet.json` does the same for packet: its own checks are for DATA-FM on 2 m and 70 cm, those of FT8 count on HF. They have no `from_hz`, because
the transceiver may be on another band while the menus are read.

`common/data/nocat.json` lists transceivers without CAT that hang on a DigiRig. The computer cannot read them, so each check has only `name`, `wanted`
and `why`, and the user looks at the transceiver. `goals` says for which goals it can be chosen. Only add one that was tried with a real transceiver.

A check without `command` is for a menu that cannot be read via CAT, as on the FT-897: give `wanted` instead, and the user looks at it.

The same data comes from ied.nl (`common/rig_profiles.py`), where it is edited in wp-admin. What the server has for a transceiver and an application replaces the entry here;
`based_on` stays as it is here. These files are used without internet, and for what the server does not have.

Without `good` and `range` the value is only shown. Commands only read. Never add a command with a value behind it: that would write to the menu.
RigReady
itself throws away a command from the server that is not a plain question for that model (`reads_only`), for example because it has one digit too many.
`firmware` (from ied.nl only) is shown next to the menu: from which firmware the transceiver has it.
