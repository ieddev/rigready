"""
program_kogge.py - KOGGE Chat by PD3RAH (beta, for Windows; on Linux it runs in Wine): where is it, and what does the user enter in it?

It has a Dutch, an English and a German screen, so everything here that starts with @ is a key in lang/. The names of the fields
come from its maker. Its config.json may hold passwords of the user, so RigReady never opens that file.
"""

import os

import rig_cat as cat
import rig_system as system
import rig_usb as usb

EXE = "KOGGEChat.exe"
WINE_NAME = 31        # its list of sound cards shows no more than this of a name (seen in Wine, 23-12-2026)


def places(drive, program_files):
    return ((program_files + "*", "KOGGE Chat", EXE),)


def next_to(path):
    """Where it would be if this file, an uninstaller, is in its folder."""
    return [os.path.join(os.path.dirname(path), EXE)]


def kind(path):
    return "koggechat" if path.replace("\\", "/").rsplit("/", 1)[-1].lower() == EXE.lower() else ""


def settings(program, rig):
    """[(tab, [(field, value)])]. Make and model come first, because choosing them fills in the rest."""
    make, model = rig["name"].split(" ", 1)
    port = (" / ".join(system.wine_ports(rig["port"])) or "@kogge.see_below") if "/" in rig["port"] else rig["port"]
    fields = [("@kogge.make", make), ("@kogge.model", model), ("@kogge.port", port), ("@kogge.baud", str(rig["baud"]))]
    if cat.civ(rig):
        fields.append(("@kogge.address", f"{cat.civ(rig):02X}"))
    names = usb.sound_names(rig["card"])
    if "/" in rig["port"]:                                                     # Linux, so it runs in Wine
        names = {way: name[:WINE_NAME].rstrip() or "@kogge.see_below" for way, name in (usb.desktop_sound(rig["card"]) or names).items()}
    return [("@kogge.radio", fields + [("@kogge.ptt", "VOX" if rig.get("self_keying") else "RTS" if rig.get("ptt_port") else "@kogge.ptt_cat")])] + (
        [("@kogge.audio", [("@kogge.audio_in", names["in"]), ("@kogge.audio_out", names["out"])])] if rig["card"] else [])
