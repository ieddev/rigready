"""What ied.nl knows about transceivers: used when it is there, never needed, and never able to write to a transceiver."""

import copy
import http.server
import json
import os
import sys
import tempfile
import threading
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))

import rig_cat as cat  # noqa: E402
import rig_menus as menus  # noqa: E402
import rig_profiles as profiles  # noqa: E402

WHY = {"nl": "a", "en": "b", "de": "c"}


def worked(baud, **more):
    return {"application": "ft8", "platform": "alle", "baud": baud, "handshake": "", "ptt": "CAT", "connection": "",
            "hamlib_min": "", "approved": False, "works": 1, "failed": 0, **more}


def check(command="", **more):
    return {**({"command": command} if command else {}), "name": more.pop("name", command), "verified": True, "why": WHY, **more}


DATA = {"format": 1, "version": 7, "updated": "2026-12-22T15:45:13Z", "transceivers": [
    {"id": 1, "hamlib_model": 1035, "brand": "Yaesu", "model": "FT-991 / FT-991A", "yaesu_id": ["0570", "0670"], "civ_address": "",
     "usb": [{"vid_pid": "10c4:ea70", "name": ""}], "worked": [worked(38400, handshake="none"), worked(19200, approved=True), worked(9600, works=0)],
     "applications": {"ft8": {"checks": [check("EX070", values={"0": "MIC", "1": "REAR"}, good=[1], firmware="2.10"),
                                         check("EX0701", name="this would write"), check(name="by hand", wanted="ON")]}}},
    {"id": 2, "hamlib_model": 3073, "brand": "Icom", "model": "IC-7300", "yaesu_id": [], "civ_address": "94",
     "usb": [{"vid_pid": "10c4:ea60", "name": "IC-7300"}], "worked": [worked(115200, platform="windows")], "applications": {}},
    {"id": 3, "hamlib_model": 3090, "brand": "Icom", "model": "IC-9999", "yaesu_id": [], "civ_address": "B6",
     "usb": [{"vid_pid": "10c4:ea60", "name": "IC-9999"}], "worked": [worked(19200)],
     "applications": {"ft8": {"checks": [check("1A050001", good=[1], values={"1": "USB"})]}}},
    {"id": 4, "hamlib_model": 0, "brand": "Yaesu", "model": "FTM-200D", "yaesu_id": [], "civ_address": "", "usb": [], "worked": [],
     "applications": {"sstv": {"checks": [check(name="67 DATA BAND", wanted="B")]}}},
    {"id": 5, "hamlib_model": 0, "brand": "Test", "model": "New FM", "yaesu_id": [], "civ_address": "", "usb": [], "worked": [],
     "applications": {"sstv": {"checks": [check(name="Mode", wanted="FM")]}}}]}


class TestProfiles(unittest.TestCase):
    def setUp(self):
        self.addCleanup(profiles.forget)
        for table in (cat.MODEL_NAME, cat.SPEEDS, cat.YAESU_ID, cat.ICOM_ADDRESS):
            p = mock.patch.dict(table)
            p.start()
            self.addCleanup(p.stop)
        by_name = list(cat.BY_NAME)
        self.addCleanup(lambda: cat.BY_NAME.__setitem__(slice(None), by_name))

    def test_only_questions(self):
        for model, ok, wrong in ((1035, "EX070", "EX0701"), (1036, "EX0101", "EX01011"), (1051, "EX010413", "EX0104131"),
                                 (3073, "1A050067", "1A05006703"), (1037, "EX075", "EX0751")):
            self.assertTrue(profiles.reads_only(ok, model))
            self.assertFalse(profiles.reads_only(wrong, model))
        for model, command in ((1051, "EX075"), (1035, "EX010413"), (1043, "EX038"), (1035, "TX1"), (3073, "1C0001"), (99999, "EX070"), (1035, "1A050067")):
            self.assertFalse(profiles.reads_only(command, model), command)

    def test_all_built_in_commands_only_ask(self):
        for name in ("ft8", "sstv", "packet"):
            with open(os.path.join(menus.DATA, name + ".json"), encoding="utf-8") as f:
                for t in json.load(f)["transceivers"]:
                    for c in t["checks"]:
                        self.assertTrue(profiles.reads_only(c["command"], t["hamlib_model"]) if "command" in c else c["wanted"], c["name"])
                        self.assertEqual(set(c["why"]), set(menus.LANGUAGES))

    def test_buttons_only_ask(self):
        """One digit more would push the button, and which question is safe differs per model: so list them here in full."""
        yaesu = {"SH0", "NA0", "NR0", "BC0", "BP00", "CO00", "PR0", "PR1", "NB0", "ML0", "VX", "GT0", "PA0", "RA0"}
        icom = {"1A03", "1640", "1641", "1648", "1622", "1645", "1644", "1646", "1612", "1602", "11"}
        for model, commands in ((1035, yaesu), (1037, yaesu), (1049, yaesu - {"PR0", "PR1"}),
                                (1040, yaesu - {"PR0", "PR1"} | {"RF0"}), (1044, yaesu - {"PR0", "PR1"} | {"RF0"}), (3073, icom), (3078, icom - {"1644"}), (3081, icom)):
            knobs = menus.knobs(model)
            self.assertEqual({c["command"] for c in knobs}, commands)
            for c in knobs:
                self.assertEqual(set(c["why"]), set(menus.LANGUAGES))
                self.assertTrue(all(str(g) in c["values"] for g in c.get("good", [])), c["name"])
        fm = menus.knobs(3081, "PKTFM")
        self.assertEqual({c["command"] for c in fm}, {"04", "0F", "11", "1602", "1640", "1641", "1642", "1643", "1645", "1646"})
        self.assertEqual((menus.knobs(3073, "PKTFM"), menus.knobs(3081, "FM")), ([], []))
        self.assertEqual(menus.knobs(1051), [], "its commands are not known yet")

    def test_server_replaces_built_in(self):
        before = menus.profile(3073)
        self.assertTrue(profiles.use(DATA))
        self.assertEqual([c["name"] for c in menus.profile(1035)["checks"]], ["EX070", "by hand"])
        self.assertEqual(menus.profile(3073), before, "the server has nothing for this one")
        self.assertEqual([c["name"] for c in menus.profile(1035, "sstv", 144500000)["checks"]][:2], ["EX070", "by hand"], "SSTV builds on FT8")
        names = {t["name"]: t["checks"] for t in menus.without_cat("SSTV")}
        self.assertEqual((names["Yaesu FTM-200D"][0]["wanted"], names["Test New FM"][0]["wanted"]), ("B", "FM"))
        self.assertEqual({t["name"] for t in menus.without_cat("Packet")}, {"Yaesu FTM-200D", "Baofeng UV-5R", "Quansheng UV-K5"}, "still built in")
        profiles.forget()
        self.assertEqual(len(menus.profile(1035)["checks"]), 4)

    def test_menus_by_hand_next_to_read_ones(self):
        profiles.use(DATA)
        rig = {"model": 1035, "port": "COM3", "baud": 38400, "handshake": "", "hz": 14074000}
        with mock.patch.object(menus.system, "port_busy", return_value=None), \
                mock.patch.object(menus.system, "run", return_value=mock.Mock(returncode=0, stdout="EX0701;", stderr="")) as run:
            result = menus.check(rig)
        self.assertEqual([(c["name"], c["status"], c["wanted"], c["firmware"]) for c in result["checked"]],
                         [("EX070", "good", "REAR", "2.10"), ("by hand", "unknown", "ON", "")])
        self.assertEqual(run.call_args.kwargs["input"], "W EX070; ;\n")

    def test_new_transceiver(self):
        self.assertTrue(profiles.use(DATA))
        self.assertEqual(cat.candidates("usb-Silicon_Labs_CP2102_IC-9999_123"), [3090])
        self.assertEqual((cat.MODEL_NAME[3090], cat.ICOM_ADDRESS[3090], cat.SPEEDS[3090][0]), ("Icom IC-9999", 0xB6, 19200))
        self.assertEqual(menus.profile(3090)["checks"][0]["command"], "1A050001")
        rows = len(cat.BY_NAME)
        profiles.use(DATA)
        self.assertEqual(len(cat.BY_NAME), rows, "again does not add it again")

    def test_what_worked_for_others_comes_first(self):
        profiles.use(DATA)
        cp2105 = "10c4:ea70 Silicon Labs CP2105"
        self.assertEqual(profiles.preferred(cp2105, "linux"), [(cat.YAESU_SEARCH, 19200, ""), (cat.YAESU_SEARCH, 38400, "none")],
                         "never opened as FT-991; what did not work is not there")
        self.assertEqual(profiles.preferred("10c4:ea60 usb-Silicon_Labs_CP2102_IC-7300_0301", "windows"), [(3073, 115200, "")])
        self.assertEqual(profiles.preferred("10c4:ea60 usb-Silicon_Labs_CP2102_IC-7300_0301", "linux"), [])
        self.assertEqual(profiles.preferred("", "linux"), [])

    def test_strange_answers_change_nothing(self):
        profiles.use(DATA)
        broken = copy.deepcopy(DATA)
        broken["transceivers"][0]["applications"]["ft8"]["checks"][0]["good"] = ["x"]
        for data in ({}, [], None, {"format": 2, "transceivers": [1]}, {"format": 1, "transceivers": []}, {"format": 1, "transceivers": [5]}, broken):
            self.assertFalse(profiles.use(data))
        self.assertEqual(profiles.about()["version"], 7)

    def test_fetch_keep_and_offline(self):
        asked = []

        class Server(http.server.BaseHTTPRequestHandler):
            answer = json.dumps(DATA).encode()

            def log_message(self, *_):
                pass

            def do_GET(self):
                asked.append(self.headers.get("If-None-Match"))
                same = asked[-1] == '"spt-7"'
                self.send_response(304 if same else 200)
                self.send_header("ETag", '"spt-7"')
                self.send_header("Content-Length", "0" if same else str(len(self.answer)))
                self.end_headers()
                if not same:
                    self.wfile.write(self.answer)
        server = http.server.HTTPServer(("127.0.0.1", 0), Server)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        path = os.path.join(tempfile.mkdtemp(), "new", "profiles.json")
        with mock.patch.object(profiles, "URL", f"http://127.0.0.1:{server.server_port}/"):
            Server.answer, good = b"<html>maintenance</html>", Server.answer
            self.assertNotIn(profiles.fetch(path, {}), ("new", "same"))
            self.assertFalse(os.path.exists(path))
            Server.answer = good
            self.assertEqual(profiles.fetch(path, {}), "new")
            profiles.forget()
            self.assertEqual(profiles.fetch(path, {}), "same")
            self.assertEqual(profiles.about(), {"version": 7, "updated": "2026-12-22T15:45:13Z"}, "from the file that was kept")
            server.shutdown()
            profiles.forget()
            with mock.patch.object(profiles.urllib.request, "urlopen", side_effect=OSError("offline")):
                self.assertEqual(profiles.fetch(path, {}), "offline")
            self.assertEqual(profiles.about()["version"], 7)
        self.assertEqual(asked, [None, None, '"spt-7"'])

    def test_chip_without_serial_number(self):
        for full, wanted in (("10c4:ea60 usb-Silicon_Labs_CP2102N_IC-9700_13001234_A-if00-port0", "10c4:ea60 Silicon Labs CP2102N IC-9700 A"),
                             ("0403:6001 FTDI FT232R USB UART usb-FTDI_FT232R_USB_UART_A50285BI-if00-port0", "0403:6001 FTDI FT232R USB UART"),
                             ("10c4:ea70 usb-Silicon_Labs_CP2105_00B3C1D2-if00-port0", "10c4:ea70 Silicon Labs CP2105"), ("", "")):
            with mock.patch.object(cat.usb, "usb_id", return_value=full):
                self.assertEqual(cat.usb.chip("x"), wanted)


if __name__ == "__main__":
    unittest.main()
