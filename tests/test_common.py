"""Searching, reading menus and sound, without Hamlib and without a sound card."""

import array
import math
import os
import random
import subprocess
import sys
import time
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))

import rig_audio as audio  # noqa: E402
import rig_cat as cat  # noqa: E402
import rig_menus as menus  # noqa: E402
import rig_profiles as profiles  # noqa: E402
import rig_winsound as winsound  # noqa: E402

YAESU = "usb-Silicon_Labs_CP2105_X-if00-port0"


class Result:
    def __init__(self, stdout="", returncode=0, stderr=""):
        self.stdout, self.returncode, self.stderr = stdout, returncode, stderr


class TestWhoHasThePort(unittest.TestCase):
    def test_rts_stays_off(self):
        for model in (1035, 3073):
            conf = cat._conf(model, "off")
            self.assertIn("serial_handshake=None,rts_state=OFF", conf)
            self.assertNotIn("rts_state=ON", conf)

    def test_programs_that_may_not_be_read_are_skipped(self):
        """PD3PAM, 0.2.1 on Linux: /proc/1465/fd could be listed, but reading fd 0 was refused and the search crashed."""
        links = {"/proc/1465/fd/0": PermissionError(13, "Permission denied"), "/proc/1465/fd/1": FileNotFoundError(2, "gone"),
                 "/proc/20/fd/0": "/dev/null", "/proc/20/fd/3": "/dev/ttyUSB0"}

        def readlink(path, **_):
            answer = links[path]
            if isinstance(answer, OSError):
                raise answer
            return answer

        def listdir(path):
            if path == "/proc/7/fd":
                raise PermissionError(13, "Permission denied")
            return [x.rsplit("/", 1)[1] for x in links if x.startswith(path + "/")]
        system = cat.system
        with mock.patch.object(system, "_linux_processes", return_value=[(7, "root's"), (1465, "secret"), (20, "wsjtx")]), \
                mock.patch.object(system.os.path, "realpath", return_value="/dev/ttyUSB0"), \
                mock.patch.object(system.os, "listdir", listdir), mock.patch.object(system.os, "readlink", readlink, create=True), \
                mock.patch.object(system.sys, "platform", "linux"):
            self.assertEqual(system.port_busy("/dev/serial/by-id/x"), ["WSJT-X"])
            with mock.patch.object(system, "OWN_CHECKS", [lambda pid, port: pid == 20]):
                self.assertIsNone(system.port_busy("/dev/serial/by-id/x"), "a helper program of the caller itself")
            del links["/proc/20/fd/3"]
            self.assertIsNone(system.port_busy("/dev/serial/by-id/x"))


class TestRun(unittest.TestCase):
    def test_answer_input_and_timeout(self):
        run = cat.system.run
        r = run([sys.executable, "-c", "import sys; print(input()); sys.exit(3)"], input="hello\n")
        self.assertEqual((r.stdout.strip(), r.returncode), ("hello", 3))
        with self.assertRaises(subprocess.TimeoutExpired) as caught:
            run([sys.executable, "-c", "import time; time.sleep(30)"], timeout=.5)
        self.assertNotIsInstance(caught.exception, cat.system.Stuck)
        self.assertRaises(OSError, run, ["does-not-exist-anywhere"])

    def test_a_program_that_cannot_be_stopped(self):
        process = mock.Mock(pid=-5)
        process.communicate.side_effect = subprocess.TimeoutExpired("rigctl", 1)
        with mock.patch.object(cat.system.subprocess, "Popen", return_value=process), self.assertRaises(cat.system.Stuck):
            cat.system.run(["rigctl"], timeout=1)
        process.kill.assert_called_once()
        self.assertIn(-5, cat.system.OWN_PIDS)
        cat.system.OWN_PIDS.discard(-5)

    def test_opening_a_port_that_hangs(self):
        begin = time.time()
        self.assertEqual(cat.system._in_time(lambda: time.sleep(3), .1, "free"), "free")
        self.assertLess(time.time() - begin, 2)
        self.assertEqual(cat.system._in_time(lambda: "busy", 5, "free"), "busy")


class TestSeveralPorts(unittest.TestCase):
    NAMES = {"COM4": "usb-Something-if00-port0", "COM6": YAESU}

    def search(self, run):
        self.tried = []

        def note(cmd, **_):
            self.tried.append(cmd[cmd.index("-r") + 1])
            return run(self.tried[-1])
        with mock.patch.object(cat.usb, "name", self.NAMES.get), mock.patch.object(cat.system, "port_busy", return_value=None), \
                mock.patch.object(cat.system, "run", note), mock.patch.object(cat, "hamlib_knows", return_value=True):
            return cat.search([("COM4", "serial"), ("COM6", "yaesu")])

    def test_recognised_port_first(self):
        self.search(lambda port: Result("7074000\nID0462\n") if port == "COM6" else Result(returncode=2))
        self.assertEqual(self.tried[0], "COM6", "an unknown device before it took up all the time")

    def test_port_that_hangs_is_left_alone(self):
        process = mock.Mock()
        process.poll.return_value = None
        self.addCleanup(cat.STUCK.clear)

        def run(port):
            if port == "COM4":
                raise cat.system.Stuck("rigctl", 4, process)
            return Result("7074000\nID0462\n")
        for times in (1, 0):                              # the second search does not start another rigctl there
            found, events = self.search(run)
            self.assertEqual([f["name"] for f in found], ["Yaesu FTDX3000"])
            self.assertEqual((events, self.tried.count("COM4")), ([{"code": "port_stuck", "port": "COM4"}], times))
        process.poll.return_value = 1                     # unplugged: the driver let go
        self.assertEqual(self.search(lambda port: Result("7074000\nID0462\n"))[1], [])
        self.assertIn("COM4", self.tried)


class TestInterfaceWithoutRig(unittest.TestCase):
    """An SCU-17 has the same chip as an FT-991A. Silent and with the lowest COM number, it took 74 of the 90 seconds."""
    def search(self, answers, progress=None, ports=("COM3", "COM7")):
        clock, attempts = [0.0], []

        def run(cmd, **_):
            port = cmd[cmd.index("-r") + 1]
            answer = answers.get(port, lambda c: None)(" ".join(cmd))
            clock[0] += .5 if answer else 4
            return Result(answer) if answer else Result(returncode=2, stderr="rig_open: error = Communication timed out")
        with mock.patch.object(cat.usb, "name", lambda p: f"usb-Silicon_Labs_CP2105_{p}-if00-port0"), \
                mock.patch.object(cat.system, "port_busy", return_value=None), mock.patch.object(cat.system, "run", run), \
                mock.patch.object(cat, "hamlib_knows", return_value=True), mock.patch.object(cat.time, "time", lambda: clock[0]):
            found, events = cat.search([(p, "yaesu") for p in ports], attempts=attempts, progress=progress)
        when = 0
        for a in attempts:
            when += a["seconds"]
            if a["hz"]:
                break
        return found, events, when, clock[0]

    @staticmethod
    def ft991a(baud, handshake=False):
        return lambda cmd: "14074000\nID0670\n" if f"-s {baud} " in cmd and "-m 1040" in cmd and (
            not handshake or "serial_handshake=None" in cmd) else None

    def test_silent_interface_first(self):
        for baud in (4800, 38400):
            found, events, when, total = self.search({"COM7": self.ft991a(baud)})
            self.assertEqual(([f["port"] for f in found], events), (["COM7"], []))
            self.assertLess(when, 20)
            self.assertLess(total, 60)

    def test_without_handshake_too(self):
        found, _, _, _ = self.search({"COM7": self.ft991a(38400, True)})
        self.assertEqual([(f["port"], f["handshake"]) for f in found], [("COM7", "none")])

    def test_two_rigs(self):
        found, _, _, _ = self.search({"COM3": lambda c: "14074000\n" if "-m 1041" in c and "-s 4800" in c else None, "COM7": self.ft991a(38400)})
        self.assertEqual(sorted(f["name"] for f in found), ["Yaesu FT-818", "Yaesu FT-991A"])

    def test_order_on_an_scu17(self):
        """An FT-818 used to come after all eight attempts for an FT-991A (32 s); without handshake may not get much later."""
        rounds = [x[:3] for x in cat._rounds([cat.YAESU_SEARCH, cat.FAMILY_SEARCH], True)]
        self.assertEqual({x[2] for x in rounds[:4]}, {""})
        self.assertEqual(rounds[4], (cat.FAMILY_SEARCH, 38400, ""))
        self.assertEqual({x[1:] for x in rounds[5:7]}, {(4800, "none"), (38400, "none")})
        self.assertEqual((len(rounds), len(set(rounds))), (11, 11), "nothing left out")

    def test_icom_port_a_first(self):
        names, calls = {"COM4": "usb-Silicon_Labs_CP2102_IC-9700_1_B-if00-port0", "COM5": "usb-Silicon_Labs_CP2102_IC-9700_1_A-if00-port0"}, []

        def run(cmd, **_):
            calls.append(cmd[cmd.index("-r") + 1])
            return Result("144925000\n") if calls[-1] == "COM5" else Result(returncode=2)
        with mock.patch.object(cat.usb, "name", names.get), mock.patch.object(cat.system, "port_busy", return_value=None), \
                mock.patch.object(cat.system, "run", run):
            found, _ = cat.search([("COM4", "icom"), ("COM5", "icom")])
        self.assertEqual(([f["port"] for f in found], calls), (["COM5"], ["COM5"]), "port B is not opened at all")

    def test_user_does_not_want_to_wait(self):
        found, _, _, total = self.search({"COM7": self.ft991a(4800)}, lambda *_: True)
        self.assertEqual(([f["port"] for f in found], total), (["COM7"], 4.5), "but it goes on until something is found")


class TestSearch(unittest.TestCase):
    def setUp(self):
        for p in (mock.patch.object(cat.usb, "name", lambda p: YAESU), mock.patch.object(cat.system, "port_busy", lambda p: self.busy),
                  mock.patch.object(cat, "hamlib_knows", lambda m: True)):
            p.start()
            self.addCleanup(p.stop)
        self.busy = None

    def search(self, answer, **kwargs):
        self.calls = []

        def run(cmd, **_):
            self.calls.append(cmd)
            return answer(cmd)
        with mock.patch.object(cat.system, "run", run):
            return cat.search([("COM3", "yaesu")], **kwargs)

    def test_busy_port_is_not_touched(self):
        self.busy = ["Ham Radio Deluxe"]
        found, events = self.search(lambda cmd: self.fail("must not open the port"))
        self.assertEqual((found, events), ([], [{"code": "port_busy", "port": "COM3", "programs": ["Ham Radio Deluxe"]}]))

    def test_busy_by_a_program_of_someone_else(self):
        answer = mock.Mock(returncode=2, stdout="", stderr="rig_open: error = /dev/ttyUSB0 Device or resource busy \n")
        with mock.patch.object(cat.system, "port_busy", return_value=None), \
                mock.patch.object(cat.system, "run", return_value=answer) as run:
            found, events = cat.search([("/dev/ttyUSB0", "icom")])
        self.assertEqual((found, events), ([], [{"code": "port_busy", "port": "/dev/ttyUSB0", "programs": []}]))
        self.assertEqual(run.call_count, 1)

    def test_without_handshake(self):
        found, _ = self.search(lambda cmd: Result("7074000\nID0670\n") if "serial_handshake=None" in " ".join(cmd) and "38400" in cmd
                               else Result(returncode=2, stderr="rig_open: error = Communication timed out"))
        self.assertEqual((found[0]["name"], found[0]["handshake"], found[0]["baud"]), ("Yaesu FT-991A", "none", 38400))
        self.assertFalse(any("rts_state=OFF" in " ".join(c) for c in self.calls if "1040" in c), "Hamlib refuses that for an FT-991")

    def test_recognised_by_id(self):
        found, _ = self.search(lambda cmd: Result("7074000\nID0462\n"))
        self.assertEqual((found[0]["model"], found[0]["name"]), (1037, "Yaesu FTDX3000"))
        found, _ = self.search(lambda cmd: Result("7074000\nID0800\n"))
        self.assertEqual((found[0]["model"], found[0]["name"]), (1049, "Yaesu FT-710"))
        found, _ = self.search(lambda cmd: Result("7074000\nID0999\n"))
        self.assertEqual(found[0]["name"], "Yaesu (ID0999)")
        for answer, unidentified in (("7074000\nID0999\n", True), ("7074000\n", True), ("7074000\nID0681\n", False), ("7074000\nID0670\n", False)):
            rig = self.search(lambda cmd: Result(answer))[0][0]
            self.assertEqual(rig.get("unidentified", False), unidentified, answer)
            if unidentified:
                with mock.patch.object(menus, "read_values", side_effect=AssertionError("it must not be asked anything")):
                    self.assertFalse(menus.check(rig)["known"])
        self.assertNotIn(["-m", "1035"], [c[1:3] for c in self.calls], "as FT-991 Hamlib writes to menu 032")

    def test_lines_of_the_model_that_hamlib_gets(self):
        """An FTX-1 goes to an older Hamlib as FT-991, and that one refuses rts_state=OFF."""
        rig = {"model": 1051, "port": "COM5", "baud": 38400, "handshake": ""}
        for known, refused in (({1035, 1051}, False), ({1035}, True)):
            with mock.patch.object(cat, "hamlib_knows", known.__contains__):
                self.assertEqual("rts_state=OFF" not in " ".join(cat.rigctl_cmd(rig, "f")), refused)

    def test_names_and_speeds_of_all_models(self):
        for model, name in cat.YAESU_ID.values():
            self.assertIn(model, cat.MODEL_NAME, name)
        self.assertEqual(cat.candidates("usb-Silicon_Labs_CP2102_IC-7610_123"), [3078])
        self.assertEqual(cat.candidates("usb-Silicon_Labs_CP2102_IC-7100_123"), [3070])

    def test_preferred_first(self):
        self.search(lambda cmd: Result("7074000\nID0670\n"), preferred=lambda usb_id: [(1035, 38400, ""), (99999, 1, "")])
        self.assertIn("38400", self.calls[0])

    def test_no_hamlib(self):
        def missing(cmd):
            raise FileNotFoundError("rigctl")
        self.assertEqual(self.search(missing), ([], [{"code": "no_hamlib"}]))
        self.assertEqual(len(self.calls), 1)

    def test_com10_and_up(self):
        self.assertIn("\\\\.\\COM12", cat.rigctl_cmd({"model": 3073, "port": "COM12", "baud": 19200}, "f"))


def found_g90(port):
    """rigctl with a G90 on this port and nothing on the others."""
    def run(cmd, **_):
        if "3088" in cmd and port in cmd:
            return Result("\\0xFE\\0xFE\\0xE0\\0x70\\0x1D\\0x19\\0x00\\0x90\\0xFD 9\n" if "W" in cmd else "14074000\n")
        return Result(returncode=2, stderr="rig_open: error = Communication timed out")
    return run


class TestG90(unittest.TestCase):
    def find(self, groups, port, inside=()):
        self.attempts = []
        names = {"COM5": "usb-USB_Enhanced_SERIAL_A_CH342-if00-port0", "COM6": "usb-USB_Enhanced_SERIAL_B_CH342-if00-port0"}
        with mock.patch.object(cat.usb, "inventory", return_value=[dict({"hub": "", "card": "", "card_text": "", "guessed": False, "name": ""}, **g) for g in groups]), \
                mock.patch.object(cat.usb, "builtin_groups", return_value=[{"card": c, "kind": "builtin", "ports": [], "guessed": False} for c in inside]), \
                mock.patch.object(cat.usb, "name", lambda p: names.get(p, "usb-FTDI_FT232R-if00-port0")), \
                mock.patch.object(cat.system, "port_busy", return_value=None), mock.patch.object(cat.system, "run", found_g90(port)):
            result = cat.find(attempts=self.attempts)
            return result, (cat.find_on_digirig(result, self.attempts) if port == "COM9" else None)

    def test_interface_with_two_ports(self):
        for port in ("COM5", "COM6"):                     # a DE-19; which of the two it is does not matter
            result, _ = self.find([{"kind": "serial", "card": "USB Audio Device", "ports": [("COM5", "serial"), ("COM6", "serial")]}], port)
            self.assertEqual([(r["name"], r["port"], r["card"], r["guessed"]) for r in result["rigs"]], [("Xiegu G90", port, "USB Audio Device", False)])
            self.assertLessEqual(len(self.attempts), 3, "not first all other transceivers on the silent port, nor afterwards")

    def test_separate_cable_and_sound_card(self):
        sound = [{"kind": "sound", "card": c, "ports": []} for c in ("USB Audio Device", "USB PnP Sound Device")]
        for n in (0, 1, 2):
            result, _ = self.find([{"kind": "serial", "ports": [("COM7", "serial")]}, *sound[:n]], "COM7")
            self.assertEqual((result["rigs"][0]["card"], result["rigs"][0]["guessed"]), ("USB Audio Device", True) if n else ("", False))
            self.assertEqual(len(cat.loose_cards(result["groups"])), n)

    def test_sound_card_inside_the_computer(self):
        cable, sound = {"kind": "serial", "ports": [("COM7", "serial")]}, {"kind": "sound", "card": "Device", "ports": []}
        for groups, cards in (([cable], ["PCH"]), ([cable, sound], ["Device", "PCH"])):      # USB is the first guess
            result, _ = self.find(groups, "COM7", ["PCH"])
            self.assertEqual((result["rigs"][0]["card"], result["rigs"][0]["guessed"], cat.loose_cards(result["groups"])), (cards[0], True, cards))
        result, _ = self.find([{"kind": "serial", "card": "Device", "ports": [("COM5", "serial")]}], "COM5", ["PCH"])
        self.assertEqual(len(result["groups"]), 1, "the interface has its own sound card")

    def test_digirig_only_if_the_user_says_so(self):
        digirig = {"kind": "digirig", "card": "USB Audio Device", "ports": [("COM9", "digirig")]}
        result, rig = self.find([digirig], "COM9")
        self.assertEqual([a["result"] for a in self.attempts], ["skipped_no_cat", "found"], "a search must not open its port")
        self.assertEqual((rig["name"], rig["card"], rig["kind"], result["rigs"]), ("Xiegu G90", "USB Audio Device", "digirig", [rig]))

    def ft897(self, port, look, busy=None):
        """What find() makes of a computer with a DigiRig and two virtual ports, with an FT-897 that answers at 4800 baud on port."""
        self.commands, self.attempts = [], []

        def run(cmd, **_):
            self.commands.append(" ".join(cmd))
            good = f"{port} -s 4800" in self.commands[-1] and "-m 1041" in self.commands[-1]
            return Result("14074000\n") if good else Result(returncode=2, stderr="rig_open: error = Communication timed out")
        groups = [{"hub": "", "card": card, "card_text": "", "guessed": False, "name": "", "kind": kind, "ports": ports}
                  for kind, card, ports in (("digirig", "Digi", [("COM9", "digirig")]), ("sound", "Codec", []))]
        with mock.patch.object(cat.usb, "inventory", return_value=groups), mock.patch.object(cat.usb, "virtual_ports", return_value=["COM10", "COM11"]), \
                mock.patch.object(cat.system, "port_busy", return_value=busy), mock.patch.object(cat.system, "run", run):
            result = cat.find()
            self.assertEqual(self.commands, [], "nothing may be opened before the user chose")
            return result, look(result)

    def test_rts_on_another_port(self):
        """Only opened to transmit, and the command for CAT is not used then."""
        rig = {"model": 1023, "port": "COM10", "baud": 9600, "handshake": "", "ptt_port": "COM11"}
        self.assertNotIn("-P", cat.rigctl_cmd(rig, "f", "m"))
        cmd = cat.rigctl_cmd(rig, "T", "1")
        self.assertEqual(cmd[cmd.index("-p"):], ["-p", "\\\\.\\COM11", "-P", "RTS", "T", "1"])
        self.assertEqual(cmd[cmd.index("-r") + 1], "\\\\.\\COM10")

    def test_own_names_of_a_sound_card(self):
        names = {"3- USB Audio CODEC": {"in": "FT-897 Microphone (3- USB Audio CODEC )", "out": "FT-897 Speakers (3- USB Audio CODEC )"}}
        with mock.patch.object(cat.usb, "WINDOWS", True), mock.patch.dict(cat.usb._WIN_CARDS, names):
            self.assertEqual(cat.usb.own_names("3- USB Audio CODEC"), list(names["3- USB Audio CODEC"].values()))
            self.assertEqual(cat.usb.own_names(""), [])

    def test_ft897_on_a_virtual_port(self):
        result, rig = self.ft897("COM10", lambda r: cat.find_on_virtual(r, "COM10", self.attempts))
        self.assertEqual((rig["port"], rig["baud"], rig["kind"], rig["card"], rig["guessed"], rig["unsure"]), ("COM10", 4800, "virtual", "Codec", True, True))
        self.assertEqual(len(self.attempts), 3)
        for command in self.commands:                     # COM11 may be the PTT line; and RTS on may transmit
            self.assertNotIn("COM11", command)
            self.assertIn("rts_state=OFF,dtr_state=OFF", command)
        self.assertEqual([g["kind"] for g in result["groups"]], ["digirig", "sound", "virtual"])

    def test_nothing_on_a_virtual_port(self):
        for busy, code in ((None, "virtual_silent"), (["flrig"], "port_busy")):
            result, rig = self.ft897("COM10", lambda r: cat.find_on_virtual(r, "COM11"), busy)
            self.assertEqual((rig, [e["code"] for e in result["events"]], len(result["groups"])), (None, [code], 2))
        _, rig = self.ft897("COM12", lambda r: cat.find_on_virtual(r, "COM12"))
        self.assertEqual((rig, self.commands), (None, []), "only a port from the list")

    def test_ft897_on_a_digirig(self):
        _, rig = self.ft897("COM9", lambda r: cat.find_on_digirig(r, self.attempts, model=cat.FAMILY_SEARCH))
        self.assertEqual((rig["port"], rig["baud"], rig["kind"], rig["card"], rig["guessed"], rig["unsure"]), ("COM9", 4800, "digirig", "Digi", False, True))
        self.assertTrue(all("rts_state=OFF" in c for c in self.commands))
        result, rig = self.ft897("COM1", lambda r: cat.find_on_digirig(r, model=cat.FAMILY_SEARCH))
        self.assertEqual((rig, result["events"][0]["code"]), (None, "digirig_silent_yaesu"))
        _, rig = self.ft897("COM9", lambda r: cat.find_on_digirig(r, model=1035))
        self.assertEqual((rig, self.commands), (None, []), "that one would keep RTS on")

    def test_an_icom_on_the_same_address_is_no_g90(self):
        with mock.patch.object(cat.system, "run", lambda cmd, **_: Result("" if "W" in cmd else "14074000\n")):
            self.assertIsNone(cat.probe(3088, "COM5", 19200, address=0x88)["hz"])
            self.assertEqual(cat.probe(3088, "COM5", 19200, address=0x70)["hz"], 14074000, "older firmware has no ID")


class TestStillOn(unittest.TestCase):
    def test_answers(self):
        for answers, wanted in ((["0\n"], False), (["2\n", "0\n"], False), (["1\n"] * 3, True), ([""], None), (["get_ptt: error\n"], None)):
            with mock.patch.object(cat.time, "sleep"), mock.patch.object(
                    cat.system, "run", side_effect=[mock.Mock(stdout=x) for x in answers]) as run:
                self.assertIs(cat.still_on({"model": 1035, "port": "COM5", "baud": 38400, "handshake": ""}), wanted)
                self.assertEqual(run.call_count, len(answers))


class TestKey(unittest.TestCase):
    RIG = {"model": 3073, "port": "COM3", "baud": 115200, "handshake": ""}

    def key(self, *outputs):
        with mock.patch.object(cat.system, "run", side_effect=list(outputs)) as run:
            with mock.patch.object(cat, "_let_go") as self.let_go:
                return cat.key(self.RIG, 2), [c.args[0] for c in run.call_args_list]

    def test_off_is_part_of_the_same_call(self):
        result, calls = self.key(Result("0.250000\n0.100000\n1\n0\n0.500000\n"))
        self.assertEqual((result["ok"], result["off"]), (True, True))
        self.assertEqual(result["meters"], {"alc": 0.25, "power": 0.1, "set": 0.5})
        self.assertEqual(calls[0][-18:], ["T", "1", "pause", "1", "l", "ALC", "l", "RFPOWER_METER", "pause", "1", "t",
                                          "T", "0", "pause", "1", "t", "l", "RFPOWER"])
        with mock.patch.dict(self.RIG, model=3081 + 7):
            result, calls = self.key(Result("1\n0\n"))
        self.assertNotIn("meters", result, "only transceivers of which we know that they answer")
        self.assertEqual(calls[0][-10:], ["T", "1", "pause", "2", "t", "T", "0", "pause", "1", "t"])

    def test_without_cat_only_rts(self):
        rig = {"model": 0, "port": "/dev/ttyUSB0", "baud": 0, "handshake": "", "ptt": "RTS"}
        self.assertEqual(cat.rigctl_cmd(rig, "T", "1")[1:], ["-m", "1", "-p", "/dev/ttyUSB0", "-P", "RTS", "T", "1"])

    def test_exit_code_0_with_failed_commands(self):
        result, _ = self.key(Result(""), Result("0\n"))
        self.assertEqual((result["ok"], result["off"]), (False, True))

    def test_keeps_trying_to_switch_off(self):
        result, calls = self.key(Result("1\n1\n"), Result("1\n"), Result("0\n"))
        self.assertEqual((result["off"], len(calls)), (True, 3))
        result, calls = self.key(Result("1\n1\n"), *[Result("", 2)] * 3)
        self.assertEqual((result["off"], len(calls)), (False, 4))


class TestMenus(unittest.TestCase):
    def test_data(self):
        for model in (1035, 1037, 1040, 1044, 1049, 1051, 3073, 3081):
            p = menus.profile(model)
            for c in p["checks"]:
                self.assertTrue(profiles.reads_only(c["command"], model), c["name"])
                self.assertTrue(all(c["why"].get(x) for x in menus.LANGUAGES), c["name"])
                self.assertTrue(all(str(g) in c["values"] for g in c.get("good", [])), c["name"])
                self.assertIsInstance(c.get("verified"), bool)
        self.assertIsNone(menus.profile(1))

    def test_sstv_adds_the_menus_for_fm(self):
        ft8 = [c["command"] for c in menus.profile(1035)["checks"]]
        self.assertEqual([c["command"] for c in menus.profile(1035, "sstv", 14230000)["checks"]], ft8)
        self.assertEqual([c["command"] for c in menus.profile(1035, "sstv", 144500000)["checks"]], ft8 + ["EX074", "EX077", "EX075"])
        self.assertTrue(all(c["why"].get(x) for c in menus.profile(1035, "sstv", 144500000)["checks"] for x in menus.LANGUAGES))
        self.assertEqual(menus.profile(3073, "sstv", 14230000), menus.profile(3073))
        self.assertIsNone(menus.profile(1, "sstv"))

    def test_ftdx101(self):
        """The D and the MP have the same menus and buttons. Its answer for the 300 Hz roofing filter is a letter."""
        for application, hz in (("ft8", 14074000), ("sstv", 28680000)):
            self.assertEqual(menus.profile(1040, application, hz)["checks"], menus.profile(1044, application, hz)["checks"])
        self.assertEqual(len(menus.profile(1044, "sstv", 28680000)["checks"]), 12)
        self.assertEqual(menus.knobs(1040), menus.knobs(1044))
        c = next(c for c in menus.knobs(1044) if c["command"] == "RF0")
        for answer, value, text, status in (("RF0A;", 10, "300 Hz", "change"), ("RF07;", 7, "3 kHz", "good"), ("RF06;", 6, "12 kHz", "good")):
            self.assertEqual(menus.text_values(answer, [c]), {"RF0": value})
            self.assertEqual((menus.value_text(c, value), menus.judge(c, value)), (text, status))

    def test_icom_with_and_without_echo(self):
        c = menus.profile(3081)["checks"]
        mod, level = c[0], c[2]
        self.assertEqual(menus.commands([mod, level], 0xA2, False)[1].split()[-1], "11")
        self.assertEqual(menus.commands([mod, level], 0xA2, True)[0].split()[-1], "19")
        stream = bytes.fromhex("FEFEA2E01A050116FD" "FEFEE0A21A05011603FD" "FEFEE0A21A0501130128FD")
        self.assertEqual(menus.icom_values(stream, [mod, level]), {"1A050116": 3, "1A050113": 128})
        self.assertEqual((menus.value_text(level, 128), menus.judge(level, 128), menus.judge(level, 20)), ("50%", "good", "change"))
        self.assertEqual(menus.wanted_text(level), "20-80%")
        self.assertEqual([menus.value_text(level, v) for v in (0, 130, 131, 255)], ["0%", "50%", "51%", "100%"], "rounded down, as on the screen")

    def test_yaesu(self):
        c = {x["command"]: x for x in menus.profile(1035)["checks"]}
        self.assertEqual(menus.text_values("EX0700;\nEX073050;?;", list(c.values())), {"EX070": 0, "EX073": 50})
        self.assertEqual((menus.judge(c["EX070"], 0), menus.value_text(c["EX070"], 0), menus.wanted_text(c["EX070"])), ("change", "MIC", "REAR"))
        self.assertEqual((menus.judge(c["EX073"], 50), menus.judge(c["EX062"], None)), ("info", "unknown"))


class TestAudio(unittest.TestCase):
    def test_level_and_judge(self):
        def sine(amplitude, offset=0):
            return array.array("h", [int(offset + amplitude * math.sin(i / 5)) for i in range(4800)])
        for samples, result in ((sine(0, 500), "nothing"), (sine(5), "soft"), (sine(50), "good"), (sine(32760), "loud")):
            db, _ = audio.level(samples)
            self.assertEqual(audio.judge(db, audio.clipped(samples) / len(samples)), result, db)
        for db, cut_off, fm, result in ((70.4, 0, True, "good"), (70.4, 0, False, "high"), (77, 0, True, "high"), (77, .00001, False, "high"),
                                        (81, 0, False, "loud"), (65, .01, True, "loud"), (10, 0, True, "soft"), (0, 0, True, "nothing")):
            self.assertEqual(audio.judge(db, cut_off, fm), result, (db, cut_off, fm))
        noise = random.Random(1)
        for db, result in ((60, "good"), (77, "high"), (82, "loud")):          # noise, cut off like a sound card does
            samples = [max(-32768, min(32767, int(noise.gauss(0, 10 ** (db / 20))))) for _ in range(48000)]
            self.assertEqual(audio.judge(audio.level(samples)[0], audio.clipped(samples) / len(samples)), result, db)
        self.assertAlmostEqual(audio.level(sine(45))[0], 30, delta=.5)

    def test_pick_device_by_cut_off_name(self):
        apis = [{"name": "MME"}, {"name": "Windows WASAPI"}]

        def d(name, api, i, o):
            return {"name": name, "hostapi": api, "max_input_channels": i, "max_output_channels": o}
        devices = [d("Microfoon (USB Audio CODEC)", 1, 2, 0), d("Microfoon (2- USB Audio CODEC)", 0, 2, 0),
                   d("Luidsprekers (2- USB Audio CODE", 0, 0, 2), d("Microfoon (USB Audio CODEC)", 0, 1, 0)]
        names = {"2- USB Audio CODEC": {"in": "Microfoon (2- USB Audio CODEC)", "out": "Luidsprekers (2- USB Audio CODEC)"},
                 "USB Audio CODEC": {"in": "Microfoon (USB Audio CODEC)"}}
        with mock.patch.object(audio.usb, "WINDOWS", True), mock.patch.object(audio.usb, "_WIN_CARDS", names):
            self.assertEqual(audio.pick_device(devices, apis, "2- USB Audio CODEC", "out"), 2)
            self.assertEqual(audio.pick_device(devices, apis, "USB Audio CODEC", "in"), 3)
            self.assertIsNone(audio.pick_device(devices, apis, "Something else", "in"))

    def test_tone(self):
        t = audio.Tone("x")
        t.table, t.channels = [int(1000 * math.sin(2 * math.pi * i / 32)) for i in range(32)], 2
        out = bytearray(4 * 50)
        t._fill(out, 50)
        samples = array.array("h", bytes(out))
        self.assertEqual((samples[16], samples[17], t.phase), (1000, 1000, 50))

    def test_tone_is_never_long(self):
        t = audio.Tone("x", 1)
        t.table, t.channels = [1000] * 32, 1
        out = bytearray(2 * 72000)
        t._fill(out, 72000)
        samples = array.array("h", bytes(out))
        self.assertEqual((samples[47999], samples[48000], t.phase), (1000, 0, 48000))
        t = audio.Tone("x")
        t.table, t.channels = [1000] * 32, 1
        t.quiet()
        t._fill(out, 72000)
        self.assertEqual((set(out), t.phase), ({0}, 0))

    def test_tone_tells_what_was_played(self):
        t = audio.Tone("x")
        t.table, t.channels, t.name = [0] * 32, 1, "Speakers [MME]"
        t._fill(bytearray(2 * 48000), 48000, None, "underflow")
        self.assertEqual(t.about(), {"device": "Speakers [MME]", "channels": 1, "seconds": 1.0, "gaps": 1})

    def test_meters(self):
        for out, alc, power, chosen in (("0.250000\n0.100000\n1\n0\n0.500000\n", 0.25, 0.1, 0.5),
                                        ("0\n0.0944\n1\n0\n0.15\n", 0, 0.094, 0.15),      # Hamlib 4.7 with a real FT-991A
                                        ("1\n1\n1\n0\n1\n", 1, 1, 1), ("0\n0\n1\n0\n1\n", 0, 0, 1),
                                        ("get_level: error = no\n1e-05\n1\n0\n", None, 0, None)):
            self.assertEqual(cat._answers(out, True), ({"meters": {"alc": alc, "power": power, "set": chosen}}, ["1", "0"]), out)

    def test_meters_do_not_hide_that_it_still_transmits(self):
        self.assertEqual(cat._answers("0\n0\n1\n1\n0\n", True)[1], ["1", "1"])
        self.assertEqual(cat._answers("0\n0\n", True)[1], [])
        self.assertEqual(cat._answers("1\nget_ptt: error = no\n", False), ({}, ["1"]))

    def test_tone_is_as_loud_as_a_program(self):
        """Fldigi sends at -3 dB by default. A much softer tone showed no power on an FT-991A that worked with Fldigi."""
        self.assertAlmostEqual(20 * math.log10(audio.TONE_LEVEL), -3, delta=0.5)


class TestAudioEnhancements(unittest.TestCase):
    CLARITY = {"{9e6136e0-57ab-4949-b57a-3627be142855},100": r"SWD\DRIVERENUM\{96bedf2c-18cb-4a15-b821-5e95ed0fea61}#VocaEffectPack&1&8e13a12&0"}
    IDS = {("CODEC", "in"): "{a}", ("CODEC", "out"): "{b}"}

    def read(self, values, card="CODEC"):
        with mock.patch.object(winsound.usb, "_WIN_ENDPOINTS", self.IDS), mock.patch.object(winsound.sys, "platform", "win32"), \
                mock.patch.object(winsound, "_value", lambda path, name: values.get((path[len(winsound.DEVICES) + 1:], name))), \
                mock.patch.object(winsound, "_values", lambda path: values.get(path[len(winsound.DEVICES) + 1:], {})):
            return winsound.enhancements(card)

    def test_states(self):
        for value, state in (({winsound.DISABLED: 1}, "off"), ({winsound.DISABLED: 0}, "on"), ({}, "default")):
            self.assertEqual(self.read({(r"Capture\{a}", "DeviceState"): 0x10000001, r"Capture\{a}\FxProperties": {**self.CLARITY, **value},
                                        (r"Render\{b}", "DeviceState"): 4}), {"in": state, "out": None})     # out: unplugged

    def test_no_choice_in_windows(self):
        """As read on two computers of Gert: an IC-7300 on 23H2 has no filter on the microphone, a DigiRig on 25H2 has."""
        fx = "{d04e05a6-594b-4fb6-a80d-01af5eed7d1d},"
        speaker = {"{b725f130-47ef-101a-a5f1-02608c9eebac},10": "Microsoft Audio Home Theater Effects", fx + "5": "{C9453E73-8C5C-4463-9984-AF8BAB2F5447}",
                   fx + "3": "{5860E1C5-F95C-4a7a-8EC8-8AEF24F379A1}"}
        active = {(r"Capture\{a}", "DeviceState"): 1, (r"Render\{b}", "DeviceState"): 1}
        self.assertEqual(self.read({**active, r"Render\{b}\FxProperties": speaker}), {"in": None, "out": "default"})
        for values in ({}, {winsound.DISABLED: 0}, {fx + "0": "{x}", fx + "3": "{x}"}, {fx + "5": ""}):
            self.assertIsNone(self.read({**active, r"Capture\{a}\FxProperties": values})["in"], values)

    def test_unknown(self):
        nothing = {"in": None, "out": None}
        self.assertEqual(self.read({}), nothing)
        self.assertEqual(self.read({}, "another card"), nothing)
        with mock.patch.object(winsound, "_state", side_effect=ValueError), mock.patch.object(winsound.sys, "platform", "win32"), \
                mock.patch("builtins.print"):
            self.assertEqual(winsound.enhancements("CODEC"), nothing)
        with mock.patch.object(winsound.sys, "platform", "linux"):
            self.assertEqual(winsound.enhancements("CODEC"), nothing)

    def test_page_of_the_card_itself(self):
        opened, fail = [], []

        def start(page):
            if fail:
                raise OSError(fail.pop())
            opened.append(page)
        with mock.patch.object(winsound.usb, "_WIN_ENDPOINTS", self.IDS), mock.patch.object(winsound.sys, "platform", "win32"), \
                mock.patch.object(winsound, "_value", lambda path, name: 1 if "Capture" in path else 4), \
                mock.patch.object(winsound.os, "startfile", start, create=True), mock.patch("builtins.print"):
            winsound.open_settings("CODEC", "in")
            winsound.open_settings("CODEC", "out")         # unplugged
            fail.append("unknown page")
            winsound.open_settings("CODEC", "in")
        self.assertEqual(opened, ["ms-settings:sound-properties?endpointId={0.0.1.00000000}.{a}", "ms-settings:sound", "ms-settings:sound"])

    @unittest.skipUnless(sys.platform == "win32", "the real registry")
    def test_real_registry(self):
        import winreg
        base = r"Software\RigReady-test"
        for path, name, value in ((r"\Capture\{a}", "DeviceState", 1), (r"\Capture\{a}\FxProperties", winsound.DISABLED, 1), (r"\Render\{b}", "DeviceState", 1)):
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, base + path) as key:
                winreg.SetValueEx(key, name, 0, winreg.REG_DWORD, value)
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, base + r"\Render\{b}\FxProperties") as key:
            winreg.SetValueEx(key, *next((name, 0, winreg.REG_SZ, value) for name, value in self.CLARITY.items()))
        with mock.patch.object(winreg, "HKEY_LOCAL_MACHINE", winreg.HKEY_CURRENT_USER), mock.patch.object(winsound, "DEVICES", base), \
                mock.patch.object(winsound.usb, "_WIN_ENDPOINTS", self.IDS):
            self.assertEqual(winsound.enhancements("CODEC"), {"in": "off", "out": "default"})


if __name__ == "__main__":
    unittest.main()
