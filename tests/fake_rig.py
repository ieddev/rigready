"""
A simulated transceiver on a pty, for tests with the real rigctl of Hamlib.

    python3 tests/fake_rig.py ft991a | ftdx3000 | ftx1 | ft710 | ftdx101 | ft897 | ic7300 | ic7300mk2 | ic9700 | ic7610 | ic7000 | ts590 | g90  [usb]
    python3 tests/fake_rig.py ftdx1200                            stops answering while it transmits, but does listen
    python3 tests/fake_rig.py g90 old | other                      firmware before 1.80 | only listens to address 88

Prints the name of the pty on the first line. Every change of PTT and every menu that is read goes to stderr.
"""

import os
import pty
import select
import sys
import time
import tty

state = {"freq": 14074000, "ptt": 0, "mode": 1, "data": 1, "id": "0670", "since": 0, "byte": b"\x0a"}
ICOM = {
    "ic7300": (0x94, {"0067": "03", "0078": "00", "0065": "0128", "0060": "0128", "0074": "01"}),
    "ic7300mk2": (0xB6, {"0085": "02", "0096": "00", "0081": "0128", "0070": "0128"}),
    "ic9700": (0xA2, {"0116": "03", "0120": "04", "0113": "0128", "0106": "0100", "0129": "00"}),
    "ic7000": (0x70, {}),
    "ic7610": (0x98, {"0092": "01", "0095": "00", "0089": "0128", "0082": "0128", "0115": "01"}),      # as it leaves the factory
}
YAESU_MENU = {"032": "0", "062": "1", "070": "0", "072": "1", "073": "050"}
YAESU_KNOBS = {"SH0": "16", "NA0": "0", "NR0": "0", "BC0": "1", "BP00": "000", "CO00": "0001", "PR0": "0", "PR1": "0", "NB0": "0", "ML0": "001",
               "VX": "0", "GT0": "4", "PA0": "0", "RA0": "0"}
ICOM_KNOBS = {"03": "33", "1640": "00", "1641": "01", "1648": "00", "1622": "00", "1645": "01",
              "1642": "00", "1643": "01", "1644": "00", "1646": "00", "1612": "01", "1602": "00", "11": "00"}
FTX1_MENU = {"010411": "050", "010413": "3", "010414": "050", "010415": "1"}
FT710_MENU = {"010411": "050", "010414": "3", "010415": "050", "010417": "1"}
FT710_KNOBS = {"SH0": "000", "CO00": "0000", "BC0": "0", "ML0": "000", "RA0": "1"}      # WIDTH as it leaves the factory

FTDX101_MENU = {"010410": "0", "010411": "050", "010413": "1", "010414": "0", "010415": "050", "010416": "0"}      # as it leaves the factory
FTDX101_KNOBS = {"SH0": "000", "RF0": "A", "CO00": "0000", "BC0": "0", "ML0": "000"}


def log(text):
    print(text, file=sys.stderr, flush=True)


def yaesu(cmd):
    if cmd == "FA":
        return f"FA{state['freq']:09d};"
    if cmd == "ID":
        return f"ID{state['id']};"
    if cmd == "MD0":
        return "MD0C;"                                   # DATA-USB
    if cmd == "TX":
        return f"TX{state['ptt']};"
    if cmd in ("TX0", "TX1") and state["id"] == "0583":
        state["silent"] = cmd == "TX1"
    if cmd in ("TX0", "TX1"):
        state["ptt"] = int(cmd[2])
        log(f"PTT {state['ptt']}")
        return ""
    if cmd[:2] == "EX" and cmd[2:] in YAESU_MENU:
        log("menu " + cmd)
        return cmd + YAESU_MENU[cmd[2:]] + ";"
    if state["id"] == "0462" and cmd[:5] == "EX039":      # the same menu on an FTDX3000
        log("CAT TOT " + cmd[5:])
        return ""
    if state["id"] == "0670" and cmd[:5] == "EX032" and len(cmd) == 6:             # Hamlib itself changes CAT TOT when it opens an FT-991
        YAESU_MENU["032"] = cmd[5]
        log("CAT TOT " + cmd[5])
        return ""
    if cmd in ("RM4", "RM5", "PC") and state["id"] in ("0670", "0462"):
        log(f"{cmd} with PTT {state['ptt']}")
        return {"RM4": "RM4000;", "RM5": "RM5054;" if state["ptt"] else "RM5000;", "PC": "PC015;"}[cmd]        # as a real FT-991A
    if cmd in YAESU_KNOBS:
        return cmd + YAESU_KNOBS[cmd] + ";"
    if cmd[:2] in ("SH", "NA", "NR", "BC", "BP", "CO", "PR", "NB", "ML", "VX", "GT", "PA", "RA") and len(cmd) > 2:
        raise SystemExit("write to button: " + cmd)
    if cmd[:2] == "EX":
        raise SystemExit("write to menu: " + cmd)        # RigReady must never do that
    if state["id"] in ("0800", "0682") and cmd in ("IF", "FB", "ST"):   # without these Hamlib keeps asking, longer than a search waits
        return {"IF": f"IF001{state['freq']:09d}+000000C00000;", "FB": f"FB{state['freq']:09d};", "ST": "ST0;"}[cmd]
    return {"AI": "AI0;", "VS": "VS0;", "FT": "FT0;", "PS": "PS1;"}.get(
        cmd, "" if cmd in ("AI0",) else "?;")


def ft897(cmd):
    """Five bytes, the last one is the command. The FT-817, 818 and 857 answer the same."""
    if cmd[4] == 0x03:
        return bytes.fromhex(f"{state['freq'] // 10:08d}") + state["byte"]
    if cmd[4] == 0xE7:
        return b"\x00"
    if cmd[4] == 0xF7:
        transmits = state["ptt"] if time.time() - state["since"] > 0.05 else not state["ptt"]      # a real one follows a moment later
        return b"\x00" if transmits else b"\xff"
    if cmd[4] in (0x08, 0x88):
        if state["ptt"] != int(cmd[4] == 0x08):
            state.update(ptt=int(cmd[4] == 0x08), since=time.time())
        log(f"PTT {state['ptt']}")
        return b"\x00"
    if cmd[4] == 0xBB:
        return {0x64: b"\x00\x80", 0x65: b"\x80\x00", 0x78: b"\xa0\x00"}.get(cmd[1], b"\x00\x00")      # memory: DIG MODE is USER-U (817 and 897)
    log("command " + cmd.hex())
    return b"\x00"


def bcd(f):
    s = f"{f:010d}"
    return bytes(int(s[i - 2]) << 4 | int(s[i - 1]) for i in range(10, 0, -2))


def icom(cmd, data, menu):
    if cmd == 0x03 or cmd == 0x25 and len(data) == 1:
        return bytes([cmd]) + data + bcd(state["freq"])
    if cmd == 0x04:
        return bytes([4, state["mode"], 1])
    if cmd == 0x26 and len(data) == 1:
        return bytes([0x26, data[0], state["mode"], state["data"], 1])
    if cmd == 0x1A and data == b"\x06":
        return bytes([0x1A, 6, state["data"], 1])
    if cmd == 0x1A and data[:1] == b"\x05":
        if len(data) != 3:
            raise SystemExit("write to menu: " + data.hex())
        log("menu " + data[1:].hex())
        return bytes([0x1A]) + data + bytes.fromhex(menu[data[1:].hex()]) if data[1:].hex() in menu else b"\xfa"
    if cmd == 0x1A and data == b"\x03":
        return bytes([0x1A, 3]) + bytes.fromhex(ICOM_KNOBS["03"])
    if cmd == 0x0F and not data:
        return b"\x0f\x11"                                 # DUP-
    if cmd == 0x15 and data in (b"\x11", b"\x13") or cmd == 0x14 and data == b"\x0a":
        log(f"meter {data.hex()} with PTT {state['ptt']}")
        return bytes([cmd]) + data + (b"\x01\x28" if cmd == 0x14 or state["ptt"] else b"\x00\x00")
    if cmd == 0x16 and data[:1] == b"\x5a":               # satellite mode: Hamlib asks an IC-9700 when it opens it
        return b"\xfb"
    if cmd == 0x16 and data == b"\x59":                   # dual watch: Hamlib 4.6 and later asks an IC-9700
        return b"\x16\x59\x00"
    if cmd == 0x16:
        if len(data) != 1:
            raise SystemExit("write to button: " + data.hex())
        return bytes([0x16]) + data + bytes.fromhex(ICOM_KNOBS["16" + data.hex()])
    if cmd == 0x11:
        if data:
            raise SystemExit("write to attenuator: " + data.hex())
        return b"\x11" + bytes.fromhex(ICOM_KNOBS["11"])
    if cmd == 0x19:
        return bytes([0x19, 0, ADDRESS])
    if cmd == 0x1C and data == b"\x00":
        return bytes([0x1C, 0, state["ptt"]])
    if cmd == 0x1C and data[:1] == b"\x00":
        state["ptt"] = data[1]
        log(f"PTT {data[1]}")
    return b"\xfb"


def g90(cmd, data, old):
    """A Xiegu G90 as its manual (V4.34) describes it. It has no 1A at all, and firmware before 1.80 has no 1D, 25 and 26."""
    if cmd == 0x1C and data[:1] == b"\x00" and len(data) == 2:
        state["ptt"] = data[1]
        log(f"PTT {data[1]}")
        return b"\x1c\x00" + data[1:]                       # not FB, according to the source of Hamlib
    if cmd == 0x03 or cmd == 0x25 and data == b"\x00" and not old:
        return bytes([cmd]) + data + bcd(state["freq"])
    if cmd == 0x04:
        return bytes([4, state["mode"], 1])
    if cmd == 0x26 and data == b"\x00" and not old:
        return bytes([0x26, 0, state["mode"], state["data"], 1])
    if cmd == 0x19:
        return b"\x19\x00\x70"
    if cmd == 0x1C and data == b"\x00":
        return bytes([0x1C, 0, state["ptt"]])
    if cmd == 0x1D and not old:
        return b"\x1d\x19\x00\x90"
    if cmd in (0x05, 0x06, 0x25, 0x26) and len(data) > 1 or cmd in (0x14, 0x16) and len(data) > 1:
        raise SystemExit("write: " + bytes([cmd]).hex() + data.hex())
    return b"\xfa"


def kenwood(cmd):
    """A TS-590SG."""
    if cmd in ("RX", "TX", "TX0", "TX1"):
        state["ptt"] = int(cmd != "RX")
        log(f"PTT {state['ptt']}")
        return ""
    data = {"FA": f"{state['freq']:011d}", "FB": f"{state['freq']:011d}", "ID": "023", "MD": "2", "DA": "1", "AI": "0", "PS": "1", "FV": "1.04", "TY": "K00",
            "FR": "0", "FT": "0", "SL": "00", "SH": "00", "AG0": "100", "FW": "0000", "FL": "1", "TS": "0", "RD": "00000", "RU": "00000",
            "IF": f"{state['freq']:011d}     +000000 00{state['ptt']}2000000 "}
    return f"{cmd}{data[cmd]};" if cmd in data else "?;" if cmd not in ("AI0", "AI2") else ""


def main():
    global ADDRESS
    kind = sys.argv[1]
    if sys.argv[2:] == ["fm"]:                            # an Icom on FM-D on 2 m
        state.update(freq=144925000, mode=5)
    if sys.argv[2:] == ["usb"]:                           # USB instead of USB-D
        state["data"] = 0
    echo = kind == "ic9700"                               # one of the two has 'CI-V USB Echo Back' on
    master, slave = pty.openpty()
    tty.setraw(slave)
    print(os.ttyname(slave), flush=True)
    buf = b""
    if kind in ("ft991a", "ftdx3000", "ftx1", "ft710", "ftdx101", "ftdx1200"):
        state["id"] = {"ft991a": "0670", "ftdx3000": "0462", "ftx1": "0840", "ft710": "0800", "ftdx101": "0682", "ftdx1200": "0583"}[kind]
        if kind == "ftx1":
            YAESU_MENU.clear()
            YAESU_MENU.update(FTX1_MENU)
        if kind in ("ft710", "ftdx101"):
            YAESU_MENU.clear()
            YAESU_MENU.update(FT710_MENU if kind == "ft710" else FTDX101_MENU)
            YAESU_KNOBS.update(FT710_KNOBS if kind == "ft710" else FTDX101_KNOBS)
            del YAESU_KNOBS["PR0"], YAESU_KNOBS["PR1"]             # not asked, see docs/MENUS.md
        while True:
            buf += os.read(master, 256)
            while b";" in buf:
                cmd, buf = buf.split(b";", 1)
                answer = yaesu(cmd.decode(errors="replace"))
                if not state.get("silent"):
                    os.write(master, answer.encode())
    if kind == "ts590":
        while True:
            buf += os.read(master, 256)
            while b";" in buf:
                cmd, buf = buf.split(b";", 1)
                if "-v" in sys.argv:
                    log(cmd.decode(errors="replace"))
                os.write(master, kenwood(cmd.decode(errors="replace")).encode())
    if kind == "ft897":
        if sys.argv[2:]:                                  # the byte of its mode, in hex; without it DIG
            state.update(freq=144500100, byte=bytes.fromhex(sys.argv[2]))
        while True:
            if buf and not select.select([master], [], [], 0.2)[0]:
                buf = b""                                 # a real one also forgets half a command
            buf += os.read(master, 256)
            while len(buf) >= 5:
                cmd, buf = buf[:5], buf[5:]
                os.write(master, ft897(cmd))
    ADDRESS, menu = ICOM[kind] if kind != "g90" else (0x88 if sys.argv[2:] == ["other"] else 0x70, None)
    while True:
        buf += os.read(master, 256)
        while b"\xfd" in buf:
            frame, buf = buf.split(b"\xfd", 1)
            frame = frame[frame.find(b"\xfe\xfe"):]
            if len(frame) < 5:
                continue
            if echo:
                os.write(master, frame + b"\xfd")
            if frame[2] == ADDRESS:
                answer = icom(frame[4], frame[5:], menu) if menu else g90(frame[4], frame[5:], sys.argv[2:] == ["old"])
                os.write(master, bytes([0xFE, 0xFE, frame[3], ADDRESS]) + answer + b"\xfd")


if __name__ == "__main__":
    main()
