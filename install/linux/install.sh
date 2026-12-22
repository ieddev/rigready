#!/bin/bash
# RigReady - install and update on Debian, Ubuntu, Linux Mint and the like (apt). As an ordinary user, without sudo:
#
#   bash <(curl -sL https://raw.githubusercontent.com/ieddev/rigready/main/install/linux/install.sh)
#
# Running it again updates RigReady. Afterwards it is in the menu of your desktop, or start it with: rigready
set -e
REPO="https://github.com/ieddev/rigready"
TARGET="${RIGREADY_TARGET:-$HOME/RigReady}"
BRANCH="${RIGREADY_BRANCH:-main}"
BIN="$HOME/.local/bin"
MENU="$HOME/.local/share/applications"

step() { printf '\n\033[1;34m== %s\033[0m\n' "$*"; }
note() { printf '\033[1;33m%s\033[0m\n' "$*"; }

[ "$(id -u)" = "0" ] && { note "Do not start this with sudo, but as an ordinary user."; exit 1; }
command -v apt-get >/dev/null || { note "This script needs apt (Debian, Ubuntu, Mint). See docs/PROCEDURE.en.md."; exit 1; }

step "Packages (asks for your password)"
sudo apt-get update -qq
sudo apt-get install -y -qq git python3 python3-venv libhamlib-utils libportaudio2
sudo apt-get install -y -qq python3-webview gir1.2-webkit2-4.1 2>/dev/null \
  || sudo apt-get install -y -qq python3-webview gir1.2-webkit2-4.0 2>/dev/null \
  || note "No own window possible here: RigReady will open in the browser."

step "Access to the USB ports"
RELOGIN=0
if ! id -nG "$USER" | grep -qw dialout; then sudo usermod -aG dialout "$USER"; RELOGIN=1; fi

step "RigReady from GitHub to $TARGET"
if [ -d "$TARGET/.git" ]; then
  git -C "$TARGET" fetch -q origin "$BRANCH"
  git -C "$TARGET" merge -q --ff-only FETCH_HEAD
else
  git clone -q --branch "$BRANCH" "$REPO" "$TARGET"
fi
VENV="$HOME/.local/share/rigready/venv"
python3 -m venv --system-site-packages "$VENV"
"$VENV/bin/pip" install -q sounddevice || note "The sound test will not work: sounddevice could not be installed."

step "Menu entry and command"
mkdir -p "$BIN" "$MENU"
printf '#!/bin/sh\nexec "%s/bin/python" "%s/app/rigready.py" "$@"\n' "$VENV" "$TARGET" > "$BIN/rigready"
chmod +x "$BIN/rigready"
cat > "$MENU/rigready.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=RigReady
Comment=Get your transceiver working with FT8 software
Comment[nl]=Krijg je set aan de gang met FT8-software
Comment[de]=Dein Funkgerät mit FT8-Software zum Laufen bringen
Exec="$BIN/rigready"
Icon=$TARGET/app/static/rigready.svg
Terminal=false
Categories=HamRadio;Utility;
DESKTOP
update-desktop-database "$MENU" 2>/dev/null || true

printf '\n\033[1;32mRigReady is installed.\033[0m Start it from the menu, or type: rigready\n'
[ "$RELOGIN" = "1" ] && note "First log out and in once, otherwise RigReady cannot reach the USB ports."
exit 0
