"""
rr_backend.py - everything the wizard asks of the transceiver, in one place: the real one (Backend) and a simulated one
(Demo) with which the screens can be seen without a transceiver: rigready.py --demo ft991a (ic7300, ic7300mk2, ic9700, ic7610, ft897, ft710, ftdx101, ftdx1200, g90, digirig, aioc, microham, busy, none).
"""

import sys
import time

import programs
import rig_audio as audio
import rig_cat as cat
import rig_hrd as hrd
import rig_menus as menus
import rig_profiles as profiles
import rig_system as system
import rig_via as via
import rig_winsound as winsound


class Backend:
    demo = ""

    def programs(self):
        return system.running_programs()

    def find(self, attempts, progress):
        return cat.find(lambda usb_id: profiles.preferred(usb_id, "windows" if sys.platform == "win32" else "linux"), attempts, progress)

    def find_via(self, program, port, attempts, progress):
        return via.find(program, port, attempts, progress)

    def find_on_digirig(self, result, attempts, progress, model=cat.G90):
        return cat.find_on_digirig(result, attempts, progress, model)

    def find_on_virtual(self, result, port, attempts, progress):
        return cat.find_on_virtual(result, port, attempts, progress)

    def names_by_hand(self):
        return cat.by_hand()

    def find_by_hand(self, result, name, port, attempts, progress):
        return cat.find_by_hand(result, name, port, attempts, progress)

    def menus(self, rig, goal):
        return menus.to_look_at(rig, goal) if cat.no_cat(rig) else menus.check(
            rig, programs.application(goal), lambda hz: programs.modes(goal, hz))

    def status(self, rig):
        status = cat.status(rig)
        return dict(status, mode="PKTFM") if rig.get("via") == "flrig" and status.get("mode") and via.is_pkt(rig) else status

    def listen(self, rig, progress, fm=False):
        return audio.listen(rig["card"], 10, progress, fm)

    def enhancements(self, rig):
        return winsound.enhancements(rig["card"])

    def open_sound(self, rig, direction):
        winsound.open_settings(rig["card"], direction)

    def send(self, rig, by_sound=False):
        """Key the transceiver for 2 seconds with a tone. The tone starts first: without sound we do not key.
        by_sound: the interface keys as long as there is sound, so we only play it."""
        if cat.no_cat(rig):                                # with CAT, asking for the frequency already told this
            busy = system.port_busy(rig["port"])
            if busy is not None:
                return {"error": "port_busy", "programs": busy}
        elif rig.get("ptt_port"):                          # another program may have that one open, such as a logbook
            busy = system.port_busy(rig["ptt_port"])
            if busy is not None:
                return {"error": "port_busy", "port": rig["ptt_port"], "programs": busy}
        with audio.Tone(rig["card"]) as tone:
            if tone.error:
                return {"error": tone.error, "detail": tone.detail}
            if by_sound:
                time.sleep(2)
            else:
                return dict(cat.key(rig, 2, tone.quiet), sound=tone.about())
        return {"ok": True, "off": not cat.still_on(rig), "detail": "", "by_sound": True, "sound": tone.about()}

    def hrd(self, rig):
        """What Ham Radio Deluxe sees. Only asks; we never transmit through HRD, because we cannot give it the command to stop
        beforehand."""
        return hrd.status()


class Demo(Backend):
    RIGS = {"ft991a": (1035, "Yaesu FT-991A", "yaesu", 38400, 14074000),
            "ic7300": (3073, "Icom IC-7300", "icom", 115200, 14074000),
            "ic7300mk2": (3094, "Icom IC-7300MK2", "icom", 115200, 14074000),
            "ic9700": (3081, "Icom IC-9700", "icom", 115200, 144174000),
            "ic7610": (3078, "Icom IC-7610", "icom", 115200, 14074000),
            "ft710": (1049, "Yaesu FT-710", "yaesu", 38400, 14074000),
            "ftdx101": (1044, "Yaesu FTDX101MP", "yaesu", 38400, 14074000),
            "ftdx1200": (1034, "Yaesu FTDX1200", "com", 38400, 14074000),    # its own RS-232, and a SignaLink for the sound
            "g90": (3088, "Xiegu G90", "serial", 19200, 14074000),
            "ft897": (1041, "Yaesu FT-818", "yaesu", 38400, 14074000)}       # what the search really says for an FT-897
    # The menu values of the simulated transceivers; EX070 = MIC is wrong until the menu is read for the second time
    VALUES = {1035: {"EX062": 1, "EX070": 0, "EX072": 1, "EX073": 50,
                     "EX074": 1, "EX075": 55, "EX077": 0, "EX079": 0},
              1049: {"EX010414": 3, "EX010417": 1, "EX010415": 50, "EX010411": 50,
                     "EX010313": 3, "EX010316": 0, "EX010314": 50, "EX010311": 50},
              1044: {"EX010413": 1, "EX010414": 0, "EX010416": 0, "EX010410": 0, "EX010415": 50, "EX010411": 50,
                     "EX010310": 0, "EX010312": 0, "EX010314": 0, "EX010308": 0, "EX010313": 50, "EX010309": 50},
              3073: {"1A050067": 3, "1A050078": 0, "1A050065": 128, "1A050060": 128, "1A050074": 1},
              3094: {"1A050085": 1, "1A050096": 0, "1A050081": 128, "1A050070": 128},
              3081: {"1A050116": 3, "1A050120": 4, "1A050113": 128, "1A050106": 115, "1A050129": 1},
              3078: {"1A050092": 1, "1A050095": 0, "1A050089": 128, "1A050082": 128, "1A050115": 1}}
    # The same for the buttons outside the menu; DNF and AN are on until they are read for the second time
    KNOBS = {1035: {"SH0": 17, "NA0": 0, "NR0": 0, "BC0": 1, "BP00": 0, "CO00": 0, "PR0": 0, "PR1": 0, "NB0": 0, "ML0": 1,
                    "VX": 0, "GT0": 4, "PA0": 0, "RA0": 0},
             1049: {"SH0": 0, "NA0": 0, "NR0": 0, "BC0": 0, "BP00": 0, "CO00": 0, "VX": 0, "NB0": 0, "GT0": 4, "PA0": 1, "RA0": 0, "ML0": 0},
             1044: {"SH0": 0, "RF0": 9, "NA0": 0, "NR0": 0, "BC0": 0, "BP00": 0, "CO00": 0, "VX": 0, "NB0": 0, "GT0": 4, "PA0": 1, "RA0": 0, "ML0": 0},
             **dict.fromkeys((3073, 3078, 3081, 3094), {"1A03": 34, "1640": 0, "1641": 1, "1648": 0, "1622": 0, "1645": 0,
                                              "1644": 0, "1646": 0, "1612": 1, "1602": 0, "11": 0,
                                              "04": 501, "1642": 0, "1643": 0, "0F": 10})}
    pause = 0.4
    goal = "FT8"

    def __init__(self, kind):
        self.demo = kind if kind in (*self.RIGS, "digirig", "aioc", "microham", "busy", "none") else "ft991a"
        self.values = {m: {**v, **self.KNOBS[m]} for m, v in self.VALUES.items()}
        self.first_search = self.first_menus = True
        self.enhanced = {"in": "default", "out": "default"}

    def programs(self):
        return ["Ham Radio Deluxe"] if self.demo == "busy" and self.first_search else []

    def find(self, attempts, progress):
        if self.demo == "microham":                        # ports of its Router, and a sound card of its own on USB
            time.sleep(self.pause)
            return {"rigs": [], "events": [], "virtual": ["COM10", "COM11"],
                    "groups": [{"card": "USB Audio CODEC", "kind": "sound", "name": "", "guessed": False, "ports": []}]}
        if self.demo in cat.NO_CAT:
            port, card = {"digirig": ("COM6", "USB Audio Device") if sys.platform == "win32" else ("/dev/ttyUSB0", "Device"),
                          "aioc": ("COM6", "AIOC Audio") if sys.platform == "win32" else ("/dev/ttyACM0", "AllInOneCable")}[self.demo]
            time.sleep(self.pause)
            return {"rigs": [], "events": [], "groups": [{"card": card, "kind": self.demo, "name": "", "guessed": False,
                                                          "ports": [(port, self.demo)]}]}
        model, name, kind, baud, hz = self.RIGS.get(self.demo, self.RIGS["ft991a"])
        loose = kind == "com"
        port = "COM1" if loose else "COM5"
        for speed in (cat.SPEEDS[model] or cat.SPEEDS[cat.YAESU_SEARCH])[:2]:
            progress(port, cat.MODEL_NAME[model], speed)
            time.sleep(self.pause)
        group = {"card": "" if loose else "USB Audio CODEC", "kind": kind, "name": "", "guessed": False, "ports": [(port, kind)]}
        others = [{"card": "USB Audio CODEC", "kind": "sound", "name": "", "guessed": False, "ports": []}] if loose else []
        if self.demo == "none":
            return {"rigs": [], "groups": [group], "events": []}
        if self.demo == "busy" and self.first_search:
            self.first_search = False
            return {"rigs": [], "groups": [group],
                    "events": [{"code": "port_busy", "port": "COM5", "programs": ["Ham Radio Deluxe"]}]}
        attempts.append({"port": port, "model": model, "baud": baud, "hz": hz, "result": "found", "detail": "demo",
                         "seconds": 0.4})
        return {"rigs": [{"model": model, "name": name, "port": port, "baud": baud, "handshake": "", "hz": hz,
                          "card": "USB Audio CODEC", "guessed": loose, "kind": kind, "unsure": model in cat.FAMILY}], "groups": [group, *others], "events": []}

    def find_via(self, program, port, attempts, progress):
        """Whatever the example is: an FT-897 that flrig shares, or a transceiver of which CAT4OM does not tell the name."""
        time.sleep(self.pause)
        known = program == "flrig"
        return {"events": [], "virtual": [], "groups": [{"card": "USB Audio CODEC", "kind": "sound", "name": "", "guessed": False, "ports": []}],
                "rigs": [{"model": 1043 if known else 0, "name": "Yaesu FT-897D" if known else "", "port": f"{via.HOST}:{port}", "baud": 0, "handshake": "",
                          "hz": 14074000, "via": program, "kind": "network", "guessed": True, "card": "USB Audio CODEC", "unsure": not known}]}

    def find_on_digirig(self, result, attempts, progress, model=cat.G90):
        port, card = result["groups"][0]["ports"][0][0], result["groups"][0]["card"]
        return self._found(result, progress, {"model": model, "port": port, "card": card, "guessed": False, "kind": "digirig"})

    def find_on_virtual(self, result, port, attempts, progress):
        result["groups"].append({"card": "", "kind": "virtual", "name": "", "guessed": False, "ports": [(port, "virtual")]})
        return self._found(result, progress, {"model": cat.FAMILY_SEARCH, "port": port, "card": "USB Audio CODEC", "guessed": True, "kind": "virtual"})

    def find_by_hand(self, result, name, port, attempts, progress):
        """Only COM5 answers, or the first virtual port."""
        model, ports = cat.by_hand().get(name), cat.ports_by_hand(result)
        if not model or port != ports[0][0]:
            result["events"] = [{"code": "by_hand_silent", "port": port}]
            return None
        known = model in cat.MODEL_NAME
        cat.MODEL_NAME.setdefault(model, name)
        cat.SPEEDS[model] = cat.SPEEDS.get(model) or [38400]
        rig = self._found(result, progress, {"model": model, "port": port, "card": "USB Audio CODEC", "guessed": True, "kind": ports[0][1]})
        rig.update(name=name, by_hand=True, unsure=False, **({} if known else {"more": True, "data": True}))
        result["events"] = []
        return rig

    def _found(self, result, progress, rig):
        family = rig["model"] in cat.FAMILY
        baud = cat.SPEEDS[rig["model"]][0]
        progress(rig["port"], "Yaesu" if family else cat.MODEL_NAME[rig["model"]], baud)
        time.sleep(self.pause)
        result["rigs"].append({"name": cat.MODEL_NAME[rig["model"]], "baud": baud, "handshake": "", "hz": 14074000, "unsure": family, **rig})
        return result["rigs"][-1]

    def menus(self, rig, goal):
        self.goal = goal
        time.sleep(self.pause)
        if cat.no_cat(rig):
            return menus.to_look_at(rig, goal)
        if rig.get("via") or rig["model"] in cat.FAMILY or rig["model"] not in self.VALUES:      # nothing to read, so the real one does not ask it either
            return menus.check(rig, programs.application(goal))
        p, values = menus.profile(rig["model"], programs.application(goal), rig["hz"]), self.values[rig["model"]]
        mode = programs.modes(goal, rig["hz"])[0]
        knobs = menus.knobs(rig["model"], mode)
        checked, buttons = menus.judged(p["checks"], values), menus.judged(knobs, values)
        for c in p["checks"] + knobs:                     # "the user changes the menu"
            if menus.judge(c, values.get(c.get("command"))) == "change":
                values[c["command"]] = c["good"][0]
        return {"known": True, "checked": checked, "knobs": buttons, "mode": mode, "hz": rig["hz"], "error": "", "programs": [],
                "detail": "", "note": p.get("note")}

    def status(self, rig):
        time.sleep(self.pause)
        return {"hz": rig["hz"], "mode": programs.modes(self.goal, rig["hz"])[0]}

    def listen(self, rig, progress, fm=False):
        for i in range(6):
            time.sleep(self.pause)
            progress((i + 1) / 6, 38 + i % 3)
        return {"result": "good", "db": 39, "peak": 900}

    def enhancements(self, rig):
        return dict(self.enhanced)

    def open_sound(self, rig, direction):                  # "the user switches it off"
        self.enhanced[direction] = "off"

    def send(self, rig, by_sound=False):
        time.sleep(self.pause * 3)
        if by_sound:
            return {"ok": True, "off": True, "detail": "", "by_sound": True}
        return {"ok": True, "off": True, "detail": "", **({} if cat.no_cat(rig) else {"meters": {"alc": 0.1, "power": 0.1, "set": 0.1}})}

    def hrd(self, rig):
        time.sleep(self.pause)
        found = {"version": "demo", "hz": rig["hz"], "data": True, "ptt": True, "radio": rig["name"].split(" ", 1)[1]}
        if rig["kind"] == "icom":
            return dict(found, mode="USB + Data", modes=["LSB", "USB", "AM", "CW", "FM"], data_list=["Off", "D1-FIL1"], buttons=["TX"])
        return dict(found, mode="DATA-USB", modes=["LSB", "USB", "CW-U", "FM", "AM", "DATA-LSB", "DATA-USB"], data_list=[], buttons=["TX"])
