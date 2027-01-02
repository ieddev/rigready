"""
program_mshv.py - MSHV by LZ2HV: where is it, and what does the user enter in it? It controls the transceiver with its own
code instead of Hamlib. Names of windows, fields and choices come from its source code (version 2.76.8).
"""

import os

import rig_cat as cat
import rig_hrd as hrd
import rig_usb as usb

# The name in its list RIG, where it differs from ours (HvRigCat/yaesu/yaesu_def.h). An FT-818 is not in there; it answers like an FT-817.
RIG_NAMES = {1035: "Yaesu FT-991", 1034: "Yaesu FT-DX1200", 1037: "Yaesu FT-DX3000", 1032: "Yaesu FT-DX5000", 1042: "Yaesu FT-DX10",
             1040: "Yaesu FT-DX101", 1044: "Yaesu FT-DX101", 1041: "Yaesu FT-817", 1043: "Yaesu FT-897"}


def places(drive, program_files):
    """It is also distributed as a zip that can be unpacked anywhere; then only a running MSHV gives it away."""
    return ((drive, "MSHV*", "MSHV_WIN*.exe"), (program_files, "MSHV*", "MSHV_WIN*.exe"))


def kind(path):
    name = path.replace("\\", "/").rsplit("/", 1)[-1].lower()
    return "mshv" if name.startswith("mshv_win") and name.endswith(".exe") else ""


def ptt(rig):
    """PTT OFF: MSHV does nothing to transmit, the interface keys on the sound. The frequency still goes through CAT. Also if RTS on a second
    port transmits: that is its part Port 2, which always works next to the first."""
    return "PTT OFF" if rig.get("self_keying") or rig.get("ptt_port") else "PTT Via CAT COMMAND"


def settings(program, rig):
    """[(menu, [(field, value)])]. The order counts: choosing a RIG changes the Baud Rate, and choosing the Port opens it."""
    yaesu = cat.MODEL_NAME[rig["model"]].startswith("Yaesu")
    control = [("RIG", RIG_NAMES.get(rig["model"]) or cat.MODEL_NAME[rig["model"]]),
               ("RIG Mode", "None" if rig["model"] == cat.G90 or not rig.get("data", True) else "DIGU"),          # see program_wsjtx.py
               ("PTT Method", ptt(rig)),
               ("Baud Rate", str(rig["baud"]))]
    if yaesu and not cat.rts_keys(rig):                                     # MSHV opens the port with RTS off; menu CAT RTS may wait for it
        control.append(("Enable Read RTS ON", "✓"))
    control.append(("Port", os.path.realpath(rig["port"]) if "/" in rig["port"] else rig["port"]))
    return [("Options > Interface Control (Ctrl+I)", control + port_2(rig))] + sound(rig)


def port_2(rig):
    return [("Port 2: PTT Method", "PTT Via RTS"), ("Port 2: Port", rig["ptt_port"])] if rig.get("ptt_port") else []


def settings_hrd(rig, data):
    """Through Ham Radio Deluxe. data: MSHV can choose the data mode itself."""
    return [("Options > Interface Control (Ctrl+I)",
             [("RIG", "Ham Radio Deluxe"), ("RIG Mode", "DIGU" if data else "None"), ("PTT Method", ptt(rig)),
              ("Network: Server", hrd.HOST), ("Network: Port", str(hrd.PORT)), *port_2(rig)])] + sound(rig)


def settings_via(rig, via):
    """Through flrig, or a program that answers like rigctld."""
    host, port = rig["port"].rsplit(":", 1)
    return [("Options > Interface Control (Ctrl+I)",
             [("RIG", {"flrig": "FLRig", "cat4om": "Hamlib NET rigctl"}[via]), ("RIG Mode", "None" if rig["model"] == cat.G90 else "DIGU"),
              ("PTT Method", "PTT Via CAT COMMAND"), ("Network: Server", host), ("Network: Port", port)])] + sound(rig)


def sound(rig):
    names = usb.sound_names(rig["card"])
    return [("Options > Sound Settings (Ctrl+S)", [("Output Devices", names["out"]), ("Input Devices", names["in"])])] if rig["card"] else []
