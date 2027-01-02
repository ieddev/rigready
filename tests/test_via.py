"""A transceiver that flrig or a program like CAT4OM shares: with a simulated flrig, and with the real rigctld if it is there."""

import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import unittest
from unittest import mock
from xmlrpc.server import SimpleXMLRPCRequestHandler, SimpleXMLRPCServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))

import rig_cat as cat  # noqa: E402
import rig_menus as menus  # noqa: E402
import rig_via as via  # noqa: E402

GROUPS = [{"card": "2- USB Audio CODEC", "kind": "icom", "name": "IC-7300", "guessed": False, "ports": [("COM12", "icom")]},
          {"card": "3- USB Audio CODEC", "kind": "sound", "name": "", "guessed": False, "ports": []}]
NAMES = {"2- USB Audio CODEC": {"in": "IC-7300 Microphone (2- USB Audio CODEC)"}, "3- USB Audio CODEC": {"in": "FT-897 Microphone (3- USB Audio CODEC)"}}


class Handler(SimpleXMLRPCRequestHandler):
    rpc_paths = ()                                         # flrig does not look at the path


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class TestVia(unittest.TestCase):
    def setUp(self):
        for patch in (mock.patch.object(via.usb, "inventory", lambda: [dict(g) for g in GROUPS]), mock.patch.object(via.usb, "builtin_groups", lambda: []),
                      mock.patch.object(via.usb, "WINDOWS", True), mock.patch.dict(via.usb._WIN_CARDS, NAMES)):
            patch.start()
            self.addCleanup(patch.stop)

    def flrig(self, **answers):
        server = SimpleXMLRPCServer(("127.0.0.1", 0), Handler, logRequests=False)
        for name, answer in answers.items():
            server.register_function(lambda answer=answer: answer, "rig." + name)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(lambda: (server.shutdown(), server.server_close()))
        return server.server_address[1]

    def test_names(self):
        for flrig, model, name in (("FT-897D", 1043, "Yaesu FT-897D"), ("FT-857D", 1022, "Yaesu FT-857"), ("FT-818ND", 1041, "Yaesu FT-818"),
                                   ("FT-991A", 1035, "Yaesu FT-991A"), ("FTdx101MP", 1044, "Yaesu FTDX101MP"), ("IC-7300", 3073, "Icom IC-7300"),
                                   ("Xiegu-G90", cat.G90, "Xiegu G90"), ("TS-590SG", 0, "Kenwood TS-590SG"), ("K3", 0, "K3")):
            self.assertEqual(via.known(flrig), (model, name))

    def test_flrig(self):
        port = self.flrig(get_xcvr="FT-897D", get_mode="PKT")
        with mock.patch.object(cat, "status", return_value={"hz": 14074000, "mode": "PKTUSB"}):
            result = via.find("flrig", port)
        rig = result["rigs"][0]
        self.assertEqual((rig["model"], rig["name"], rig["card"], rig["unsure"]), (1043, "Yaesu FT-897D", "3- USB Audio CODEC", False))
        self.assertTrue(via.is_pkt(rig), "FM, whatever Hamlib makes of it")
        self.assertFalse(via.is_pkt(dict(rig, model=3073)))
        self.assertEqual(cat.rigctl_cmd(rig, "T", "1")[1:], ["-m", "4", "-r", f"127.0.0.1:{port}", "T", "1"])
        checked = menus.check(rig)
        self.assertEqual((checked["by_hand"], {c["status"] for c in checked["checked"]}), (True, {"unknown"}))

    def test_menus_of_an_icom_by_hand(self):
        with mock.patch.object(menus, "read_values") as read:
            result = menus.check({"model": 3073, "name": "Icom IC-7300", "via": "flrig", "port": "127.0.0.1:1"})
        read.assert_not_called()
        self.assertIn(("DATA MOD", "USB"), [(c["name"], c["wanted"]) for c in result["checked"]])

    def test_no_connection(self):
        self.assertEqual(via.find("flrig", free_port())["events"][0]["code"], "via_closed")
        self.assertEqual(via.find("flrig", self.flrig(get_xcvr="NONE"))["events"][0]["code"], "via_no_rig")
        with mock.patch.object(cat, "status", return_value={"error": "no_answer", "detail": "x"}):
            self.assertEqual(via.find("flrig", self.flrig(get_xcvr="IC-7300"))["events"][0]["code"], "via_no_rig")
        with self.assertRaises(ValueError):
            via.flrig(1, "rig.set_ptt")

    @unittest.skipUnless(shutil.which("rigctl") and shutil.which("rigctld") and sys.platform != "win32", "Hamlib is not installed")
    def test_rigctld(self):
        """CAT4OM answers like rigctld. So with the real one, and a simulated FT-897 behind it."""
        fake = subprocess.Popen([sys.executable, os.path.join(HERE, "fake_rig.py"), "ft897"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        port = free_port()
        daemon = subprocess.Popen(["rigctld", "-m", "1023", "-r", fake.stdout.readline().strip(), "-s", "9600", "-C", "serial_handshake=None",
                                   "-T", "127.0.0.1", "-t", str(port)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.addCleanup(lambda: [(p.kill(), p.wait()) for p in (daemon, fake)] and (fake.stdout.close(), fake.stderr.close()))
        for _ in range(50):
            with socket.socket() as s:
                if not s.connect_ex(("127.0.0.1", port)):
                    break
            time.sleep(0.1)
        rig = via.find("cat4om", port)["rigs"][0]
        self.assertEqual((rig["hz"], rig["unsure"], rig["card"]), (14074000, True, "2- USB Audio CODEC"))
        rig.update(model=1023, name="Yaesu FT-897", unsure=False)
        self.assertEqual(cat.status(rig), {"hz": 14074000, "mode": "PKTUSB"})
        k = cat.key(rig, 1)
        self.assertEqual((k["ok"], k["off"]), (True, True), k)
        fake.kill()
        self.assertEqual([x for x in fake.stderr.read().splitlines() if x.startswith("PTT")][-2:], ["PTT 1", "PTT 0"])


if __name__ == "__main__":
    unittest.main()
