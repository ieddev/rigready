"""
rig_cat.py - find a transceiver via CAT with Hamlib (rigctl), read its frequency and mode, and key it for a short test.

  search()     tries known models and speeds on the USB ports (see rig_usb.py for recognising the USB devices)
  status()     frequency and mode of the transceiver that was found
  key()        transmit for a few seconds; rigctl itself switches PTT off again, even if the caller stops

Every call starts rigctl once and closes the port again, so that WSJT-X or another program can use it afterwards.
Nothing here changes frequency, mode or menus. No texts for the user, only codes. Standard Python only.
"""

import re
import subprocess
import time

import rig_system as system
import rig_usb as usb

RIGCTL = system.program("rigctl")
SEARCH_SECONDS = 90

# (Hamlib number, brand, model, speeds to try)
MODELS = [
    (3081, "Icom", "IC-9700", [115200, 19200, 9600]),
    (3073, "Icom", "IC-7300", [115200, 19200, 9600]),
    (3085, "Icom", "IC-705", [115200, 19200, 9600]),
    (3070, "Icom", "IC-7100", [19200, 115200, 9600]),
    (3068, "Icom", "IC-9100", [19200, 115200, 9600]),
    (3044, "Icom", "IC-910", [19200, 9600]),
    (3071, "Icom", "ID-5100", [19200, 9600]),
    (1035, "Yaesu", "FT-991", [4800, 38400, 9600, 19200]),             # menu 031 CAT RATE, default 4800
    (1037, "Yaesu", "FTDX3000", [4800, 38400, 9600, 19200]),           # menu 038 CAT RATE; 037 CAT SELECT = USB
    (1051, "Yaesu", "FTX-1", [38400]),                                 # CAT-1 RATE, default 38400; Hamlib 4.7+
    (1041, "Yaesu", "FT-818", [38400, 9600, 4800]),
    (1020, "Yaesu", "FT-817", [38400, 9600, 4800]),
    (1022, "Yaesu", "FT-857", [38400, 9600, 4800]),
    (1043, "Yaesu", "FT-897D", [38400, 9600, 4800]),
    (1023, "Yaesu", "FT-897", [38400, 9600, 4800]),
    (1001, "Yaesu", "FT-847", [57600, 9600, 4800]),
    (2014, "Kenwood", "TS-2000", [57600, 9600, 38400]),
    (2034, "Kenwood", "TM-D710", [57600, 9600]),
    (2035, "Kenwood", "TM-V71", [57600, 9600]),
    (2042, "Kenwood", "TH-D74", [9600, 57600]),
    (2007, "Kenwood", "TS-790", [4800, 9600]),
    (3088, "Xiegu", "G90", [19200]),                                   # fixed speed, separate cable or interface
]
# Only tried if the USB name tells that it is this one (an Icom), or recognised by the answer to ID; (a Yaesu)
BY_NAME = [
    (3078, "Icom", "IC-7610", [115200, 19200, 9600]),
    (3094, "Icom", "IC-7300MK2", [115200, 19200, 9600]),               # before the IC-7300, whose name is in its name; Hamlib 4.7+
    (3063, "Icom", "IC-7600", [19200, 9600]),
    (3067, "Icom", "IC-7410", [19200, 9600]),
    (3061, "Icom", "IC-7200", [19200, 9600]),
    (1049, "Yaesu", "FT-710", []),
    (1036, "Yaesu", "FT-891", []),
    (1042, "Yaesu", "FTDX10", []),
    (1040, "Yaesu", "FTDX101D", []),
    (1044, "Yaesu", "FTDX101MP", []),
    (1034, "Yaesu", "FTDX1200", []),
    (1032, "Yaesu", "FTDX5000", []),
    (1029, "Yaesu", "FT-2000", []),
    (1028, "Yaesu", "FT-950", []),
    (1027, "Yaesu", "FT-450", []),
]
MODEL_NAME = {m: f"{brand} {model}" for m, brand, model, _ in MODELS + BY_NAME}
SPEEDS = {m: speeds for m, _, _, speeds in MODELS + BY_NAME}
DEFAULT_SPEEDS = {"Icom": [115200, 19200, 9600]}

# Models for which Hamlib uses the RTS/CTS handshake. There Hamlib refuses rts_state=OFF ("cannot set RTS with
# hardware handshake"), and an FT-991 for example was never found. So leave RTS alone for these.
HANDSHAKE_HW = {1035, 1037, 2014, 2034, 2007,      # FT-991/991A, FTDX3000, TS-2000, TM-D710, TS-790
                1027, 1028, 1029, 1032, 1034, 1036, 1040, 1042, 1044}      # all Yaesu of BY_NAME except the FT-710
# If that handshake does not work (the transceiver does not set CTS, for instance by menu CAT RTS or the driver), try
# once more without handshake and with RTS on. If that works, other programs need the same setting: handshake 'none'.
CONF_NO_HANDSHAKE = "serial_handshake=None,rts_state=ON"
# Handshake 'off': without handshake and with RTS off, for such a model on a port where RTS transmits (DigiRig, microHAM).
# Yaesu with the 'newcat' protocol (FA; ID; ...): the answer to ID; tells which model it really is.
YAESU_ID = {"0570": (1035, "Yaesu FT-991"), "0670": (1035, "Yaesu FT-991A"), "0462": (1037, "Yaesu FTDX3000"),
            "0840": (1051, "Yaesu FTX-1"), "0800": (1049, "Yaesu FT-710"), "0761": (1042, "Yaesu FTDX10"),
            "0681": (1040, "Yaesu FTDX101D"), "0682": (1044, "Yaesu FTDX101MP"), "0583": (1034, "Yaesu FTDX1200"),
            "0362": (1032, "Yaesu FTDX5000"), "0251": (1029, "Yaesu FT-2000"), "0252": (1029, "Yaesu FT-2000D"),
            "0310": (1028, "Yaesu FT-950"), "0241": (1027, "Yaesu FT-450"), "0244": (1027, "Yaesu FT-450D"),
            "0650": (1036, "Yaesu FT-891"), "0135": (1036, "Yaesu FT-891")}        # Hamlib has 0135 for the FT-891
YAESU_NEWCAT = {m for m, _ in YAESU_ID.values()}
# The model to look for any of these with. Not the FT-991: opened as FT-991, Hamlib writes to menu 032, also if it is an
# FTDX3000, FT-950 or FT-2000 where 032 is something else. As FTDX101D it goes by the real ID (Hamlib newcat_open).
YAESU_SEARCH = 1040
SPEEDS[YAESU_SEARCH] = [4800, 38400, 9600, 19200]
# Models that only exist in a new Hamlib, with an older one that speaks (nearly) the same CAT protocol.
SUBSTITUTE = {1051: 1035, 1049: 1035, 3094: 3073}
# Hamlib 4.6 (Debian 13) has another transceiver, the Guohe Q900, under the number that is the FTX-1 from 4.7 on.
RENUMBERED = {1051: "FTX-1"}
# These answer the same way, so whichever is tried first seems to be found: the user has to tell which one it is.
FAMILY = {1020: "Yaesu FT-817", 1041: "Yaesu FT-818", 1022: "Yaesu FT-857", 1023: "Yaesu FT-897", 1043: "Yaesu FT-897D"}
FAMILY_SEARCH = 1041      # so one of them is enough: the others would only cost time
ICOM_ADDRESS = {3081: 0xA2, 3073: 0x94, 3085: 0xA4, 3070: 0x88, 3068: 0x7C, 3044: 0x60, 3071: 0x8C,
                3078: 0x98, 3094: 0xB6, 3063: 0x7A, 3067: 0x80, 3061: 0x76, 3088: 0x70}                        # default CI-V

# More transceivers that the user can choose himself, see by_hand(): their CI-V address. Only those that Hamlib can key and ask whether they
# still transmit, so no IC-706, IC-718 or IC-756PRO. Without the address we could not tell them to stop transmitting, see _let_go(). From Hamlib 4.7.2; a user may have changed it in the menu.
MORE_CIV = {3023: 0x56, 3046: 0x66, 3055: 0x68, 3056: 0x6A, 3060: 0x70, 3062: 0x74, 3075: 0x8E,
            3090: 0xAC, 3092: 0xB2, 3076: 0x70, 3087: 0xA4, 3089: 0x70, 3091: 0xA4}
ICOM_ADDRESS.update(MORE_CIV)
NO_PTT_ANSWER = {2006, 2008, 2024, 2025, 2039}            # TS-711, 811, 680, 140 and 990: Hamlib cannot ask whether they transmit
USUAL_SPEEDS = (38400, 9600, 19200, 4800, 115200, 57600)
STOP_BITS = {}             # model -> '1' or '2', for those of by_hand()

# The Xiegu G90 speaks the CI-V of Icom, but has no USB of its own. It listens to more than one address: 0x70 according to its
# manual, 0x88 (that of an IC-7100) according to others. Hamlib uses another one per version, so we always tell it which.
G90 = 3088
G90_OTHER_ADDRESS = 0x88
G90_ID = "0090"            # its answer to 1D 19, from firmware 1.80

# Amateur bands (Hz), the widest limits of the three ITU regions. Outside these RigReady never keys a transceiver.
BANDS = [(1800000, 2000000), (3500000, 4000000), (5250000, 5450000), (7000000, 7300000), (10100000, 10150000),
         (14000000, 14350000), (18068000, 18168000), (21000000, 21450000), (24890000, 24990000), (28000000, 29700000),
         (50000000, 54000000), (70000000, 70500000), (144000000, 148000000), (420000000, 450000000),
         (1240000000, 1300000000)]


def in_band(hz):
    return any(low <= (hz or 0) <= high for low, high in BANDS)


def learn(model, brand, name, yaesu_ids=(), civ=0, speeds=()):
    """Add a transceiver that is not in the tables above, for example from a list on a server, so that search() finds it. What is
    known already stays. Returns whether it was new. yaesu_ids: its answers to ID; (four digits). civ: the address of an Icom."""
    if civ:
        ICOM_ADDRESS[model] = civ
    for number in yaesu_ids:
        YAESU_ID.setdefault(number, (model, f"{brand} {name}".strip()))
    if model in MODEL_NAME or (brand == "Icom" and not civ):         # without its address we cannot ask an Icom anything
        return False
    MODEL_NAME[model] = f"{brand} {name}".strip()
    if yaesu_ids:                                          # answers to ID; so the search for a Yaesu finds it
        YAESU_NEWCAT.add(model)
    SPEEDS[model] = [] if yaesu_ids else list(dict.fromkeys([*speeds, *DEFAULT_SPEEDS.get(brand, [38400, 9600, 4800, 19200])]))
    BY_NAME.append((model, brand, name, SPEEDS[model]))
    return True


# ---------------------------------------------------------------------------
# Hamlib
# ---------------------------------------------------------------------------

_HAMLIB = {}


def hamlib_version():
    """'4.5.5' from rigctl --version; '' if Hamlib is missing."""
    if "version" not in _HAMLIB:
        try:
            m = re.search(r"Hamlib\s+(\d+(?:\.\d+){0,2})", system.run([RIGCTL, "--version"]).stdout or "")
            _HAMLIB["version"] = m.group(1) if m else ""
        except (OSError, subprocess.SubprocessError):
            return ""
    return _HAMLIB["version"]


def hamlib_knows(model):
    """Does the installed Hamlib know this model? If in doubt (rigctl -l gave nothing): yes."""
    if "models" not in _HAMLIB:
        try:
            out = system.run([RIGCTL, "-l"]).stdout or ""
            _HAMLIB["models"] = {int(m) for m, line in re.findall(r"^\s*(\d{1,6})\s(.*)", out, re.M) if RENUMBERED.get(int(m), "") in line}
        except (OSError, subprocess.SubprocessError):
            return True
    return not _HAMLIB["models"] or int(model) in _HAMLIB["models"]


def hamlib_model(model):
    """The model rigctl really gets: model itself, or its SUBSTITUTE if this Hamlib does not know it."""
    return SUBSTITUTE[model] if model in SUBSTITUTE and not hamlib_knows(model) else model


def _conf(model, handshake="", timeout=500, retry=0):
    base = f"timeout={timeout},retry={retry},"
    if handshake == "none":
        return base + CONF_NO_HANDSHAKE + ",dtr_state=OFF"
    if handshake == "off":
        return base + "serial_handshake=None,rts_state=OFF,dtr_state=OFF"
    return base + ("dtr_state=OFF" if model in HANDSHAKE_HW else "rts_state=OFF,dtr_state=OFF")


# Cables that only key the transceiver, and the line on their port that does it. An AIOC keys while DTR is on and RTS is off. With
# -P DTR, Hamlib turns RTS off before it turns DTR on, so that is right; with -P RTS an AIOC never transmits.
NO_CAT = {"digirig": "RTS", "aioc": "DTR"}


def no_cat(rig):
    """A transceiver that we cannot ask anything: only keyed, by a line on the port of its cable (DigiRig, AIOC)."""
    return rig.get("ptt") in NO_CAT.values()


def rts_keys(rig):
    """A transceiver with CAT on an interface where RTS on the same port transmits, or may do so. Programs must keep RTS off there."""
    return not no_cat(rig) and (rig.get("kind") in ("digirig", "virtual") or rig.get("handshake") == "off")


# A rig with 'via' is controlled by another program, and we ask that one (see rig_via.py): Hamlib's drivers for flrig and for rigctld
VIA = {"flrig": 4, "cat4om": 2}


def _device(port):
    """Windows: COM10 and up need a prefix."""
    return "\\\\.\\" + port if re.fullmatch(r"COM\d{2,}", port) else port


def rigctl_cmd(rig, *commands, timeout=500, retry=0):
    """The rigctl command line for a rig {model, port, baud, handshake} plus rigctl commands. Without CAT, Hamlib's own dummy
    transceiver does nothing with the commands, except that T switches RTS or DTR and t reads it back.
    With ptt_port, T switches RTS on that port instead of sending a command; t still asks the transceiver itself."""
    port, keys = _device(rig["port"]), []
    if rig.get("ptt_port") and "T" in commands:            # only open the port that transmits if we are going to transmit
        keys = ["-p", _device(rig["ptt_port"]), "-P", "RTS"]
    if rig.get("via"):
        return [RIGCTL, "-m", str(VIA[rig["via"]]), "-r", rig["port"], *commands]
    if no_cat(rig):
        return [RIGCTL, "-m", "1", "-p", port, "-P", rig["ptt"], *commands]
    known = hamlib_model(rig["model"])                    # an Icom with a substitute still listens to its own address
    address = ["-c", f"0x{civ(rig):02X}"] if rig["model"] == G90 or rig["model"] in MORE_CIV or known != rig["model"] and civ(rig) else []
    return [RIGCTL, "-m", str(known), "-r", port, "-s", str(rig["baud"]),
            "-C", _conf(known, rig.get("handshake", ""), timeout, retry), *address, *keys, *commands]


def civ(rig):
    """The CI-V address of this transceiver, or 0 if it has none."""
    return rig.get("civ") or ICOM_ADDRESS.get(rig["model"], 0)


def last_line(text):
    """The last sensible line of what rigctl reports, e.g. 'rig_open: error = Communication timed out'."""
    lines = [x.strip() for x in (text or "").splitlines() if x.strip()]
    return lines[-1][:200] if lines else ""


# ---------------------------------------------------------------------------
# Searching
# ---------------------------------------------------------------------------

def candidates(port_name, kind=""):
    """Models to try on a USB port, based on its name and (if known) the kind of connection."""
    n = port_name.lower()
    if kind in ("digirig", "aioc", "ptt", "other") or ("cp2105" in n and "if01" in n):
        # AIOC: PTT only. Every attempt would key the handheld: Hamlib turns RTS off a moment before DTR.
        return []          # DigiRig: PTT only. CP2105 port B: the PTT port (RTS = transmit), never open. Other: no radio.
    if kind == "com":       # inside the computer: no Icom on USB, and first the Yaesu and Kenwood that have an RS-232 plug
        return [YAESU_SEARCH, FAMILY_SEARCH, 1001, 2014, 2034, 2035, 2007, 3070, 3068, 3044, 3071, G90]
    for m, _, model, _ in BY_NAME + MODELS:
        if model.lower() in n or model.lower().replace("-", "") in n:
            return [YAESU_SEARCH if m in YAESU_NEWCAT else m]
    if "cp2105" in n:            # FT-991A / FTDX3000 / FTX-1 (Enhanced COM) or a Yaesu SCU-17 (FT-817/818/857/897)
        return [YAESU_SEARCH, FAMILY_SEARCH]
    if "silicon_labs" in n or "cp210" in n:               # Icom with built-in USB
        return [3081, 3073, 3085, 3070, 3068, 3044]
    return list(dict.fromkeys(YAESU_SEARCH if m in YAESU_NEWCAT else FAMILY_SEARCH if m in FAMILY else m for m, *_ in MODELS))


def _g90_ask(rig, question, data_bytes, timeout=4):
    """The data in the answer of a G90 to a CI-V question (hex), as hex; "" if it does not know the question. This goes around
    Hamlib's own functions: version 4.5 cannot see the data mode U-D of a G90, and rejects its mode with older firmware."""
    frame = bytes([0xFE, 0xFE, civ(rig), 0xE0]) + bytes.fromhex(question) + b"\xFD"
    n = 4 + len(question) // 2 + data_bytes + 1
    r = system.run(rigctl_cmd(rig, "W", "".join(f"\\0x{x:02X}" for x in frame), str(n)), timeout=timeout, errors="replace")
    answer = bytes(int(x, 16) for x in re.findall(r"\\0x([0-9A-Fa-f]{2})", r.stdout)).hex()
    start = f"fefee0{civ(rig):02x}{question.lower()}"
    return answer[len(start):-2] if answer.startswith(start) and answer.endswith("fd") and len(answer) == 2 * n else ""


def _g90_mode(rig):
    """Hamlib's name of the mode of a G90. Before firmware 1.80 it only tells USB, also if it is on U-D."""
    data = _g90_ask(rig, "2600", 3)
    mode, digital = (data[:2], data[2:4] != "00") if data else (_g90_ask(rig, "04", 2)[:2], False)
    if digital and mode in ("00", "01"):
        return {"00": "PKTLSB", "01": "PKTUSB"}[mode]
    return {"00": "LSB", "01": "USB", "02": "AM", "03": "CW", "05": "FM", "07": "CWR"}.get(mode, "")


def probe(model, port, baud, handshake="", timeout=4, address=0):
    """One attempt. Returns {model, port, baud, handshake, hz, name, result, detail}: hz None = not found.
    result: 'found', 'no_answer', 'stuck', 'error', 'bad_answer' or 'no_hamlib'; detail: what rigctl said (for the log).
    unidentified True: a Yaesu whose ID we do not know, so model is only the one it was looked for with."""
    out = {"model": model, "port": port, "baud": baud, "handshake": handshake, "hz": None,
           "name": MODEL_NAME.get(model, str(model)), "result": "", "detail": "", **({"civ": address} if address else {})}
    cmd = rigctl_cmd(out, "f", *(["_"] if model in YAESU_NEWCAT else []))   # _ : newcat answers with ID0670
    try:
        r = system.run(cmd, timeout=timeout, errors="replace")
    except OSError as error:
        return dict(out, result="no_hamlib", detail=f"{RIGCTL}: {error}")
    except system.Stuck as error:
        STUCK[port] = error.process
        return dict(out, result="stuck", detail=f"timeout {timeout} s, and rigctl cannot be stopped")
    except subprocess.TimeoutExpired:
        return dict(out, result="no_answer", detail=f"timeout {timeout} s")
    if r.returncode != 0:
        return dict(out, result="error", detail=last_line(r.stderr) or last_line(r.stdout))
    lines = r.stdout.strip().splitlines()
    try:
        hz = int(float(lines[0]))
    except (ValueError, IndexError):
        return dict(out, result="bad_answer", detail=last_line(r.stdout))
    if not 1000000 <= hz <= 10000000000:
        return dict(out, result="bad_answer", detail=f"{hz} Hz")
    if model == G90:
        try:
            number = _g90_ask(out, "1D19", 2)
        except (OSError, subprocess.SubprocessError):
            number = ""
        if number != G90_ID and address == G90_OTHER_ADDRESS:          # could be an IC-7100
            return dict(out, result="bad_answer", detail=f"no G90: {number or 'no ID'}")
        out["detail"] = f"Xiegu ID {number}" if number else "no Xiegu ID (firmware before 1.80?)"
    out.update(hz=hz, result="found")
    m = re.search(r"ID(\d{4})", " ".join(lines[1:]))
    if m and model in YAESU_NEWCAT:
        out["detail"] = "ID" + m.group(1)
        real, name = YAESU_ID.get(m.group(1), (model, f"Yaesu ({m.group(0)})"))
        if handshake and hamlib_model(real) not in HANDSHAKE_HW:
            out["handshake"] = ""                         # e.g. FTX-1: Hamlib opens that one without handshake anyway
        out.update(model=real, name=name)
    if model in YAESU_NEWCAT and not (m and m.group(1) in YAESU_ID):
        out["unidentified"] = True                        # rig_menus asks it nothing: see check()
    return out


STUCK = {}                 # port -> the rigctl that hangs on it


def _stuck(port):
    """Does a rigctl of an earlier attempt still hang on this port? Then trying again only makes one more."""
    if port in STUCK and STUCK[port].poll() is not None:
        del STUCK[port]
    return port in STUCK


def _same_rig(port1, port2):
    """Two ports of the same transceiver (port A and B of an IC-9700 or IC-705), judged by their name."""
    def core(p):
        return re.sub(r"(_[AB])?-if0\d.*$", "", usb.name(p))
    return port1 != port2 and core(port1) == core(port2) and "-if0" in usb.name(port1)


def _rounds(models, known):
    """[(model, baud, handshake, CI-V address)] to try, in order. As usual first; models with RTS/CTS handshake then once more
    without. The latter only on a port that is recognised as Yaesu/Icom: on an unknown serial device it only costs time.

    An SCU-17 looks like an FT-991A, and every silent attempt takes 4 s. So the usual speed of the FT-817 family comes before the
    attempts without handshake, which are rarely needed; of those, the two usual speeds come before the rest."""
    usual = [[(m, b, "", a) for b in SPEEDS[m] for a in ((ICOM_ADDRESS[G90], G90_OTHER_ADDRESS) if m == G90 else (0,))] for m in models]
    without = [(m, b, "none", 0) for m in models if m in HANDSHAKE_HW and known for b in SPEEDS[m]]
    first, others = usual[0] if usual else [], [x for more in usual[1:] for x in more]
    if not without:
        return first + others
    return first + others[:1] + without[:2] + others[1:] + without[2:]


def search(ports, loose=(), preferred=None, attempts=None, progress=None, max_seconds=SEARCH_SECONDS, together=()):
    """Look for transceivers on ports [(port, kind)]. Returns (found, events).

    found:     [result of probe()], at most one per port
    events:    [{"code": "port_busy", "port", "programs"} or {"code": "port_stuck", "port"} or {"code": "time_up"} or {"code": "no_hamlib"}]
    loose:     ports without a sound card and without a recognised transceiver: tried last, and skipped if a
               transceiver was found already
    preferred: function(usb id) -> [(model, baud, handshake)] to try first (settings that worked for other users)
    attempts:  list that receives every attempt, for the log
    progress:  function(port, model name, baud), called before each attempt; True = stop if a transceiver was found
    together:  [[port, ...]]: ports on one hub, so of one transceiver or interface

    Ports that are recognised as Yaesu or Icom come first: a silent unknown device takes up all the time. They take turns,
    because an interface without a transceiver (SCU-17) has the same USB chip as an FT-991A, and only its silence tells.
    On ports that do not tell what they are, a G90 is asked for first: that takes a few seconds, and all the others together
    can take up all the time. An interface with two ports (DE-19) would otherwise never get to its second one."""
    found, events, begin = [], [], time.time()
    attempts = [] if attempts is None else attempts
    loose, closed = set(loose), set()

    def skip(port, why, **more):
        attempts.append({"port": port, "model": 0, "baud": 0, "hz": None, "result": why, "detail": "", "seconds": 0,
                         **more})

    def useless(port, kind):
        """Not needed any more, because of what was found on another port?"""
        if port in closed or kind == "serial" and any(f["port"] in t and port in t for t in together for f in found):
            return True
        if kind == "icom" and any(_same_rig(port, f["port"]) for f in found):
            return True        # IC-705/IC-9700: CAT found on port A already
        if port in loose and found:
            closed.add(port)
            skip(port, "skipped_loose")
            return True
        return False

    def settings(port, kind, only_g90):
        """What to try on this port, in order; [] if it must be left alone."""
        models = candidates(usb.name(port), kind)
        if not models:
            skip(port, "skipped_no_cat", detail=kind)
            return []
        if _stuck(port):
            closed.add(port)
            skip(port, "stuck")
            events.append({"code": "port_stuck", "port": port})
            return []
        busy = system.port_busy(port)
        if busy is not None:
            closed.add(port)
            skip(port, "busy", detail=", ".join(busy))
            events.append({"code": "port_busy", "port": port, "programs": busy})
            return []
        rounds = _rounds([G90] if only_g90 else [m for m in models if m != G90 or kind != "serial" or len(models) == 1],
                         kind in ("yaesu", "icom") or len(models) == 1)
        # If the port tells which transceiver it is, only settings for that one; otherwise also for models outside our list
        first = [(*x, 0) for x in (preferred(usb.usb_id(port)) if preferred and not only_g90 else [])
                 if (x[0] in models or (x[0] in MODEL_NAME and len(models) > 1)) and x[0] != G90]
        return first + [x for x in rounds if x not in first]

    def in_turn(stage):
        """(port, model, baud, handshake, address) for the ports of a stage, one attempt on each port in turn. The ports of one
        transceiver (IC-9700) go one after the other: usually the first answers, and then the second stays closed."""
        queues = []
        for port, kind, only_g90 in stage:
            same = next((q for q in queues if any(_same_rig(port, p) for p, *_ in q)), None)
            if same:
                same.append([port, kind, only_g90, None])
            else:
                queues.append([[port, kind, only_g90, None]])
        while queues:
            for q in list(queues):
                while q:
                    port, kind, only_g90, todo = q[0]
                    if not useless(port, kind):
                        if todo is None:
                            todo = q[0][3] = settings(port, kind, only_g90)
                        if todo:
                            yield (port, *todo.pop(0))
                            break
                    q.pop(0)
                if not q:
                    queues.remove(q)

    stages = []
    for late in (False, True):
        some = [(p, k) for p, k in ports if (p in loose) == late]
        # IC-9700, IC-705: CAT is on port A. Windows may number port B first, and that one stays silent.
        some.sort(key=lambda x: x[1] == "icom" and usb.port_letter(usb.name(x[0])) == "B")
        known = [(p, k, False) for p, k in some if k in ("yaesu", "icom")]
        rest = [(p, k, False) for p, k in some if k not in ("yaesu", "icom")]
        stages += [known, [(p, k, True) for p, k, _ in rest if k == "serial" and len(candidates(usb.name(p), k)) > 1], rest]
    for port, model, baud, handshake, address in (x for stage in stages for x in in_turn(stage)):
        if time.time() - begin > max_seconds:
            events.append({"code": "time_up"})
            return found, events
        if progress and progress(port, "Yaesu" if model == YAESU_SEARCH else MODEL_NAME[model], baud) and found:
            return found, events
        t = time.time()
        result = probe(model, port, baud, handshake, address=address)
        attempts.append(dict(result, seconds=round(time.time() - t, 1)))
        if result["result"] == "no_hamlib":
            events.append({"code": "no_hamlib"})
            return found, events
        if result["result"] == "stuck":
            closed.add(port)
            events.append({"code": "port_stuck", "port": port})
        elif result["hz"]:
            found.append(result)
            closed.add(port)
        elif re.search(r"denied|permission|busy", result["detail"], re.I):
            busy = system.port_busy(port)                 # opened by another program while searching
            if busy is None and re.search(r"resource busy", result["detail"], re.I):
                busy = []                                 # Linux: by a program of another user, so we cannot see which
            if busy is not None:
                closed.add(port)
                events.append({"code": "port_busy", "port": port, "programs": busy})
            elif re.search(r"permission", result["detail"], re.I) and not usb.WINDOWS:
                closed.add(port)
                events.append({"code": "no_permission", "port": port})         # Linux: not in the group dialout
    return found, events


def find(preferred=None, attempts=None, progress=None):
    """Everything at once: look at USB, search via CAT and combine. Returns {rigs, groups, events}.
    virtual: ports of other programs that were not searched, see find_on_virtual().
    A rig: the result of probe() plus {card, guessed, kind, unsure}; unsure: one of FAMILY, ask which. groups: the USB groups, also those without CAT answer;
    for a transceiver on a separate cable also the sound cards inside the computer (kind 'builtin')."""
    groups = usb.inventory()
    ports = [p for g in groups for p in g["ports"]]
    loose = [p for g in groups if g["kind"] in ("serial", "com") and not g["card"] for p, _ in g["ports"]]
    found, events = search(ports, loose, preferred, attempts, progress, together=[[p for p, _ in g["ports"]] for g in groups])
    if any(f["port"] in [p for p, _ in g["ports"]] and not g["card"] for f in found for g in groups):
        groups += usb.builtin_groups()                    # last, so that a USB sound card is the first guess
    return {"rigs": [_with_sound(f, groups) for f in found], "groups": groups, "events": events,
            "virtual": usb.virtual_ports()}


def loose_cards(groups):
    """The sound cards that do not hang together with any port: on USB, and on Linux also those inside the computer."""
    return [g["card"] for g in groups if g["card"] and not g["ports"]]


def _with_sound(f, groups):
    """The rig for a result of probe(). With a separate CAT cable nothing tells which sound card belongs to it: then the first
    of the loose ones, marked as guessed; the user can choose another."""
    g = next(g for g in groups if f["port"] in [p for p, _ in g["ports"]])
    guess = "" if g["card"] else next(iter(loose_cards(groups)), "")
    return dict(f, card=g["card"] or guess, guessed=g["guessed"] or bool(guess), kind=g["kind"], unsure=f["model"] in FAMILY)


# What can be asked on a port where RTS may key the transceiver. Not the models in HANDSHAKE_HW: those keep RTS on.
ON_REQUEST = (G90, FAMILY_SEARCH)


def _look(result, group, port, model, silent, attempts, progress, rounds=None):
    """Look for one model on one port, because the user says that it is there. Adds the rig to the result and returns it, or returns
    None and adds an event; silent: its code if nothing answered."""
    busy = system.port_busy(port)
    if busy is not None:
        result["events"].append({"code": "port_busy", "port": port, "programs": busy})
        return None
    code = silent
    for model, baud, handshake, address in rounds or _rounds([model], True):
        if _stuck(port):
            code = "port_stuck"
            break
        if progress:
            progress(port, "Yaesu" if model in FAMILY else MODEL_NAME[model], baud)
        t = time.time()
        f = probe(model, port, baud, handshake, address=address)
        attempts.append(dict(f, seconds=round(time.time() - t, 1)))
        if f["result"] == "no_hamlib":
            code = "no_hamlib"
            break
        if f["hz"]:
            if group not in result["groups"]:
                result["groups"].append(group)
            result["rigs"].append(_with_sound(f, result["groups"]))
            return result["rigs"][-1]
    result["events"].append({"code": code, "port": port})
    return None


def find_on_virtual(result, port, attempts=None, progress=None):
    """Look for an FT-817, 818, 857 or 897 on a virtual port in the result of find(). Only on the port that the user chose: another one
    may be the PTT line of the same interface. Returns the rig or None."""
    result["events"] = []
    if port not in result.get("virtual", []) or port in [r["port"] for r in result["rigs"]]:
        return None
    group = {"hub": "", "card": "", "card_text": "", "guessed": False, "ports": [(port, "virtual")], "kind": "virtual", "name": ""}
    return _look(result, group, port, FAMILY_SEARCH, "virtual_silent", [] if attempts is None else attempts, progress)


def find_on_digirig(result, attempts=None, progress=None, model=G90):
    """Look for a transceiver of ON_REQUEST on the DigiRigs in the result of find(), and add it there. Only if the user says that it is
    there: opening the port may switch RTS on for a moment, and that is how a DigiRig keys a transceiver. Returns the rig or None."""
    if model not in ON_REQUEST:
        return None
    attempts = [] if attempts is None else attempts
    result["events"] = []
    for g in result["groups"]:
        for port in [p for p, k in g["ports"] if k == "digirig" and p not in [r["port"] for r in result["rigs"]]]:
            rig = _look(result, g, port, model, "digirig_silent" if model == G90 else "digirig_silent_yaesu", attempts, progress)
            if rig:
                return rig
    return None


def by_hand():
    """{name: Hamlib model} of what the user can choose if the search finds nothing: everything in the tables above, and what this Hamlib
    knows more of Kenwood, Elecraft, Icom and Xiegu. Not the brands or older Yaesus that we cannot tell to stop transmitting, see
    _let_go(), and not those without HF: handhelds, receivers and mobile FM."""
    names = {**{name: m for m, name in MODEL_NAME.items()}, **{name: m for m, name in YAESU_ID.values()}}
    try:
        out = system.run([RIGCTL, "-l"]).stdout or ""
    except (OSError, subprocess.SubprocessError):
        out = ""
    for number, brand, name in re.findall(r"^ *(\d+) +(Kenwood|Elecraft|Icom|Xiegu) +(\S+(?: \S+)*?) {2,}", out, re.M):
        model = int(number)
        if model not in {*MODEL_NAME, *NO_PTT_ANSWER} and (model in MORE_CIV or brand in ("Kenwood", "Elecraft") and re.match(r"TS-|KX?\d", name)):
            names[f"{brand} {name}"] = model
    return names


def _abilities(model):
    """What Hamlib can do with this model: {speeds, hardware, stop, usable, data}, or None. Does not open a port."""
    try:
        out = system.run([RIGCTL, "-m", str(model), "--dump-caps"], timeout=10, errors="replace").stdout or ""
    except (OSError, subprocess.SubprocessError):
        return None
    serial = re.search(r"^Serial speed: (\d+)\.\.(\d+) bauds?, \d\w(\d)(.*)", out, re.M)
    if not serial:
        return None
    low, high, stop, handshake = serial.groups()
    can = all(re.search(rf"^Can {what}:\s*Y", out, re.M) for what in ("get Frequency", "set PTT", "get PTT"))
    modes = re.search(r"^Mode list: (.*)", out, re.M)
    return {"speeds": [s for s in USUAL_SPEEDS if int(low) <= s <= int(high)], "hardware": "CTS/RTS" in handshake, "stop": stop, "usable": can,
            "data": bool(modes) and "PKTUSB" in modes.group(1).split()}


def ports_by_hand(result):
    """[(port, kind)] to choose from, for a transceiver that the search did not find. Not those that only transmit: of an AIOC, and
    port B of a CP2105. On a DigiRig and on a virtual port RTS can transmit as well, but there it stays off."""
    found = [r["port"] for r in result["rigs"]]
    ports = [(p, k) for g in result["groups"] for p, k in g["ports"] if k not in ("aioc", "ptt")] + [(p, "virtual") for p in result.get("virtual", [])]
    return [(p, k) for p, k in dict(ports).items() if p not in found]


def find_by_hand(result, name, port, attempts=None, progress=None):
    """Look for the transceiver that the user chose, only on the port that the user chose. Returns the rig or None."""
    result["events"] = []
    model, kind = by_hand().get(name), dict(ports_by_hand(result)).get(port)
    if not model or not kind:
        return None
    if model not in MODEL_NAME:
        can = _abilities(model)
        if not can or not can["usable"] or not can["speeds"]:
            result["events"].append({"code": "by_hand_cannot", "port": port})
            return None
        MODEL_NAME[model], SPEEDS[model], STOP_BITS[model] = name, can["speeds"], can["stop"]
        if can["hardware"]:
            HANDSHAKE_HW.add(model)
        MORE[model] = can["data"]
    ask = YAESU_SEARCH if model in YAESU_NEWCAT else model
    rounds = _rounds([ask], True)
    if kind in ("digirig", "virtual", "other"):            # RTS must stay off there, so no handshake
        rounds = [(m, baud, "off" if m in HANDSHAKE_HW else "", address) for m, baud, handshake, address in rounds if handshake != "none"]
    group = next((g for g in result["groups"] if port in [p for p, _ in g["ports"]]), None) or {
        "hub": "", "card": "", "card_text": "", "guessed": False, "ports": [(port, kind)], "kind": kind, "name": ""}
    rig = _look(result, group, port, ask, "by_hand_silent", [] if attempts is None else attempts, progress, rounds)
    if rig:
        rig.update(by_hand=True, unsure=False)             # an FT-817, 818, 857 or 897: the user has told already
        if model in MORE:
            rig.update(more=True, data=MORE[model])
    return rig


MORE = {}                  # model -> does it have a data mode, for the transceivers that are not in the tables above


def without_cat(result, name):
    """The rig for a transceiver without CAT that the user chose, on the first DigiRig or AIOC where the search found
    nothing that answers; None without one."""
    answered = [r["port"] for r in result["rigs"]]
    for g in result["groups"]:
        port, kind = next(((p, k) for p, k in g["ports"] if k in NO_CAT and p not in answered), ("", ""))
        if port:
            return {"model": 0, "name": name, "port": port, "baud": 0, "handshake": "", "hz": 0, "ptt": NO_CAT[kind],
                    "card": g["card"], "guessed": g["guessed"], "kind": kind}
    return None


# ---------------------------------------------------------------------------
# Status and keying
# ---------------------------------------------------------------------------

# Hamlib has two names for these modes, and rigctl gives the first in its list: FM-D from version 4.6 on, PKTFM before
# that. An IC-9700 on FM-D was refused because of it. The rest of the program only knows the PKT names.
SAME_MODE = {"FM-D": "PKTFM", "USB-D": "PKTUSB", "LSB-D": "PKTLSB", "AM-D": "PKTAM"}


def _family_byte(rig):
    """The byte with which an FT-817, 818, 857 or 897 itself tells its mode, or None."""
    r = system.run(rigctl_cmd(rig, "W", "\\0x00\\0x00\\0x00\\0x00\\0x03", "5"), timeout=6, errors="replace")
    answer = re.findall(r"\\0x([0-9A-Fa-f]{2})", r.stdout)
    return int(answer[4], 16) if len(answer) == 5 else None


def status(rig):
    """{hz, mode} of the transceiver, or {error: code, detail}. Error: 'port_busy' (with programs) or 'no_answer'.
    mode '': Hamlib does not know it. It leaves that line empty; the 0 after it is the width, not the mode.
    pkt_9600 True: on PKT with PKT RATE on 9600. An FT-817, 818, 857 or 897 then says FC instead of 0C, which no version of
    Hamlib knows (flrig does, and calls it packet 9600)."""
    busy = None if rig.get("via") else system.port_busy(rig["port"])
    if busy is not None:
        return {"error": "port_busy", "programs": busy, "detail": ""}
    try:
        g90 = rig["model"] == G90 and not rig.get("via")
        r = system.run(rigctl_cmd(rig, "f", *([] if g90 else ["m"])), timeout=6, errors="replace")
        lines = [x.strip() for x in r.stdout.splitlines()]
        if g90 and r.returncode == 0:
            lines = [*lines[:1], *filter(None, [_g90_mode(rig)])]
        if r.returncode == 0:
            hz, mode = int(float(lines[0])), SAME_MODE.get(lines[1], lines[1])
            if not mode and rig["model"] in FAMILY and not rig.get("via") and _family_byte(rig) == 0xFC:
                return {"hz": hz, "mode": "PKTFM", "pkt_9600": True}
            return {"hz": hz, "mode": mode}
        return {"error": "no_answer", "detail": last_line(r.stderr)}
    except (OSError, subprocess.SubprocessError, ValueError, IndexError) as error:
        return {"error": "no_answer", "detail": str(error)}


RAW = 1018                                   # Yaesu FRG-9600, see _let_go()
# Transceivers of which we also read the meters while they transmit. Only these: with others it is not known how long an answer takes.
METERS = {1035, 1037, 3073, 3081}            # FT-991/991A, FTDX3000, IC-7300, IC-9700


def _answers(out, meters):
    """(meters, [PTT during, PTT after]) from what rigctl prints in key(). meters: {alc, power, set}, 0 to 1, None = no answer. power: the
    power meter while transmitting; set: the power the user chose.

    By place, not by looks: Hamlib 4.7 prints a level of 0 or 1 as '0' or '1', just like PTT."""
    found = re.findall(r"^(?:(get)_\w+: error|(-?\d+(?:\.\d+)?(?:e[-+]\d+)?)\r?$)", out, re.M)
    found = [None if error else number for error, number in found]
    if not meters:
        return {}, [x for x in found if x in ("0", "1")]
    level = [None if x is None else round(float(x), 3) for x in (found + [None] * 5)[:5]]
    return {"meters": {"alc": level[0], "power": level[1], "set": level[4]}}, found[2:4]


def _let_go(rig):
    """Tell the transceiver to stop transmitting without waiting for any answer. If a Yaesu does not answer, Hamlib keeps asking whether
    it is on when it opens the port, and T 0 is never sent. The driver of the FRG-9600 opens the port without a word, so it only passes
    on these bytes (tried with Hamlib 4.5.5 and 4.7.2)."""
    name, model, handshake = MODEL_NAME.get(rig["model"], ""), rig["model"], rig.get("handshake", "")
    if rig.get("via") or no_cat(rig) or model in FAMILY or model == 1001:    # these are opened without questions anyway
        return
    data = bytes([0xFE, 0xFE, civ(rig), 0xE0, 0x1C, 0, 0, 0xFD]) if civ(rig) else b";RX;" if name.startswith(("Kenwood", "Elecraft")) else b";TX0;"
    plain = dict(rig, model=RAW, handshake=handshake if handshake == "off" else "none" if hamlib_model(model) in HANDSHAKE_HW else "")
    try:
        system.run(rigctl_cmd(plain, "W", "".join(f"\\0x{x:02X}" for x in data), "0"), timeout=4, errors="replace")
    except (OSError, subprocess.SubprocessError) as error:
        print(f"stop transmitting: {error}", flush=True)


def still_on(rig):
    """Does the transceiver say it transmits, after the sound stopped? For an interface that keys on sound: nothing is sent to the transceiver
    but the question. It may hold on for a moment, so we ask up to three times. None: it does not tell."""
    for _ in range(3):
        time.sleep(1)
        try:
            r = system.run(rigctl_cmd(rig, "t"), timeout=6, errors="replace")
        except (OSError, subprocess.SubprocessError):
            return None
        ptt = re.findall(r"^[0-3]$", r.stdout, re.M)       # 2 and 3: keyed at another connector
        if ptt in ([], ["0"]):
            return False if ptt else None
    return True


def key(rig, seconds=2, quiet=None):
    """Transmit for a few seconds. Returns {ok, off, detail}: ok = the transceiver accepted the command,
    off = we know for sure that it stopped transmitting. With a transceiver in METERS also meters, see _answers().
    lost True: the control stopped answering halfway.

    quiet() is called as soon as something went wrong, before trying again: it must stop the sound. An interface such as a SignaLink
    transmits as long as there is sound, and radio waves on the cable may be the very reason that the transceiver does not answer.

    All commands go to rigctl at once, including the pause and PTT off. So it also stops transmitting if the caller
    crashes or is closed halfway. If it is not certain that PTT is off, it is switched off again, up to three times.
    The pause before the last t is needed: Hamlib remembers PTT for half a second and would repeat its own command.

    With 'via', ok and off are what the other program says: flrig even says so if the transceiver does not answer it any more.

    An FT-817, 818, 857 or 897 tells only a moment later that it transmits. Without retry Hamlib calls that an error and opens the
    port again, which takes 2.5 seconds, twice: the transceiver transmits too long and the question comes late."""
    ok, off, detail, more = False, False, "", {}
    slow = rig["model"] in FAMILY and not rig.get("via")
    retry = 3 if slow else 0
    meters = rig["model"] in METERS and not no_cat(rig) and not rig.get("via")
    # Halfway, because the meters need a moment. An error there does not stop rigctl: it goes on to PTT off.
    first = int(seconds) - int(seconds) // 2 if meters else int(seconds)
    during = ["l", "ALC", "l", "RFPOWER_METER", "pause", str(int(seconds) - first)] if meters else []
    try:
        r = system.run(rigctl_cmd(rig, "T", "1", "pause", str(first), *during, "t", "T", "0", "pause", "1", "t",
                                  *(["l", "RFPOWER"] if meters else []), retry=retry),
                       timeout=seconds + (20 if slow else 11), errors="replace")
        more, ptt = _answers(r.stdout, meters)              # rigctl gives exit code 0 even if a command failed
        ok, off = ptt[:1] == ["1"], len(ptt) == 2 and ptt[1] == "0"
        detail = last_line(r.stderr)
    except (OSError, subprocess.SubprocessError) as error:
        detail = str(error)
        if isinstance(error, subprocess.TimeoutExpired):
            more = {"lost": True}
    if not off:
        if quiet:
            quiet()
    for _ in range(3):
        if off:
            break
        _let_go(rig)
        try:
            r = system.run(rigctl_cmd(rig, "T", "0", "pause", "1", "t", retry=retry), timeout=12 if slow else 7, errors="replace")
            off = re.findall(r"^[01]$", r.stdout, re.M) == ["0"]
        except (OSError, subprocess.SubprocessError) as error:
            detail = detail or str(error)
    return {"ok": ok, "off": off, "detail": detail, **more}
