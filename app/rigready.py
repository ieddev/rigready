#!/usr/bin/env python3
"""
rigready.py - start RigReady: the web server of rr_web.py on this computer, shown in its own window (pywebview; Windows:
Edge WebView2, Linux: GTK WebKit or Qt).

    python3 app/rigready.py                  own window, or the browser if pywebview is missing
    python3 app/rigready.py --browser        in the browser
    python3 app/rigready.py --demo ft991a    with a simulated transceiver (also: ic7300, ic7300mk2, ic9700, ic7610, ft710, ftdx101, ftdx1200, g90, digirig, aioc, microham, busy, none)
    python3 app/rigready.py --server         only the server; prints the address (for tests)
"""

import argparse
import faulthandler
import os
import sys
import threading
import time
import traceback
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "common")]

import rig_https  # noqa: E402
import rr_backend  # noqa: E402
import rr_text  # noqa: E402
import rr_web  # noqa: E402
from rr_wizard import Wizard  # noqa: E402

WIDTH, HEIGHT = 1280, 940   # of the page in the window: step 1 fits in it. Less on a smaller screen
TITLE = 40                  # pixels for the title bar
BROWSER_GONE = 180          # seconds without a sign of life from the page (browsers slow down hidden tabs to 1x/minute)


def log_to_file():
    """The Windows program has no console: write to rigready.log in the data folder, also hard crashes."""
    if sys.stdout is not None and sys.stderr is not None:
        return
    try:
        os.makedirs(rr_web.data_folder(), exist_ok=True)
        path = os.path.join(rr_web.data_folder(), "rigready.log")
        too_big = os.path.exists(path) and os.path.getsize(path) > 1_000_000
        f = open(path, "w" if too_big else "a", encoding="utf-8", buffering=1)
        faulthandler.enable(file=f)
    except OSError:
        f = open(os.devnull, "w")
    sys.stdout = sys.stdout or f
    sys.stderr = sys.stderr or f


def version():
    for path in (os.path.join(rr_text.BASE, "version.txt"), os.path.join(HERE, "..", "install", "version.txt")):
        try:
            with open(path, encoding="utf-8") as f:
                return f.read().strip()
        except OSError:
            pass
    return "test"


class WindowApi:
    """For the page in the window: open a link in the real browser."""

    def extern(self, url):
        return str(url).startswith("https://") and webbrowser.open(str(url))


def place_linux():
    """Linux: {width, height, x, y} that fits on the main screen without its panels, in the middle. {} if GTK cannot tell.
    Under Wayland a program may not choose its own place: there x and y do nothing and the desktop decides."""
    try:
        import gi
        gi.require_version("Gtk", "3.0")
        gi.require_version("Gdk", "3.0")
        from gi.repository import Gdk, Gtk  # noqa: F401 (Gtk makes the connection with the screen)
        display = Gdk.Display.get_default()
        first = display.get_monitor(0)
        monitor = display.get_primary_monitor() or first
        work, whole, origin = monitor.get_workarea(), monitor.get_geometry(), first.get_geometry()
        return fit((work.x - origin.x, work.y - origin.y, work.width, work.height), work.height == whole.height)
    except Exception as error:                             # no GTK 3 (then pywebview uses Qt), or no screen
        print(f"screen: {error}", flush=True)
        return {}


def fit(work, panel_unknown=False):
    """The window in the work area (x, y, width, height). The title bar comes on top of the height that we ask for."""
    x, y, w, h = work
    width = min(WIDTH, w)
    height = min(HEIGHT, h - TITLE - (50 if panel_unknown else 0))
    return {"width": width, "height": height, "x": x + (w - width) // 2, "y": y + max(0, h - height - TITLE) // 2}


def centre(window, move=True):
    """Windows: put the window in the middle of its screen, never larger than that screen. pywebview (6.2) asks for this
    too late, so Windows picks a place itself; on Linux it does work. Returns the place found: (left, right, top, bottom
    margin) in pixels."""
    import ctypes
    from ctypes import wintypes

    class MonitorInfo(ctypes.Structure):
        _fields_ = [("size", wintypes.DWORD), ("all", wintypes.RECT), ("work", wintypes.RECT), ("flags", wintypes.DWORD)]
    user32 = ctypes.WinDLL("user32")
    user32.MonitorFromWindow.restype = wintypes.HANDLE
    user32.MonitorFromWindow.argtypes = [wintypes.HWND, wintypes.DWORD]
    user32.GetMonitorInfoW.argtypes = [wintypes.HANDLE, ctypes.POINTER(MonitorInfo)]
    user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, *[ctypes.c_int] * 4, wintypes.UINT]
    hwnd = window.native.Handle.ToInt64()
    info, now = MonitorInfo(size=ctypes.sizeof(MonitorInfo)), wintypes.RECT()
    user32.GetMonitorInfoW(user32.MonitorFromWindow(hwnd, 2), ctypes.byref(info))      # 2 = the nearest screen
    user32.GetWindowRect(hwnd, ctypes.byref(now))
    work = info.work                                       # without the taskbar
    if move:
        w, h = min(now.right - now.left, work.right - work.left), min(now.bottom - now.top, work.bottom - work.top)
        user32.SetWindowPos(hwnd, None, (work.left + work.right - w) // 2, (work.top + work.bottom - h) // 2, w, h, 0x14)
        user32.GetWindowRect(hwnd, ctypes.byref(now))      # 0x14 = keep the order, do not activate
    return now.left - work.left, work.right - now.right, now.top - work.top, work.bottom - now.bottom


def in_window(address, app):
    """Show the window until it is closed. False if this computer cannot show one."""
    try:
        import webview
    except Exception as error:                             # not installed, or its GTK/Qt part is missing
        print(f"pywebview: {error}", flush=True)
        return False
    if hasattr(webview, "settings"):
        webview.settings["ALLOW_DOWNLOADS"] = True         # 'Save as file' of a message
    shown = []
    test = os.environ.get("RIGREADY_WINDOWTEST")           # GitHub Actions: write the title to this file and close
    try:
        size = {"width": WIDTH, "height": HEIGHT + (TITLE if sys.platform == "win32" else 0),      # there centre() makes it fit
                **(place_linux() if sys.platform.startswith("linux") else {})}
        window = webview.create_window("RigReady", address, min_size=(420, 520), text_select=True, js_api=WindowApi(), **size)

        def loaded():
            if test and not shown:
                try:                                       # the title, and whether links can reach the real browser
                    line = window.evaluate_js("'ok ' + document.title + ' bridge ' + typeof window.pywebview.api.extern")
                    if sys.platform == "win32":
                        left, right, top, bottom = centre(window, move=False)
                        middle = abs(left - right) < 3 and abs(top - bottom) < 3 and min(left, top) >= 0
                        line += f" {'centred' if middle else 'NOT CENTRED'} {left, right, top, bottom}"
                except Exception as error:
                    line = f"FAIL {error!r}"
                with open(test, "w", encoding="utf-8") as f:
                    f.write(f"{line}\n")
                threading.Timer(1, window.destroy).start()
            shown.append(1)
        window.events.loaded += loaded
        if sys.platform == "win32":
            window.events.before_show += lambda: centre(window) and None
        app.window = True
        webview.start()
    except Exception:
        traceback.print_exc()
    app.window = False                                     # closed, or the browser takes over
    return bool(shown)


def selftest(path):
    """GitHub Actions (RIGREADY_SELFTEST=<file>): is everything in the Windows program? Lines with ok or FAIL."""
    import rig_audio
    import rig_cat
    import rig_menus
    import rig_usb
    lines = [f"{'ok' if ok else 'FAIL'} {name}: {what}" for name, ok, what in (
        ("Hamlib", rig_cat.hamlib_version(), f"{rig_cat.hamlib_version()} {rig_cat.RIGCTL}"),
        ("sound", rig_audio.available(), "PortAudio"),
        ("menus", rig_menus.profile(3073), "data/ft8.json"),
        ("style", os.path.isfile(os.path.join(rr_web.STATIC, "rigready.css")), rr_web.STATIC),
        ("USB", True, str(rig_usb.inventory())),
        ("version", version() != "test", version()))]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return 1 if any(x.startswith("FAIL") for x in lines) else 0


def main():
    log_to_file()
    if os.environ.get("RIGREADY_SELFTEST"):
        return selftest(os.environ["RIGREADY_SELFTEST"])
    p = argparse.ArgumentParser(prog="rigready")
    p.add_argument("--browser", action="store_true")
    p.add_argument("--server", action="store_true")
    p.add_argument("--demo", nargs="?", const="ft991a", choices=["ft991a", "ic7300", "ic7300mk2", "ic9700", "ic7610", "ft897", "ft710", "ftdx101", "ftdx1200", "g90", "digirig", "aioc", "microham", "busy", "none"])
    p.add_argument("--port", type=int, default=0)
    args = p.parse_args()
    rig_https.install()
    wizard = Wizard(rr_backend.Demo(args.demo) if args.demo else rr_backend.Backend())
    app = rr_web.App(wizard, version())
    if not args.demo:
        app.start_background()
    server = rr_web.make_server(app, args.port)
    address = f"http://127.0.0.1:{server.server_port}/"
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} RigReady {app.version} {address}", flush=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        if args.server:
            threading.Event().wait()
        elif args.browser or not in_window(address, app):
            webbrowser.open(address)
            app.last_seen = time.time()
            while wizard.busy() or time.time() - app.last_seen < BROWSER_GONE:
                time.sleep(2)
    except KeyboardInterrupt:
        pass
    wizard.closing = True                                  # stops searching; a running transmit test finishes first
    return 0


if __name__ == "__main__":
    sys.exit(main())
