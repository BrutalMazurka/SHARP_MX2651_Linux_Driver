#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
out=${1:-"$root/dist"}
mkdir -p "$out"
out=$(CDPATH= cd -- "$out" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
install -d -m 755 "$tmp/DEBIAN" "$tmp/usr/lib/cups/filter" "$tmp/usr/share/ppd/sharp-raster-v02" "$tmp/usr/share/doc/sharp-mx2651-raster-v02"
install -m 644 "$root/packaging/control" "$tmp/DEBIAN/control"
install -m 755 "$root/src/sharp-mx2651-raster-v02" "$tmp/usr/lib/cups/filter/"
install -m 644 "$root/ppd/Sharp-MX-2651-Raster-v02.ppd" "$tmp/usr/share/ppd/sharp-raster-v02/"
install -m 644 "$root/README.md" "$root/LICENSE" "$root/CHANGELOG.md" "$root/docs/README.cs.md" "$root/docs/TESTING.md" "$root/docs/HARDWARE-VALIDATION.md" "$root/docs/REPRODUCE.md" "$tmp/usr/share/doc/sharp-mx2651-raster-v02/"
chmod 755 "$tmp"
chmod -R g-s "$tmp"
dpkg-deb --root-owner-group --build "$tmp" "$out/sharp-mx2651-raster-v02_0.3.0_all.deb"
