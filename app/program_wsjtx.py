"""
program_wsjtx.py - WSJT-X and the programs made from it: WS, WSJT-Z and JTDX. Where are they, and what does the user enter
in them? They have the same Settings window, so they share this file.

Field names and choices are written exactly as the program shows them and are therefore never translated.
"""

import os

import rig_cat as cat
import rig_hrd as hrd
import rig_system as system
import rig_usb as usb

# The name in the list Rig, where it differs from brand + model
RIG_NAMES = {1037: "Yaesu FTDX-3000", 1042: "Yaesu FTDX-10", 1040: "Yaesu FTDX-101D", 1044: "Yaesu FTDX-101MP",
             1034: "Yaesu FTDX-1200", 1032: "Yaesu FTDX-5000"}


def places(drive, program_files):
    """Where the installers put them on Windows, besides what the list of installed apps tells."""
    return ((drive, "WSJT", "*", "bin", "wsjtx.exe"), (program_files, "wsjtx", "bin", "wsjtx.exe"),
            (drive, "WS", "bin", "ws.exe"), (drive, "WS", "*", "bin", "ws.exe"),               # C:\\WS\\3.2.1\\bin\\ws.exe
            (drive, "JTDX*", "bin", "jtdx.exe"), (drive, "JTDX*", "*", "bin", "jtdx.exe"))     # C:\\JTDX64\\2.2.159\\bin


def kind(path):
    """'wsjtx', 'ws', 'wsjtz' or 'jtdx' for the .exe of one of them, otherwise ''."""
    name = path.replace("\\", "/").rsplit("/", 1)[-1].lower()
    if name == "wsjtx.exe":
        return "wsjtz" if system.wsjtx_kind(path) == "WSJT-Z" else "wsjtx"
    return {"ws.exe": "ws", "jtdx.exe": "jtdx"}.get(name, "")


def ptt(rig):
    """VOX: the program does nothing to transmit, the interface keys on the sound. The frequency still goes through CAT."""
    return "VOX" if rig.get("self_keying") else "RTS" if rig.get("ptt_port") else "CAT"


def ptt_fields(rig):
    """RTS can be on another port than CAT, as with a microHAM. The choice of that port is next to RTS, in the part PTT Method."""
    return [("PTT Method", ptt(rig))] + ([("PTT Method: Port", rig["ptt_port"])] if rig.get("ptt_port") else [])


def settings(program, rig):
    """[(tab, [(field, value)])] for File > Settings."""
    radio = [("Rig", RIG_NAMES.get(rig["model"]) or cat.MODEL_NAME[rig["model"]]),
             ("Port" if program == "jtdx" else "Serial Port", os.path.realpath(rig["port"]) if "/" in rig["port"] else rig["port"]),
             ("Baud Rate", str(rig["baud"])),
             ("Data Bits", "Default"),
             ("Stop Bits", "Default"),
             ("Handshake", "None" if rig.get("handshake") else "Default")]
    if rig.get("handshake") == "none":                   # it only answered with RTS on
        radio.append(("Force Control Lines, RTS", "High"))
    if cat.rts_keys(rig):                                # RTS on would key the transceiver all the time
        radio += [("Force Control Lines, DTR", "Low"), ("Force Control Lines, RTS", "Low")]
    # Hamlib 4.5, which Linux distributions still have, cannot set the data mode of a G90; so the user does that
    radio += [*ptt_fields(rig), ("Mode", "None" if rig["model"] == cat.G90 or not rig.get("data", True) else "Data/Pkt"), ("Split Operation", "Fake It")]
    return [("Radio", radio)] + audio(rig)


def settings_hrd(rig, data):
    """Through Ham Radio Deluxe. data: the program can choose the data mode itself."""
    return [("Radio", [("Rig", "Ham Radio Deluxe"), ("Network Server", f"{hrd.HOST}:{hrd.PORT}"), *ptt_fields(rig),
                       ("Mode", "Data/Pkt" if data else "None"), ("Split Operation", "Fake It")])] + audio(rig)


VIA_NAMES = {"flrig": "FLRig FLRig", "cat4om": "Hamlib NET rigctl"}       # in the list Rig


def settings_via(rig, via):
    """Through flrig, or a program that answers like rigctld. How to transmit is up to that program, so here it is always CAT."""
    return [("Radio", [("Rig", VIA_NAMES[via]), ("Network Server", rig["port"]), ("PTT Method", "CAT"),
                       ("Mode", "None" if rig["model"] == cat.G90 else "Data/Pkt"), ("Split Operation", "Fake It")])] + audio(rig)


def audio(rig):
    names = usb.sound_names(rig["card"])
    return [("Audio", [("Input", names["in"]), ("Output", names["out"])])] if rig["card"] else []
