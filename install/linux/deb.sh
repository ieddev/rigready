#!/bin/bash
# Makes output/rigready_<version>_all.deb for Debian, Ubuntu, Linux Mint and the like. Needs dpkg-deb and pip.
#
#   install/linux/deb.sh [version]          without a version: the one in install/version.txt
#
# Everything is in /usr/share/rigready. Hamlib, PortAudio and the window come from the distribution (Depends); only
# sounddevice is not in there, so it is packed along.
set -e
cd "$(dirname "$0")/../.."
VERSION="${1:-$(tr -d ' \r\n' < install/version.txt)}"
ROOT="$(mktemp -d)"
trap 'rm -rf "$ROOT"' EXIT
SHARE="$ROOT/usr/share/rigready"

mkdir -p "$SHARE/lib" "$ROOT/DEBIAN" "$ROOT/usr/bin" "$ROOT/usr/share/applications" "$ROOT/usr/share/doc/rigready" \
  "$ROOT/usr/share/icons/hicolor/scalable/apps" "$ROOT/usr/lib/udev/rules.d" output
cp -r app common lang "$SHARE/"
find "$SHARE" -name __pycache__ -prune -exec rm -r {} +
echo "$VERSION" > "$SHARE/version.txt"
python3 -m pip install -q --disable-pip-version-check --no-deps --no-compile --platform any --only-binary=:all: \
  --target "$SHARE/lib" sounddevice==0.5.3
cp app/static/rigready.svg "$ROOT/usr/share/icons/hicolor/scalable/apps/"
cp LICENSE "$ROOT/usr/share/doc/rigready/copyright"

cat > "$ROOT/usr/bin/rigready" <<'START'
#!/bin/sh
PYTHONPATH=/usr/share/rigready/lib PYTHONDONTWRITEBYTECODE=1 exec /usr/bin/python3 /usr/share/rigready/app/rigready.py "$@"
START

cat > "$ROOT/usr/share/applications/rigready.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=RigReady
Comment=Get your transceiver working with FT8 software
Comment[nl]=Krijg je set aan de gang met FT8-software
Comment[de]=Dein Funkgerät mit FT8-Software zum Laufen bringen
Exec=rigready
Icon=rigready
Terminal=false
Categories=HamRadio;Utility;
DESKTOP

# Whoever sits at the computer may use USB serial ports, without the group dialout and without logging in again
cat > "$ROOT/usr/lib/udev/rules.d/70-rigready.rules" <<'RULES'
SUBSYSTEM=="tty", SUBSYSTEMS=="usb", TAG+="uaccess"
RULES

cat > "$ROOT/DEBIAN/control" <<CONTROL
Package: rigready
Version: ${VERSION/-test/~test}
Architecture: all
Maintainer: PD3PAM <ieddev@users.noreply.github.com>
Section: hamradio
Priority: optional
Homepage: https://github.com/ieddev/rigready
Depends: python3 (>= 3.9), python3-cffi-backend, libhamlib-utils, libportaudio2, python3-webview, gir1.2-webkit2-4.1 | gir1.2-webkit2-4.0
Recommends: pkexec | policykit-1, pulseaudio-utils
Description: gets your transceiver working with FT8 software
 Finds the transceiver on USB, reads its menu, tests receiving and
 transmitting, and shows what to enter in WSJT-X, JTDX, MSHV, WS, WSJT-Z,
 JS8Call, Fldigi, flrig, QSSTV or AX25Chat.
CONTROL

cat > "$ROOT/DEBIAN/postinst" <<'POSTINST'
#!/bin/sh
set -e
if [ "$1" = configure ] && command -v udevadm >/dev/null; then
  udevadm control --reload || true
  udevadm trigger --subsystem-match=tty --action=change || true
fi
POSTINST

chmod -R u=rwX,go=rX "$ROOT"
chmod 755 "$ROOT/usr/bin/rigready" "$ROOT/DEBIAN/postinst"
dpkg-deb --root-owner-group --build "$ROOT" "output/rigready_${VERSION}_all.deb"
