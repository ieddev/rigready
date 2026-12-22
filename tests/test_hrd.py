"""Ham Radio Deluxe: what we ask, how we judge the answer, and above all that we only ask."""

import os
import socket
import socketserver
import sys
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "common"), HERE]

import rig_hrd as hrd  # noqa: E402
from fake_hrd import FakeHrd  # noqa: E402


class TestHrd(unittest.TestCase):
    def test_what_it_sees(self):
        for options in ({}, {"pieces": True}, {"framed": False}):
            with FakeHrd(**options) as fake:
                found = hrd.status(fake.port, 2)
            self.assertNotIn("error", found, options)
            self.assertEqual((found["radio"], found["hz"], found["mode"], found["data"], found["ptt"]),
                             ("FT-991A", 14074000, "DATA-USB", True, True), options)
            self.assertIn("[1] get frequency", fake.asked)

    def test_only_asks(self):
        with FakeHrd() as fake:
            hrd.status(fake.port, 2)
            connection = hrd.Connection(fake.port, True, 2)
            self.addCleanup(connection.close)
            for command in ("set button-select TX 1", "set frequency-hz 7074000", "SET x"):
                with self.assertRaises(ValueError):
                    connection.ask(command)
        self.assertTrue(all(x.split("] ")[-1].startswith("get ") for x in fake.asked), fake.asked)

    def test_who_can_choose_the_data_mode(self):
        for modes, wsjtx, mshv in (("LSB,USB,DATA-USB", False, False), ("USB,DATA-U", True, True), ("USB,PKT-U", True, False),
                                   ("USB,Data-USB", False, False)):
            with FakeHrd(table={"get dropdown-list {Mode}": modes}) as fake:
                found = hrd.status(fake.port, 2)
            self.assertEqual((hrd.can_set_data(found), hrd.can_set_data(found, True)), (wsjtx, mshv), modes)

    def test_plain_usb_is_not_data(self):
        for mode, data in (("USB", False), ("LSB", False), ("CW-U", False), ("Data-USB", True), ("DATA-U", True), ("USB-D1", True), ("DATA-LSB", False)):
            with FakeHrd(table={"get dropdown-text {Mode}": "Mode: " + mode}) as fake:
                self.assertEqual(hrd.status(fake.port, 2)["data"], data, mode)

    def test_icom_with_a_separate_data_list(self):
        icom = {"get radio": "IC-7300", "get dropdowns": "Mode,Data", "get dropdown-list {Mode}": "LSB,USB,CW",
                "get dropdown-text {Mode}": "Mode: USB", "get dropdown-list {Data}": "Off,,D1-FIL1,D1-FIL2"}
        for data, good in (("D1-FIL1", True), ("Off", False)):
            with FakeHrd(table={**icom, "get dropdown-text {Data}": "Data: " + data}) as fake:
                found = hrd.status(fake.port, 2)
            self.assertEqual((found["data"], hrd.can_set_data(found), hrd.can_set_data(found, True)), (good, True, False))
            self.assertIn("[2] get frequency", fake.asked)

    def test_what_can_go_wrong(self):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))                       # nobody listens there
            self.assertEqual(hrd.status(s.getsockname()[1], 1)["error"], "no_server")
        with FakeHrd(table={"get radio": "", "get radios": ""}) as fake:
            self.assertEqual(hrd.status(fake.port, 1)["error"], "no_rig")
        with FakeHrd(table={"get frequency": "?"}) as fake:
            self.assertEqual(hrd.status(fake.port, 1)["error"], "no_answer")

        class Other(socketserver.BaseRequestHandler):       # another program on that port
            def handle(self):
                self.request.recv(100)
                self.request.sendall(b"HTTP/1.1 400 Bad Request\r\n\r\n")
        with socketserver.ThreadingTCPServer(("127.0.0.1", 0), Other) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            self.assertIn("error", hrd.status(server.server_address[1], 1))
            server.shutdown()

    def test_same_transceiver(self):
        for radio, name, same in (("FT-991", "Yaesu FT-991A", True), ("FT-991A", "Yaesu FT-991", True), ("IC-7300", "Yaesu FT-991A", False)):
            self.assertEqual(hrd.same_radio({"radio": radio}, name), same)


if __name__ == "__main__":
    unittest.main()
