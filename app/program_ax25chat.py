"""
program_ax25chat.py - AX25Chat by PD3PAM (packet radio: chat, BBS and APRS): where is it, and what does the user enter in it?
Usually nothing: its own search finds the same transceiver. The card is there to compare with, and to fill in by hand if that
search fails. Names of tabs, fields and choices are those of AX25Chat 0.79, which only exists in Dutch.
"""

import os
import re

import rig_cat as cat
import rig_usb as usb

MODELS = {m for m, *_ in cat.MODELS} - {cat.G90}                     # the transceivers that AX25Chat can control
NAMES = {1035: "Yaesu FT-991 / FT-991A"}                 # its name in the list Set, where it differs from brand + model
TXDELAY = {"Baofeng UV-5R": 350}                         # ms between keying and data; the others do well with 300


def places(drive, program_files):
    """The installer puts it in the folder of the user, or in Program Files if asked to install it for everyone."""
    return ((os.environ.get("LOCALAPPDATA", "?"), "Programs", "AX25Chat", "AX25Chat.exe"), (program_files, "AX25Chat", "AX25Chat.exe"))


def kind(path):
    return "ax25chat" if path.replace("\\", "/").rsplit("/", 1)[-1].lower() == "ax25chat.exe" else ""


def knows(rig):
    return cat.no_cat(rig) or rig["model"] in MODELS


def port_name(port):
    """How its lists show the port: COM5, or on Linux the fixed name without the serial number."""
    if not port.startswith("/"):
        return port
    name = re.sub(r"(-if0\d)?-port0$", "", re.sub(r"_[0-9A-Fa-f]{6,}", "", re.sub(r"^usb-", "", usb.name(port))))
    letter = usb.port_letter(usb.name(port))
    return name + (f" [poort {letter}]" if letter else "")


def settings(program, rig):
    """[(place, [(field, value)])], in the order of its form."""
    fields = [("Geluidskaart van de set", rig["card"])] if rig["card"] else []
    port = port_name(rig["port"])
    if cat.no_cat(rig):
        fields += [("Besturing", "AIOC: alleen PTT (DTR aan, RTS uit)" if rig["ptt"] == "DTR" else "RTS: alleen PTT (DigiRig, SCU-17 poort B)"),
                   ("PTT-poort", port), ("Modem", "1200 baud (VHF/UHF)"),
                   ("TXDELAY", str(TXDELAY.get(rig["name"], 300)))]
    elif knows(rig):
        fields += [("Besturing", "CAT: AX25Chat bestuurt de set (Icom, Yaesu)"),
                   ("Set", NAMES.get(rig["model"]) or cat.MODEL_NAME[rig["model"]]), ("CAT-poort", port), ("Snelheid", f"{rig['baud']} baud"),
                   ("Handshake", "Geen handshake, RTS aan" if rig.get("handshake") == "none" else "Standaard van het model"),
                   ("Modem", "Automatisch"), ("TXDELAY", "300")]
    return [("Set > Handmatig instellen", fields)]
