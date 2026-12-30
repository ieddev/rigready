"""
rig_winsound.py - see whether Windows processes the sound of the transceiver itself (Audio enhancements, such as Voice Clarity).

That is made for speech: it takes noise and weak digital signals away, also when the level looks right. We only read the
setting, we never change it. Windows keeps it per sound card and per direction in the registry (PKEY_AudioEndpoint_Disable_SysFx).
Microsoft does not document that place, so if reading fails the answer is None: unknown.

Part of the shared code of RigReady: no texts for the user. Standard Python only.
"""

import os
import sys

import rig_usb as usb

DEVICES = r"SOFTWARE\Microsoft\Windows\CurrentVersion\MMDevices\Audio"
FOLDER = {"in": "Capture", "out": "Render"}
DISABLED = "{1da5d803-d492-4edd-8c23-e0c0ffee7f0e},5"        # 1 = the user switched the enhancements off
ACTIVE = 1


def _value(path, name):
    """A value from HKEY_LOCAL_MACHINE, or None if it is not there."""
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path, 0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as key:
            return winreg.QueryValueEx(key, name)[0]
    except OSError:
        return None


def _state(card, direction):
    endpoint = usb.endpoint(card, direction)
    path = "\\".join((DEVICES, FOLDER[direction], endpoint))
    state = _value(path, "DeviceState") if endpoint else None
    if not isinstance(state, int) or state & 0xF != ACTIVE:      # the higher bits may be in use
        return None                                         # unplugged or in another USB port by now
    disabled = _value(path + r"\FxProperties", DISABLED)
    return "default" if disabled is None else "off" if disabled == 1 else "on"


def enhancements(card):
    """{'in': state, 'out': state}: 'off', 'on', 'default' (never chosen: Windows decides, usually on) or None (unknown)."""
    result = {"in": None, "out": None}
    if sys.platform != "win32" or not card:
        return result
    for direction in result:
        try:
            result[direction] = _state(card, direction)
        except Exception as error:                          # only advice: it may never stop a test
            print(f"audio enhancements: {type(error).__name__}: {error}", flush=True)
    return result


def open_settings():
    """Open the page Sound in the settings of Windows."""
    if sys.platform == "win32":
        try:
            os.startfile("ms-settings:sound")
        except OSError as error:
            print(f"sound settings: {error}", flush=True)
