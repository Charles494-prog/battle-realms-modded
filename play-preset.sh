#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
if pgrep -f Battle_Realms_F.exe >/dev/null; then echo "Battle Realms is already running. Quit it first."; exit 1; fi
if [ $# -eq 0 ]; then
  mapfile -t P < <(ls *.xlsx | sed 's/\.xlsx$//; s/^Original Battle Realms$/Original/')
  PS3="Pick a number: "; select choice in "${P[@]}"; do [ -n "${choice:-}" ] && break; done
else choice="$1"; fi
src="$choice.xlsx"; [ "$choice" = Original ] && src="Original Battle Realms.xlsx"
[ -f "$src" ] || { echo "No preset named: $choice"; exit 1; }
if [ "$choice" = Original ] || [ "${BUILDCAP:-0}" = 1 ]; then exe="Original Battle_Realms_F.exe"
elif [ "${PEASANTPATCH:-1}" = 0 ]; then exe="NoBuildingCap Battle_Realms_F.exe"
else exe="Buffed Linux Battle_Realms_F.exe"; fi
[ -f "$exe" ] || { echo "Missing: $exe. Run build.py first. Nothing was changed."; exit 1; }
cp -f "$src" "../Battle Realms.xlsx"
cp -f "$exe" ../Battle_Realms_F.exe
echo "Switched to: $choice  - starting Battle Realms through Steam..."
REG="$HOME/.steam/debian-installation/steamapps/compatdata/1025600/pfx/user.reg"
if [ -f "$REG" ] && ! grep -q '^\[Software\\\\Wine\\\\X11 Driver\]' "$REG"; then
  printf '\n[Software\\\\Wine\\\\X11 Driver] 1700000000\n"Decorated"="N"\n' >> "$REG"
fi
sed -i "s/^Fullscreen=.*/Fullscreen=${FULLSCREEN:-1}/" ../Battle_Realms.ini
nohup steam -applaunch 1025600 >/dev/null 2>&1 &
[ "$choice" != Original ] && [ "${YYCOUNTER:-1}" = 1 ] && { pkill -f yinyang_counter.py 2>/dev/null; nohup python3 "$PWD/yinyang_counter.py" >/dev/null 2>&1 & }
