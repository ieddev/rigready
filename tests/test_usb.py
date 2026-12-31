"""Recognising transceivers on USB: Windows with recorded PowerShell output, Linux with a copied /sys tree."""

import json
import os
import sys
import tempfile
import unittest
import uuid
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))

import rig_cat as cat  # noqa: E402
import rig_usb as usb  # noqa: E402

R = "PCIROOT(0)#PCI(1400)#USBROOT(0)"


def port(name, id_, usb_=None, path=""):
    return {"class": "Ports", "name": name, "id": id_, "usb": id_ if usb_ is None else usb_, "path": path}


def sound(name, direction, usb_, path):
    return {"class": "AudioEndpoint", "name": name, "id": "SWD\\MMDEVAPI\\{0.0.%d.00000000}.{%s}" % (direction, str(uuid.uuid5(uuid.NAMESPACE_DNS, name)).upper()), "usb": usb_, "path": path}


IC9700 = [port("Silicon Labs CP210x USB to UART Bridge (COM5)", "USB\\VID_10C4&PID_EA60\\IC-9700 12345678 A", path=R + "#USB(3)#USB(1)"),
          port("Silicon Labs CP210x USB to UART Bridge (COM6)", "USB\\VID_10C4&PID_EA60\\IC-9700 12345678 B", path=R + "#USB(3)#USB(2)"),
          sound("Microfoon (USB Audio CODEC)", 1, "USB\\VID_08BB&PID_2901\\5&1&0&4", R + "#USB(3)#USB(4)"),
          sound("Luidsprekers (USB Audio CODEC)", 0, "USB\\VID_08BB&PID_2901\\5&1&0&4", R + "#USB(3)#USB(4)")]
DIGIRIG = [port("Silicon Labs CP210x USB to UART Bridge (COM11)", "USB\\VID_10C4&PID_EA60\\b2c3d4e5", path=R + "#USB(5)#USB(1)"),
           sound("Microfoon (2- USB PnP Sound Device)", 1, "USB\\VID_0D8C&PID_0012\\6&2&0&2", R + "#USB(5)#USB(2)")]
# As an FT-991A was seen on Windows 11: no USB parent for the ports and the microphone
FT991A = [port("Silicon Labs Dual CP2105 USB to UART Bridge: Enhanced COM Port (COM3)", "USB\\VID_10C4&PID_EA70&MI_00\\8&38DE0271&0&0000", ""),
          port("Silicon Labs Dual CP2105 USB to UART Bridge: Standard COM Port (COM4)", "USB\\VID_10C4&PID_EA70&MI_01\\8&38DE0271&0&0001", ""),
          sound("Microphone (3- USB Audio CODEC)", 1, "", ""),
          sound("Speakers (3- USB Audio CODEC)", 0, "USB\\VID_08BB&PID_29B3\\6&3&0&2", R + "#USB(6)#USB(2)")]
NOT_USB = [sound("Luidsprekers (Realtek(R) Audio)", 0, "", ""), port("Communicatiepoort (COM1)", "ACPI\\PNP0501\\0", "")]
# As the log of a tester on Windows 11 showed it
IC7300MK2 = [port("IC-7300MK2 Serial Port A (CI-V) (COM6)", "USB\\VID_0C26&PID_0052&MI_00\\7&1&0&0000", "USB\\VID_0C26&PID_0052\\IC-7300MK2 12003544", R + "#USB(4)"),
             port("IC-7300MK2 Serial Port B (COM7)", "USB\\VID_0C26&PID_0052&MI_02\\7&1&0&0002", "USB\\VID_0C26&PID_0052\\IC-7300MK2 12003544", R + "#USB(4)"),
             sound("Microphone (USB Audio Device)", 1, "USB\\VID_0C26&PID_0052\\IC-7300MK2 12003544", R + "#USB(4)")]
IC705 = [port("IC-705 Serial Port A (CI-V) (COM8)", "USB\\VID_0C26&PID_0036&MI_00\\7&1&0&0000", "USB\\VID_0C26&PID_0036\\12008004", R + "#USB(2)"),
         port("IC-705 Serial Port B (COM9)", "USB\\VID_0C26&PID_0036&MI_02\\7&1&0&0002", "USB\\VID_0C26&PID_0036\\12008004", R + "#USB(2)"),
         sound("Microfoon (IC-705)", 1, "USB\\VID_0C26&PID_0036\\12008004", R + "#USB(2)")]
ESP32 = [port("USB-serieel apparaat (COM7)", "USB\\VID_303A&PID_1001&MI_00\\1", "USB\\VID_303A&PID_1001\\AA", R + "#USB(9)")]


# Name as seen in the Device Manager of a tester; the numbers are made up, so only the name can tell
HRI200 = [port("HRI-200 Communication device A (COM4)", "USB\\VID_FFFF&PID_0001&MI_00\\7&2&0&0000", "USB\\VID_FFFF&PID_0001\\7&2", R + "#USB(4)#USB(1)"),
          sound("Microfoon (USB Audio Device)", 1, "USB\\VID_0D8C&PID_0001\\6&4&0&2", R + "#USB(4)#USB(2)")]

# Not seen on a real computer: made from the USB descriptors in the firmware (github.com/skuep/AIOC, usb_descriptors.h)
AIOC = [port("USB Serial Device (COM12)", "USB\\VID_1209&PID_7388&MI_04\\7&3&0&0004", "USB\\VID_1209&PID_7388\\1a2b3c4d", R + "#USB(7)"),
        sound("Microfoon (AIOC Audio)", 1, "USB\\VID_1209&PID_7388\\1a2b3c4d", R + "#USB(7)"),
        sound("Luidsprekers (AIOC Audio)", 0, "USB\\VID_1209&PID_7388\\1a2b3c4d", R + "#USB(7)")]


class TestWindows(unittest.TestCase):
    def inventory(self, *devices):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump([x for d in devices for x in d], f)
        self.addCleanup(os.unlink, f.name)
        for name, value in (("WIN_JSON", f.name), ("WINDOWS", True)):
            p = mock.patch.object(usb, name, value)
            p.start()
            self.addCleanup(p.stop)
        return usb.inventory()

    def test_ic9700_and_digirig(self):
        groups = {g["kind"]: g for g in self.inventory(IC9700, DIGIRIG, NOT_USB)}
        self.assertEqual(sorted(groups), ["com", "digirig", "icom"])
        g = groups["icom"]
        self.assertEqual((g["name"], g["card"], [p for p, _ in g["ports"]]), ("Icom IC-9700", "USB Audio CODEC", ["COM5", "COM6"]))
        self.assertEqual(usb.sound_names(g["card"]), {"in": "Microfoon (USB Audio CODEC)", "out": "Luidsprekers (USB Audio CODEC)"})
        self.assertRegex(usb.endpoint(g["card"], "in"), r"^\{[0-9a-f-]+\}$")
        self.assertNotEqual(usb.endpoint(g["card"], "in"), usb.endpoint(g["card"], "out"))
        self.assertEqual(usb.endpoint("something else", "in"), "")
        self.assertEqual(usb.cat_ports(groups["digirig"]), [])
        self.assertEqual(cat.candidates(usb.name("COM5"), "icom"), [3081])

    def test_ft991a_without_parents(self):
        groups = self.inventory(FT991A, NOT_USB)
        self.assertEqual([g["kind"] for g in groups], ["yaesu", "com"], "COM1 must not disturb the guess")
        g = groups[0]
        self.assertEqual((g["kind"], g["card"], g["guessed"]), ("yaesu", "3- USB Audio CODEC", True))
        self.assertEqual(dict(g["ports"]), {"COM3": "yaesu", "COM4": "ptt"})
        self.assertEqual(cat.candidates(usb.name("COM3"), "yaesu")[0], cat.YAESU_SEARCH)
        self.assertEqual(cat.candidates(usb.name("COM4"), "ptt"), [], "opening the PTT port could transmit")
        self.assertEqual(usb.sound_names(g["card"])["in"], "Microphone (3- USB Audio CODEC)")

    def test_ic705_is_one_device(self):
        g = self.inventory(IC705)[0]
        self.assertEqual((g["kind"], g["name"], g["card"], [usb.port_letter(usb.name(p)) for p, _ in g["ports"]]),
                         ("icom", "Icom IC-705", "IC-705", ["A", "B"]))

    def test_ic7300mk2_is_no_ic7300(self):
        g = self.inventory(IC7300MK2)[0]
        ports = [p for p, _ in g["ports"]]
        self.assertEqual((g["kind"], g["name"], g["card"], [usb.port_letter(usb.name(p)) for p in ports]),
                         ("icom", "Icom IC-7300MK2", "USB Audio Device", ["A", "B"]))
        self.assertEqual([cat.candidates(usb.name(p), "icom") for p in ports], [[3094], [3094]])
        self.assertTrue(cat._same_rig(*ports), "found on port A, then port B stays closed")
        self.assertEqual(cat.candidates("usb-Silicon_Labs_CP2102_USB_to_UART_IC-7300_03001234-if00-port0"), [3073])

    def test_aioc_is_never_searched(self):
        """Every attempt would key the handheld for a moment. The owner may have given it another USB number."""
        other_number = [dict(x, id=x["id"].replace("1209", "0D8C").replace("7388", "000C"), usb="USB\\VID_0D8C&PID_000C\\1a2b3c4d") for x in AIOC]
        for aioc in (AIOC, other_number):
            groups = {g["kind"]: g for g in self.inventory(aioc, IC9700, NOT_USB)}
            self.assertEqual(sorted(groups), ["aioc", "com", "icom"])
            g = groups["aioc"]
            self.assertEqual((g["card"], g["ports"], usb.cat_ports(g)), ("AIOC Audio", [("COM12", "aioc")], []))
            self.assertEqual(usb.sound_names(g["card"]), {"in": "Microfoon (AIOC Audio)", "out": "Luidsprekers (AIOC Audio)"})
            attempts = []
            self.assertEqual(cat.search(g["ports"], attempts=attempts), ([], []))
            self.assertEqual([x["result"] for x in attempts], ["skipped_no_cat"])
        rig = cat.without_cat({"rigs": [], "groups": [g]}, "Quansheng UV-K5")
        self.assertEqual((rig["ptt"], rig["kind"], cat.no_cat(rig)), ("DTR", "aioc", True))
        self.assertEqual(cat.rigctl_cmd(rig, "T", "1")[1:], ["-m", "1", "-p", "\\\\.\\COM12", "-P", "DTR", "T", "1"])

    def test_hri200_is_never_opened(self):
        """WIRES-X: this box controls another transceiver, and with it connected the search never ended."""
        known_chip = [dict(HRI200[0], id="USB\\VID_10C4&PID_EA60\\1", usb="USB\\VID_10C4&PID_EA60\\1")]
        for hri in (HRI200, HRI200[:1], known_chip):
            groups = self.inventory(hri, IC9700)
            g = next(g for g in groups if ("COM4", "other") in g["ports"])
            self.assertEqual((g["kind"], g["name"], g["ports"]), ("other", "Yaesu HRI-200 (WIRES-X)", [("COM4", "other")]))
            self.assertEqual(cat.candidates(usb.name("COM4"), "other"), [])

    def test_lists_for_choosing_by_hand(self):
        self.inventory(IC9700, DIGIRIG, ESP32, NOT_USB)
        self.assertEqual(usb.all_ports(), ["COM5", "COM6", "COM7", "COM11"], "also what cannot be a transceiver, not COM1")
        self.assertEqual([cid for _, cid, _ in usb.all_cards()], ["USB Audio CODEC", "2- USB PnP Sound Device"])
        self.assertIn("ACPI\\PNP0501\\0", [x["id"] for x in usb.raw()["devices"]], "the log has everything")

    def test_port_inside_the_computer(self):
        """An FTDX1200 on COM1, with a SignaLink for the sound. Bluetooth, AMT and virtual ports stay closed."""
        signalink = [sound("Line (USB Audio CODEC)", 1, "USB\\VID_08BB&PID_2904\\5", R + "#USB(2)")]
        others = [port("Standard Serial over Bluetooth link (COM4)", "BTHENUM\\{00001101}\\7", ""), port("com0com (COM9)", "COM0COM\\PORT\\CNCA0", ""),
                  port("Intel(R) Active Management Technology - SOL (COM3)", "PCI\\VEN_8086&DEV_A13D\\3", "")]
        groups = self.inventory(signalink, NOT_USB, others)
        self.assertEqual([(g["kind"], g["ports"]) for g in groups], [("sound", []), ("com", [("COM1", "com")])])
        self.assertEqual(usb.skipped_ports(), {"COM3": "PCI", "COM4": "BTHENUM", "COM9": "COM0COM"})
        self.assertEqual(usb.virtual_ports(), ["COM9"], "not Bluetooth, nor the port of Intel AMT")
        self.assertEqual(cat.candidates("COM1", "com")[0], cat.YAESU_SEARCH)

        def probe(model, port, baud, handshake="", **_):
            hz = 14074000 if (port, model, baud) == ("COM1", cat.YAESU_SEARCH, 38400) else None
            return {"model": 1034 if hz else model, "name": "Yaesu FTDX1200", "port": port, "baud": baud, "handshake": handshake, "hz": hz,
                    "result": "found" if hz else "silent", "detail": ""}
        with mock.patch.object(cat, "probe", side_effect=probe), mock.patch.object(cat.system, "port_busy", return_value=None):
            rig = cat.find()["rigs"][0]
        self.assertEqual((rig["port"], rig["model"], rig["card"], rig["guessed"]), ("COM1", 1034, "USB Audio CODEC", True))

    def test_windows_is_not_asked_again_and_again(self):
        answers = [IC9700, None, DIGIRIG]
        with mock.patch.multiple(usb, WINDOWS=True, _WIN_LAST={}), \
                mock.patch.object(usb, "_ask_windows", side_effect=answers) as ask:
            for _ in range(3):
                self.assertEqual(usb.all_ports(), ["COM5", "COM6"])
            self.assertEqual(ask.call_count, 1)
            self.assertEqual(usb.all_ports(fresh=True), ["COM5", "COM6"], "PowerShell failed: the last answer")
            self.assertEqual([g["kind"] for g in usb.inventory()], ["digirig"], "searching always asks again")
            self.assertEqual((usb.all_ports(), ask.call_count), (["COM11"], 3))

    def test_microcontroller_is_skipped(self):
        self.assertEqual(self.inventory(ESP32)[0]["kind"], "other")
        attempts = []
        self.assertEqual(cat.search([("COM7", "other")], attempts=attempts), ([], []))
        self.assertEqual(attempts[0]["result"], "skipped_no_cat")


class TestLinux(unittest.TestCase):
    def test_ic7300_behind_hub(self):
        root = tempfile.mkdtemp()

        def link(target, *name):
            if sys.platform == "win32":                      # no ':' in file names there; it only marks the interface
                target = target.replace(":", "_")
            os.makedirs(os.path.join(root, target), exist_ok=True)
            os.makedirs(os.path.join(root, *name[:-1]), exist_ok=True)
            os.symlink(os.path.join(root, target), os.path.join(root, *name))
        link("devices/usb1/1-1/1-1.2/1-1.2:1.0", "class", "sound", "card1", "device")
        link("devices/usb1/1-1/1-1.1/1-1.1:1.0/ttyUSB0", "class", "tty", "ttyUSB0", "device")
        os.makedirs(root + "/by-id")
        open(root + "/ttyUSB0", "w").close()
        os.symlink(root + "/ttyUSB0", root + "/by-id/usb-Silicon_Labs_CP2102_USB_to_UART_Bridge_Controller_IC-7300_0123456-if00-port0")
        with open(root + "/cards", "w") as f:
            f.write(" 0 [PCH            ]: HDA-Intel - HDA Intel PCH\n                      HDA Intel PCH at 0xf7\n"
                    " 1 [CODEC          ]: USB-Audio - USB Audio CODEC\n                      Burr-Brown from TI USB Audio CODEC\n"
                    " 2 [HDMI           ]: HDA-Intel - HDA ATI HDMI\n                      HDA ATI HDMI at 0xf8\n")
        for folder in ("card0/pcm0c", "card0/pcm0p", "card1/pcm0c", "card1/pcm0p", "card2/pcm3p"):
            os.makedirs(os.path.join(root, folder))
        with mock.patch.multiple(usb, WINDOWS=False, SYS=root, SERIAL_BY_ID=root + "/by-id", ASOUND_CARDS=root + "/cards"):
            groups, inside = usb.inventory(), usb.builtin_groups()
            ports, cards, raw = usb.all_ports(), usb.all_cards(), usb.raw()
        self.assertEqual([(g["kind"], g["card"], g["ports"]) for g in inside], [("builtin", "PCH", [])], "not USB, not HDMI")
        self.assertEqual([(g["kind"], g["name"], g["card"], len(g["ports"])) for g in groups], [("icom", "Icom IC-7300", "CODEC", 1)])
        self.assertEqual(usb.card_label("CODEC"), "USB Audio CODEC")
        self.assertEqual((ports, [c[:2] for c in cards]), ([groups[0]["ports"][0][0]], [(0, "PCH"), (1, "CODEC"), (2, "HDMI")]))
        self.assertEqual([(c["id"], bool(c["usb"])) for c in raw["cards"]], [("PCH", False), ("CODEC", True), ("HDMI", False)])
        self.assertEqual([p["port"] for p in raw["ports"]], ports)
        if sys.platform != "win32":
            self.assertEqual(usb.short_port(groups[0]["ports"][0][0]), "ttyUSB0")

    def test_aioc(self):
        root = tempfile.mkdtemp()
        device = os.path.join(root, "devices", "usb1", "1-3")
        for interface, *name in (("1-3:1.0", "class", "sound", "card1"), ("1-3:1.4", "class", "tty", "ttyACM0")):
            where = os.path.join(device, interface if sys.platform != "win32" else interface.replace(":", "_"))
            os.makedirs(where)
            os.makedirs(os.path.join(root, *name))
            os.symlink(where, os.path.join(root, *name, "device"))
        os.makedirs(root + "/by-id")
        open(root + "/ttyACM0", "w").close()
        os.symlink(root + "/ttyACM0", root + "/by-id/usb-AIOC_All-In-One-Cable_1a2b3c4d-if04")
        with open(root + "/cards", "w") as f:
            f.write(" 1 [AllInOneCable  ]: USB-Audio - All-In-One-Cable\n                      AIOC All-In-One-Cable at usb-0000:00:14.0-3, full speed\n")
        with mock.patch.multiple(usb, WINDOWS=False, SYS=root, SERIAL_BY_ID=root + "/by-id", ASOUND_CARDS=root + "/cards"):
            groups = usb.inventory()
        self.assertEqual([(g["kind"], g["card"], [k for _, k in g["ports"]]) for g in groups], [("aioc", "AllInOneCable", ["aioc"])])


if __name__ == "__main__":
    unittest.main()
