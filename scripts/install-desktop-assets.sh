#!/bin/sh
# Install desktop launchers and matching icons into a prefix or package root.
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
destination="${DESTDIR:-}${PREFIX:-/usr/local}"
install -Dm644 "$root/data/icons/org.example.ljudjakten.svg" "$destination/share/icons/hicolor/scalable/apps/org.example.ljudjakten.svg"
install -Dm644 "$root/data/org.example.ljudjakten.desktop" "$destination/share/applications/org.example.ljudjakten.desktop"
