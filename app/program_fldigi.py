"""
program_fldigi.py - Fldigi by W1HKJ, for Hellschreiber, PSK31, RTTY and many other modes: where is it, and what does the user enter
in it? It controls the transceiver with its own Hamlib, or leaves that to flrig, a program by the same maker.

Names of pages and fields come from the source code of Fldigi 4.2.13 and flrig 2.1.00.
"""

import os
import re

import program_sstv as sstv
import program_wsjtx as wsjtx
import rig_cat as cat
import rig_usb as usb

FLRIG = "https://sourceforge.net/projects/fldigi/files/flrig/"
XCVR = "flrig: Config > Setup > Transceiver > Xcvr"

# How flrig calls a transceiver, where that is not simply the model. None: flrig does not know it.
FLRIG_NAMES = {"FT-818": "FT-818ND", "FT-857": "FT-857D", "FT-897": "FT-897D", "FT-2000D": "FT-2000", "FTDX101D": "FTdx101D", "FTDX101MP": "FTdx101MP",
               "FTDX5000": "FTdx5000", "IC-910": "IC-910H", "TM-D710": "TMD710", "TM-V71": None, "G90": "Xiegu-G90", "TH-D74": None, "ID-5100": None}


def places(drive, program_files):
    return ((program_files + "*", "fldigi*", "fldigi.exe"), (drive, "fldigi*", "fldigi.exe"))      # Program Files (x86)\\fldigi-4.2.13


def next_to(path):
    """Where it would be if this file, an uninstaller, is in its folder."""
    return [os.path.join(os.path.dirname(path), "fldigi.exe")]


def kind(path):
    return "fldigi" if re.search(r"(^|[\\/])fldigi\.exe$", path, re.I) else ""


def flrig_name(rig):
    model = rig["name"].split(" ", 1)[1]
    return FLRIG_NAMES.get(model, model)


def lines(rig):
    """(RTS/CTS handshake, RTS always on) as they worked while searching."""
    none = rig.get("handshake") == "none"
    return rig["model"] in cat.HANDSHAKE_HW and not rig.get("handshake"), none


def tick(on):
    return "✓" if on else "☐"


def via_cat(rig):
    return not rig.get("self_keying") and not rig.get("ptt_port")


def separate(rig):
    """RTS on another port than CAT transmits."""
    return [("Rig Control > Hardware PTT", [("Use separate serial port PTT", "✓"), ("Device", rig["ptt_port"]), ("Use RTS", "✓"),
                                            ("RTS = +V", "☐"), ("Use DTR", "☐")])] if rig.get("ptt_port") else []


def settings(program, rig):
    """[(page, [(field, value)])] for Configure > Config Dialog. Rig comes first, because choosing it changes the rest."""
    hardware, rts = lines(rig)
    port = os.path.realpath(rig["port"]) if "/" in rig["port"] else rig["port"]
    return [("Rig Control > Hamlib", [
        ("Rig", wsjtx.RIG_NAMES.get(rig["model"]) or cat.MODEL_NAME[rig["model"]]), ("Device", port), ("Baud rate", str(rig["baud"])),
        ("Stopbits", sstv.stop_bits(rig["model"])), ("Sideband", "Rig mode"), ("PTT via Hamlib command", tick(via_cat(rig))),
        ("RTS/CTS flow control", tick(hardware)), ("RTS +12", tick(rts)), ("DTR +12", "☐"), ("Use Hamlib", "✓")])] + separate(rig) + sound(rig)


def settings_flrig(rig):
    """First flrig, then Fldigi. flrig itself turns RTS and DTR on for several Icoms; with the menu USB SEND on RTS or DTR those
    would transmit all the time."""
    hardware, rts = lines(rig)
    port = os.path.realpath(rig["port"]) if "/" in rig["port"] else rig["port"]
    first = [("Rig", flrig_name(rig) or "?"), ("@flrig.port", port), ("Baud", str(rig["baud"])),
             ("2 Stop Bits" if sstv.stop_bits(rig["model"]) == "2" else "1 Stop Bit", "✓"),
             ("RTS/CTS", tick(hardware)), ("RTS +12 v", tick(rts)), ("DTR +12 v", "☐")]
    if cat.civ(rig):
        first.append(("CI-V adr", f"{cat.civ(rig):02X}"))
    return [(XCVR, first), ("flrig: Config > Setup > Transceiver > PTT-Generic", [("PTT on CAT Serial Port: CAT", "BOTH" if via_cat(rig) else "OFF")] + (
                [("PTT control on Separate Serial Port: Port", rig["ptt_port"]), ("RTS", "BOTH"), ("DTR", "OFF"), ("RTS +12 v", "☐")] if rig.get("ptt_port") else [])),
            *client("127.0.0.1", "12345", "Fldigi: ")] + sound(rig, "Fldigi: ")


def client(host, port, program=""):
    """Fldigi leaves the transceiver to flrig."""
    return [(program + "Rig Control > Hamlib", [("Use Hamlib", "☐")]),
            (program + "Rig Control > flrig", [("Enable flrig xcvr control with fldigi as client", "✓"), ("Addr", host), ("Port", port)])]


def settings_via(rig, via):
    """flrig, or a program that answers like rigctld, controls the transceiver already."""
    if via == "flrig":
        return client(*rig["port"].rsplit(":", 1)) + sound(rig)
    return [("Rig Control > Hamlib", [("Rig", wsjtx.VIA_NAMES[via]), ("Device", rig["port"]), ("Sideband", "Rig mode"),
                                      ("PTT via Hamlib command", "✓"), ("Use Hamlib", "✓")])] + sound(rig)


def sound(rig, program=""):
    names = usb.sound_names(rig["card"])
    return [(program + "Soundcard > Devices", [("PortAudio", "✓"), ("Capture", names["in"]), ("Playback", names["out"])])] if rig["card"] else []
