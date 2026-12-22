"""
program_kogge.py - KOGGE Chat by PD3RAH (beta, only for Windows): where is it, and what does the user enter in it?

The names of the fields come from its maker. Its config.json may hold passwords of the user, so RigReady never opens that file.
"""

import os

import rig_cat as cat
import rig_usb as usb

EXE = "KOGGEChat.exe"


def places(drive, program_files):
    return ((program_files + "*", "KOGGE Chat", EXE),)


def next_to(path):
    """Where it would be if this file, an uninstaller, is in its folder."""
    return [os.path.join(os.path.dirname(path), EXE)]


def kind(path):
    return "koggechat" if path.replace("\\", "/").rsplit("/", 1)[-1].lower() == EXE.lower() else ""


def settings(program, rig):
    """[(part, [(field, value)])]. Brand and model come first, because choosing them fills in the rest."""
    brand, model = rig["name"].split(" ", 1)
    fields = [("Merk", brand), ("Model", model), ("COM-poort", rig["port"]), ("Baudrate", str(rig["baud"]))]
    if rig["model"] in cat.ICOM_ADDRESS:
        fields.append(("CI-V-adres", f"{cat.ICOM_ADDRESS[rig['model']]:02X}"))
    names = usb.sound_names(rig["card"])
    return [("Instellingen > Transceiver", fields + [("PTT-methode", "CAT")])] + (
        [("Instellingen > Audio", [("Audio-ingang", names["in"]), ("Audio-uitgang", names["out"])])] if rig["card"] else [])
