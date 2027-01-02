"""
program_sstv.py - MMSSTV by JE3HHT and YONIQ by EA1IMW, which was made from it: where are they, and what does the user enter in
them? Both only exist for Windows. MMSSTV sends the CAT commands to transmit itself; YONIQ leaves that to OmniRig.

Names of windows, fields and choices come from their source code (MMSSTV 1.13, YONIQ 2020) and that of OmniRig. YONIQ shows the
same screens, partly in Spanish. A field that starts with @ is a key in lang/: that field has no name on the screen.
"""

import os

import rig_cat as cat
import rig_system as system
import rig_usb as usb

SETUP = "Option > Setup MMSSTV > "
LIST = "@sstv.list"                 # the list with brands at the bottom of the window Radio command

ICOM = "Icom  xx=addr 01-7F"
YAESU_NEW, YAESU_OLD = "YAESU FT-9000, 2000, 950, 450", "YAESU FT-736, 817, 847, 857, 897"
# MMSSTV reads the frequency as 8 digits. The newer ones send 9, so MMSSTV would show 1.423 for 14.230 MHz: no polling there.
POLLING = {1037: "FT-2000", 1034: "FT-2000", 1032: "FT-2000", 1029: "FT-2000", 1028: "FT-950", 1027: "FT-450"}
LAST_BAUD = 19200                   # the list Baud of MMSSTV ends here, on every Windows; it accepts a higher speed that is typed
KENWOOD = {2014, 2007}              # the Kenwoods with the commands of MMSSTV; the FM ones are different
OMNIRIG = {1035: "FT-991", cat.G90: "Xiegu-G90"}          # the name in OmniRig, where it is not simply the model


def places(drive, program_files):
    return tuple((*folder, name) for name in ("MMSSTV.exe", "YONIQ.exe") for folder in (
        (drive, "Ham*", "MMSSTV*"), (drive, "MMSSTV*"), (program_files + "*", "MMSSTV*"),      # * also finds (x86)
        (drive, "Ham*", "*YONIQ*"), (drive, "*YONIQ*"), (program_files + "*", "*YONIQ*")))


def next_to(path):
    """Where they would be if this file, an uninstaller, is in their folder."""
    return [os.path.join(os.path.dirname(path), name) for name in ("MMSSTV.exe", "YONIQ.exe")]


def kind(path):
    name = path.replace("\\", "/").rsplit("/", 1)[-1].lower()
    return system.sstv_kind(path).lower() if name in ("mmsstv.exe", "yoniq.exe") else ""


def settings(program, rig):
    """[(window, [(field, value)])]. The order counts: choosing the brand fills in the commands and changes xx."""
    if cat.no_cat(rig) or rig.get("self_keying") or rig.get("ptt_port"):          # PTT > Port keys with RTS and DTR; nothing else to control
        # An interface that keys on sound needs no port. Both use the port for CAT to transmit too, so then not that one either.
        port = [("Port", "NONE" if rig.get("self_keying") else rig.get("ptt_port") or rig["port"])] + ([("Omni-Rig", "☐")] if program == "yoniq" else [])
        return [(SETUP + "TX > PTT", port)] + ([] if program == "yoniq" else [
            (SETUP + "TX > PTT > Radio command", [("Port", "NONE")])]) + sound(rig)
    if program == "yoniq":
        return [("Omni-Rig Settings > RIG 1", omnirig(rig)),
                (SETUP + "TX > PTT", [("Port", "NONE"), ("Omni-Rig", "✓")])] + sound(rig)
    return ([(SETUP + "TX > PTT", [("Port", "NONE")])]
            + [(SETUP + "TX > PTT > Radio command", fields) for fields in [radio_command(rig)] if fields] + sound(rig))


def speaks_civ(rig):
    return cat.MODEL_NAME[rig["model"]].startswith(("Icom", "Xiegu"))


def radio_command(rig):
    """The window Radio command, or [] for a transceiver whose commands MMSSTV does not have."""
    model = rig["model"]
    icom = speaks_civ(rig)
    if icom:
        rows = [(LIST, ICOM), ("xx=", f"{cat.civ(rig):02X}"), ("VFO polling", "ICOM CI-V")]
    elif model in cat.YAESU_NEWCAT:
        rows = [(LIST, YAESU_NEW), ("VFO polling", POLLING.get(model, "NONE"))]
    elif cat.MODEL_NAME[model].startswith("Yaesu"):
        rows = [(LIST, YAESU_OLD), ("VFO polling", "FT-817, 847, 857, 897")]
    elif model in KENWOOD or rig.get("more") and cat.MODEL_NAME[model].startswith(("Kenwood", "Elecraft")):
        rows = [(LIST, "Kenwood, Elecraft"), ("VFO polling", "KENWOOD")]
    else:
        return []
    # DTR/RTS PTT off: MMSSTV keeps RTS on all the time. A Yaesu or Kenwood may wait for that; an Icom could start to
    # transmit by it (menu USB SEND), and so does a DigiRig, so there RTS only goes on together with the command to transmit.
    return rows + [("Port", rig["port"]), ("Baud", str(rig["baud"])), ("Data length", "8bits"),
                   ("Stop", stop_bits(model) + ("bit" if stop_bits(model) == "1" else "bits")), ("Parity", "None"),
                   ("flow control: XON/XOFF", "☐"), ("flow control: CTS", "☐"),
                   ("DTR/RTS: PTT", "✓" if icom or cat.rts_keys(rig) else "☐")]


def type_baud(program, rig):
    """Must the user type the speed, because MMSSTV does not have it in its list? (OmniRig has all of them.)"""
    return program == "mmsstv" and not cat.no_cat(rig) and not rig.get("self_keying") and not rig.get("ptt_port") and rig["baud"] > LAST_BAUD and bool(radio_command(rig))


def stop_bits(model):
    return cat.STOP_BITS.get(model) or ("2" if cat.MODEL_NAME[model].startswith("Yaesu") and model != 1049 else "1")         # the FT-710 has 1 (Hamlib and its menu)


def omnirig(rig):
    model = rig["model"]
    name = cat.MODEL_NAME[model]
    return [("Rig type", OMNIRIG.get(model) or name.split(" ", 1)[1]), ("Port", rig["port"].replace("COM", "COM ")),
            ("Baud rate", str(rig["baud"])), ("Data bits", "8"), ("Parity", "None"), ("Stop bits", stop_bits(model)),
            ("RTS", "Low" if speaks_civ(rig) or cat.rts_keys(rig) else "High"), ("DTR", "Low")]


def settings_hrd(rig, data):
    """MMSSTV through Ham Radio Deluxe, with the plug-in HRDPTT. It never changes the mode, so data does not matter."""
    return [(SETUP + "TX > PTT", [("Port", rig.get("ptt_port") or "NONE")]),
            (SETUP + "TX > PTT > Radio command", [("Port", "NONE" if rig.get("self_keying") or rig.get("ptt_port") else "HRDPTT")])] + sound(rig)


def sound(rig):
    """Both ask Windows for the names in the old way (waveIn/waveOut), which cuts them off after 31 characters."""
    names = usb.sound_names(rig["card"])
    return [(SETUP + "Misc > Sound Card", [("In", names["in"][:31]), ("Out", names["out"][:31])])] if rig["card"] else []
