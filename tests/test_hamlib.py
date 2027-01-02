"""Finding, reading menus and keying simulated transceivers, through the real rigctl (sudo apt install libhamlib-utils)."""

import os
import select
import shutil
import subprocess
import sys
import tempfile
import time
import tty
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))

import rig_cat as cat  # noqa: E402
import rig_menus as menus  # noqa: E402


@unittest.skipUnless(shutil.which("rigctl") and sys.platform != "win32", "rigctl (Hamlib) is not installed")
class TestWithHamlib(unittest.TestCase):
    def setUp(self):
        # A pty has no RTS and DTR lines
        for patch in (mock.patch.object(cat, "_conf", lambda m, h="", t=500, r=0: f"timeout={t},retry={r},serial_handshake=None"),
                      mock.patch.object(cat.system, "port_busy", lambda p: None)):
            patch.start()
            self.addCleanup(patch.stop)

    def start(self, kind, *more):
        log = tempfile.TemporaryFile("w+")
        p = subprocess.Popen([sys.executable, os.path.join(HERE, "fake_rig.py"), kind, *more], stdout=subprocess.PIPE,
                             stderr=log, text=True)
        self.addCleanup(lambda: (p.kill(), p.wait(), p.stdout.close(), log.close()))
        self.fake, self.log = p, log
        return p.stdout.readline().strip()

    def lines(self):
        self.log.seek(0)
        return self.log.read().splitlines()

    def choose(self, name, fake, kind, *more):
        port = self.start(fake, *more)
        groups = [{"hub": "", "card": "x", "card_text": "", "guessed": False, "ports": [(port, kind)], "kind": kind, "name": ""}]
        result = {"rigs": [], "groups": groups, "events": [], "virtual": []}
        return cat.find_by_hand(result, name, port), result

    def forget(self):
        for model in list(cat.MORE):
            for table in (cat.MORE, cat.MODEL_NAME, cat.SPEEDS, cat.STOP_BITS):
                table.pop(model, None)
            cat.HANDSHAKE_HW.discard(model)

    def test_by_hand(self):
        self.addCleanup(self.forget)
        rig, _ = self.choose("Kenwood TS-590SG", "ts590", "serial")
        self.assertEqual((rig["model"], rig["hz"], rig["handshake"], rig["more"], rig["data"]), (2037, 14074000, "", True, True))
        self.assertEqual(cat.status(rig)["mode"], "PKTUSB")
        self.assertNotIn("PTT 1", self.lines(), "searching must never transmit")
        k = cat.key(rig, 1)
        self.assertEqual((k["ok"], k["off"]), (True, True), k)
        before = self.lines().count("PTT 0")
        cat._let_go(rig)
        self.assertGreater(self.lines().count("PTT 0"), before, "also stops without an answer")

    def test_by_hand_icom_without_data_mode(self):
        self.addCleanup(self.forget)
        rig, _ = self.choose("Icom IC-7000", "ic7000", "serial", "usb")
        self.assertEqual((rig["model"], rig["data"], cat.status(rig)["mode"]), (3060, False, "USB"))
        cat._let_go(rig)
        self.assertEqual(self.lines()[-1:], ["PTT 0"])

    def test_by_hand_on_a_digirig(self):
        """RTS transmits there, so every attempt is without handshake and with RTS off."""
        rig, _ = self.choose("Yaesu FT-991A", "ft991a", "digirig")
        self.assertEqual((rig["model"], rig["name"], rig["handshake"]), (1035, "Yaesu FT-991A", "off"))
        self.assertTrue(cat.rts_keys(rig))

    def test_by_hand_nothing(self):
        for name, kind, code in (("Made up", "serial", []), ("Icom IC-7300", "aioc", []), ("Icom IC-7300", "serial", ["by_hand_silent"])):
            rig, result = self.choose(name, "ic7000", kind)
            self.assertEqual((rig, [e["code"] for e in result["events"]]), (None, code))

    def test_names_by_hand(self):
        names = cat.by_hand()
        for name in ("Yaesu FT-991A", "Icom IC-7300", "Kenwood TS-590S", "Elecraft K3", "Icom IC-7000"):
            self.assertIn(name, names)
        for name in names:
            self.assertNotRegex(name, r"IC-R|TH-F|IC-706|IC-718|TS-990")           # only receives, or Hamlib cannot ask whether it transmits

    def full_round(self, kind, model, name, port_kind, baud, changes, knobs=()):
        port = self.start(kind)
        with mock.patch.object(cat.usb, "name", lambda p: "usb-Silicon_Labs_CP2105_X-if00-port0" if port_kind == "yaesu"
                               else "usb-Silicon_Labs_CP2102_" + name.split()[1]):
            attempts = []
            found, events = cat.search([(port, port_kind)], attempts=attempts)
        self.assertEqual(events, [])
        self.assertEqual((found[0]["model"], found[0]["name"], found[0]["hz"], found[0]["baud"]),
                         (model, name, 14074000, baud), attempts)
        rig = found[0]
        self.assertEqual(cat.status(rig), {"hz": 14074000, "mode": "PKTUSB"})
        result = menus.check(rig)
        self.assertEqual(result["error"], "", result)
        self.assertEqual([c["name"] for c in result["checked"] if c["status"] == "change"], changes)
        self.assertEqual([c["name"] for c in result["knobs"] if c["status"] == "change"], list(knobs))
        self.assertNotIn("unknown", [c["status"] for c in result["checked"] + result["knobs"]])
        self.assertNotIn("PTT 1", self.lines(), "searching and reading menus must never transmit")
        k = cat.key(rig, 1)
        self.assertEqual((k["ok"], k["off"]), (True, True), k)
        if model in cat.METERS:
            self.assertTrue(k["meters"]["alc"] is not None and k["meters"]["power"] > 0 and k["meters"]["set"] > 0, k)
            if port_kind == "yaesu":                       # an ALC of 0 looks like PTT off
                self.assertEqual((k["meters"]["alc"], k["meters"]["set"]), (0, 0.15), k)
        ptt = [x for x in self.lines() if x.startswith("PTT")]
        self.assertEqual((ptt[0], ptt[-1]), ("PTT 1", "PTT 0"))
        self.assertIsNone(self.fake.poll(), "the simulated transceiver stops when a menu is written")

    def test_ft991a(self):
        self.full_round("ft991a", 1035, "Yaesu FT-991A", "yaesu", 4800, ["070 DATA IN SELECT"], ["WIDTH", "DNF", "CONTOUR"])

    def test_buttons_only_in_data_mode(self):
        rig = {"model": 3073, "name": "Icom IC-7300", "port": self.start("ic7300", "usb"), "baud": 115200, "handshake": "", "hz": 14074000}
        result = menus.check(rig)
        self.assertEqual((result["error"], result["mode"], result["knobs"]), ("", "USB", []))

    def test_other_yaesu_keeps_its_menu_032(self):
        port = self.start("ftdx3000")
        with mock.patch.object(cat.usb, "name", lambda p: "usb-Silicon_Labs_CP2105_X-if00-port0"):
            found, _ = cat.search([(port, "yaesu")])
        self.assertEqual((found[0]["model"], found[0]["name"], found[0]["hz"]), (1037, "Yaesu FTDX3000", 14074000))
        self.assertEqual(cat.status(found[0]), {"hz": 14074000, "mode": "PKTUSB"})
        self.assertIsNone(self.fake.poll(), self.lines())

    def test_silent_while_transmitting(self):
        """An FTDX1200 with a SignaLink: control was gone while transmitting, the tone went on for 34 seconds and T 0 was never sent."""
        rig = {"model": 1034, "name": "Yaesu FTDX1200", "port": self.start("ftdx1200"), "baud": 38400, "handshake": "", "hz": 14074000}
        quiet = []
        k = cat.key(rig, 1, lambda: quiet.append(self.lines()[-1]))
        self.assertEqual((k["ok"], k["off"], k["lost"]), (False, True, True), k)
        self.assertEqual(len(quiet), 1, "the sound must stop before anything else is tried")
        self.assertEqual([x for x in self.lines() if x.startswith("PTT")][-1], "PTT 0")

    def test_only_asks_whether_it_transmits(self):
        rig = {"model": 1035, "name": "Yaesu FT-991A", "port": self.start("ft991a"), "baud": 38400, "handshake": "", "hz": 14074000}
        with mock.patch.object(cat.time, "sleep"):
            self.assertIs(cat.still_on(rig), False)
        self.assertFalse([x for x in self.lines() if x.startswith("PTT")])

    def test_let_go_sends_only_that(self):
        for model, wanted in ((1034, b";TX0;"), (2014, b";RX;"), (3073, bytes.fromhex("fefe94e01c0000fd")), (1041, b"")):
            master, slave = os.openpty()
            tty.setraw(slave)
            cat._let_go({"model": model, "port": os.ttyname(slave), "baud": 115200, "handshake": ""})
            got = os.read(master, 99) if select.select([master], [], [], 0)[0] else b""
            os.close(master)
            os.close(slave)
            self.assertEqual(got, wanted)

    def test_ftx1(self):
        self.full_round("ftx1", 1051, "Yaesu FTX-1", "yaesu", 4800, ["RPTT SELECT"])

    def test_ft710(self):
        self.full_round("ft710", 1049, "Yaesu FT-710", "yaesu", 4800, ["RPTT SELECT"], ["WIDTH"])

    def test_ftdx101(self):
        self.full_round("ftdx101", 1044, "Yaesu FTDX101MP", "yaesu", 4800, ["REAR SELECT"], ["WIDTH", "R.FIL"])

    def test_ft897(self):
        """Seems to be an FT-818, because that is asked first; its mode DIG is what programs need."""
        port = self.start("ft897")
        with mock.patch.object(cat.usb, "name", lambda p: "usb-Silicon_Labs_CP2105_X-if00-port0"), \
                mock.patch.dict(cat.SPEEDS, {cat.YAESU_SEARCH: [38400]}):
            found, _ = cat.search([(port, "yaesu")])
        self.assertIn(found[0]["model"], cat.FAMILY)
        self.assertEqual(cat.status(dict(found[0], model=1041, name="Yaesu FT-818")), {"hz": 14074000, "mode": "PKTUSB"})
        rig = dict(found[0], model=1043, name="Yaesu FT-897D")
        self.assertEqual(cat.status(rig), {"hz": 14074000, "mode": "PKTUSB"})
        self.assertNotIn("PTT 1", self.lines())
        result = menus.check(rig)
        self.assertEqual((result["error"], result["by_hand"], {c["status"] for c in result["checked"]}), ("", True, {"unknown"}))
        begin = time.time()
        k = cat.key(rig, 1)
        self.assertEqual((k["ok"], k["off"]), (True, True), k)
        self.assertLess(time.time() - begin, 5.5, "Hamlib must not open the port again because the answer comes a moment later")
        self.assertEqual([x for x in self.lines() if x.startswith("PTT")][-1], "PTT 0")

    def test_ft897_only_on_request(self):
        """On a DigiRig or a virtual port, with the real Hamlib: found, and never keyed."""
        port = self.start("ft897")
        for kind in ("digirig", "virtual"):
            result = {"rigs": [], "events": [], "virtual": [port] if kind == "virtual" else [],
                      "groups": [{"card": "x", "kind": "digirig", "guessed": False, "ports": [(port, "digirig")]}] if kind == "digirig" else []}
            rig = cat.find_on_digirig(result, model=cat.FAMILY_SEARCH) if kind == "digirig" else cat.find_on_virtual(result, port)
            self.assertEqual((rig["hz"], rig["kind"]), (14074000, kind))
        self.assertNotIn("PTT 1", self.lines())

    def test_pkt_of_an_ft818(self):
        for byte, wanted in (("0c", {"mode": "PKTFM"}), ("8c", {"mode": "PKTFM"}), ("fc", {"mode": "PKTFM", "pkt_9600": True}), ("55", {"mode": ""})):
            rig = {"model": 1041, "name": "Yaesu FT-818", "port": self.start("ft897", byte), "baud": 38400, "handshake": ""}
            self.assertEqual(cat.status(rig), {"hz": 144500100, **wanted}, byte)

    def test_ic7300(self):
        self.full_round("ic7300", 3073, "Icom IC-7300", "icom", 115200, [], ["FILTER (BW)", "AN (auto notch)"])

    def test_ic7300mk2(self):
        """It listens to another address than the IC-7300. An older Hamlib does not know it: then as an IC-7300, with that address."""
        self.full_round("ic7300mk2", 3094, "Icom IC-7300MK2", "icom", 115200, ["DATA MOD"], ["FILTER (BW)", "AN (auto notch)"])

    def test_ic9700_with_echo(self):
        self.full_round("ic9700", 3081, "Icom IC-9700", "icom", 115200, ["USB SEND", "CI-V USB Port"], ["FILTER (BW)", "AN (auto notch)"])

    def test_ic7610(self):
        self.full_round("ic7610", 3078, "Icom IC-7610", "icom", 115200, ["DATA1 MOD"], ["FILTER (BW)", "AN (auto notch)"])

    def test_fm_d(self):
        port = self.start("ic9700", "fm")
        rig = {"model": 3081, "port": port, "baud": 115200, "handshake": ""}
        self.assertEqual(cat.status(rig), {"hz": 144925000, "mode": "PKTFM"})
        result = menus.check(rig, "packet", lambda hz: ("PKTFM",))
        knobs = {c["name"]: (c["value"], c["status"]) for c in result["knobs"]}
        self.assertEqual((knobs["FILTER"], knobs["TSQL"], knobs["TONE"], knobs["DUP"], knobs["VOX"]),
                         (("FIL1", "good"), ("ON", "change"), ("OFF", "good"), ("DUP-", "change"), ("OFF", "good")))
        self.assertNotIn("unknown", [c["status"] for c in result["checked"] + result["knobs"]])
        self.assertEqual(menus.check(rig, "ft8", lambda hz: ("PKTUSB",))["knobs"], [], "FT8 needs USB-D, so not the buttons of FM")
        self.assertNotIn("PTT 1", self.lines())
        self.assertIsNone(self.fake.poll(), "the simulated transceiver stops when something is written")

    def test_both_names_of_a_mode(self):
        for said, mode in (("FM-D", "PKTFM"), ("PKTFM", "PKTFM"), ("USB-D", "PKTUSB"), ("PKTUSB", "PKTUSB"), ("LSB-D", "PKTLSB"), ("FM", "FM")):
            answer = subprocess.CompletedProcess([], 0, f"144925000\n{said}\n15000\n", "")
            with mock.patch.object(cat.system, "run", lambda *a, **k: answer):
                self.assertEqual(cat.status({"model": 3081, "port": "COM5", "baud": 115200}), {"hz": 144925000, "mode": mode})

    def g90(self, *more):
        port = self.start("g90", *more)
        with mock.patch.object(cat.usb, "name", lambda p: "usb-FTDI_FT232R_USB_UART_A50285BI-if00-port0"):
            return cat.search([(port, "serial")], [port])[0]

    def test_g90(self):
        for more, civ, detail in (((), 0x70, "Xiegu ID 0090"), (("other",), 0x88, "Xiegu ID 0090")):
            rig = self.g90(*more)[0]
            self.assertEqual((rig["model"], rig["name"], rig["baud"], cat.civ(rig), rig["detail"]), (3088, "Xiegu G90", 19200, civ, detail))
            self.assertEqual(cat.status(rig), {"hz": 14074000, "mode": "PKTUSB"}, "Hamlib 4.5 itself says USB")
            self.assertTrue(menus.check(rig)["by_hand"])
            self.assertNotIn("PTT 1", self.lines())
            k = cat.key(rig, 1)
            self.assertEqual((k["ok"], k["off"]), (True, True), k)
            self.assertEqual(self.lines()[-1], "PTT 0")
            self.assertIsNone(self.fake.poll(), "it stops when something is written")

    def test_g90_not_ready_to_transmit(self):
        for more in ("old", "usb"):                       # firmware before 1.80 cannot tell that it is on U-D
            self.assertEqual(cat.status(self.g90(more)[0]), {"hz": 14074000, "mode": "USB"})

    def test_transceiver_gone(self):
        port = self.start("ic7300")
        self.fake.kill()
        self.fake.wait()
        rig = {"model": 3073, "port": port, "baud": 115200, "handshake": ""}
        self.assertEqual(cat.status(rig)["error"], "no_answer")
        self.assertEqual(menus.check(rig)["error"], "no_answer")
        k = cat.key(rig, 1)
        self.assertEqual((k["ok"], k["off"]), (False, False))


if __name__ == "__main__":
    unittest.main()
