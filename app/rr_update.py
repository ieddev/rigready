"""
rr_update.py - is there a newer RigReady on GitHub, and install it. Looks a moment after starting and then once a day;
without internet nothing happens. Only for an installed RigReady: Windows (the installer) or Linux (the .deb). It installs
only after the user clicks, and only the file GitHub gives the checksum of. No texts for the user, only codes.
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request

import rig_https
import rig_system as system

REPO = "ieddev/rigready"
RELEASES = f"https://api.github.com/repos/{REPO}/releases?per_page=30"
FILES = f"https://github.com/{REPO}/releases/download/"
AGENT = "RigReady-update (+https://github.com/ieddev/rigready)"
DEB_FOLDER = "/usr/share/rigready"
FIRST, DAY, AGAIN = 3, 24 * 3600, 3600             # seconds: after starting, after that, and after a check that failed


class Failed(Exception):
    """code: the last part of a text key update.*; detail: what the computer said."""

    def __init__(self, code, detail=""):
        super().__init__(detail)
        self.code, self.detail = code, detail


def kind():
    """'.exe' or '.deb': what this installation is updated with. '' = by hand (source code, or Windows in Wine)."""
    if sys.platform == "win32":
        return ".exe" if getattr(sys, "frozen", False) and not system.in_wine() else ""
    return ".deb" if os.path.abspath(__file__).startswith(DEB_FOLDER + "/") else ""


def number(text):
    """'v0.3.1' -> (0, 3, 1, 1). A test version comes before the version itself: '0.3.1-test.5' -> (0, 3, 1, 0)."""
    m = re.match(r"v?(\d+)(?:\.(\d+))?(?:\.(\d+))?(.*)", text or "")
    return (*(int(x or 0) for x in m.groups()[:3]), 0 if m.group(4) else 1) if m else (0, 0, 0, 0)


def get(url, timeout=15):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENT}), timeout=timeout)


class Update:
    def __init__(self, version, ending=None):
        self.version = version
        self.ending = kind() if ending is None else ending
        self.new = None                                    # {version, url, name, size, sha256} of a newer version
        self.later = ""                                    # the version for which the user clicked Later
        self.error = None                                  # Failed of the last attempt to install

    def check(self):
        """Look at GitHub. Returns self.new. All releases count: 'latest' would skip the ones marked as test version."""
        with get(RELEASES) as r:
            releases = json.loads(r.read().decode())
        best = None
        for release in releases:
            tag = str(release.get("tag_name", ""))
            file = next((a for a in release.get("assets", []) if a["name"].lower().endswith(self.ending)
                         and a["browser_download_url"].startswith(FILES)
                         and str(a.get("digest") or "").startswith("sha256:")), None)
            if release.get("draft") or not file or number(tag) <= number(best["version"] if best else self.version):
                continue
            best = {"version": tag.lstrip("v"), "url": file["browser_download_url"], "name": os.path.basename(file["name"]),
                    "size": file.get("size") or 0, "sha256": file["digest"][7:].lower()}
        self.new = best
        return best

    def start(self):
        """Check by itself, in the background."""
        def rounds():
            time.sleep(FIRST)
            while True:
                try:
                    self.check()
                    wait = DAY
                except Exception as error:                 # no internet, or GitHub says no: try again later
                    print(f"update check: {error}", flush=True)
                    wait = AGAIN
                time.sleep(wait)
        if self.ending:
            threading.Thread(target=rounds, daemon=True, name="update").start()

    def download(self, progress):
        """Get the file and compare its checksum. Returns its path; progress(part 0..1)."""
        new = self.new
        folder = tempfile.mkdtemp(prefix="rigready-")
        path = os.path.join(folder, new["name"])
        seen, done = hashlib.sha256(), 0
        try:
            with get(new["url"], 60) as r, open(path, "wb") as f:
                while block := r.read(1 << 16):
                    f.write(block)
                    seen.update(block)
                    done += len(block)
                    progress(min(1, done / new["size"]) if new["size"] else 0)
        except OSError as error:
            shutil.rmtree(folder, ignore_errors=True)
            raise Failed("no_cert" if rig_https.is_certificate(error) else "no_download", str(error)) from error
        if seen.hexdigest() != new["sha256"]:
            shutil.rmtree(folder, ignore_errors=True)
            raise Failed("damaged", f"{new['name']}: {done} bytes")
        return path

    def install(self, progress, closing):
        """Download, install and start again; does not return if that works. closing(): called when that is about to happen."""
        self.error = None
        try:
            path = self.download(progress)
            if self.ending == ".exe":
                closing()
                time.sleep(2)                              # the page can still show what happens
                os.startfile(path)                         # the installer closes and starts RigReady
                os._exit(0)
            install_deb(path)
            closing()
            time.sleep(2)
            os.execv("/usr/bin/rigready", ["/usr/bin/rigready", *(x for x in sys.argv[1:] if x == "--browser")])      # never the example
        except Failed as error:
            self.error = error
        except OSError as error:
            self.error = Failed("failed", str(error))


def install_deb(path):
    """Linux: the system itself asks for the password (pkexec). On failure the file stays, for installing it by hand."""
    command = f"sudo apt install {path}"
    os.chmod(os.path.dirname(path), 0o755)                 # apt reads it as another user
    if not shutil.which("pkexec"):
        raise Failed("by_hand", command)
    r = subprocess.run(["pkexec", "apt-get", "install", "-y", "--no-remove", path], stdin=subprocess.DEVNULL,
                       capture_output=True, text=True, errors="replace")
    if r.returncode == 126:                                # the user closed the password window
        raise Failed("cancelled")
    if r.returncode:
        print(f"update: {r.returncode} {r.stdout[-1000:]} {r.stderr[-1000:]}", flush=True)
        raise Failed("by_hand", command)
