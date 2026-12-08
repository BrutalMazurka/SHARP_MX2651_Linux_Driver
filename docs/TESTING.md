# Hardware acceptance checklist for 0.3.0

Run on a new queue in parallel with 0.1.0. Start with A4 plain paper, simplex,
one copy. Check the actual paper source in the printer job history and watch
for errors; use only trays that physically exist. Stop incorrect media jobs
rather than allowing unintended paper substitutions.

| ID | Option / action | Expected |
|:---|:---|:---|
| R1 | RGB 600 dpi, Standard, Auto source/type | Color same as 0.1.0 |
| R2 | Gray 600 dpi, Standard | Correct gray text and shades |
| R3 | RGB 300 dpi | Correct color, lower data size |
| R4 | Auto, grayscale-only document | Mono output; CUPS log selects mono |
| R5 | Auto, mixed document, color on page 2 | Color output including page 2 |
| R6 | Tray1 then Tray2 then Tray3, same A4/type | Each uses selected physical tray |
| R7 | Bypass, A4 plain | Uses bypass feeder |
| R8 | Manual, A4 plain | Uses manual feeder; prompt if firmware supports it |
| R9 | Recycled / Plain / Letterhead, matching tray settings | Correct type, no mismatch |
| R10 | Enhanced 600 RGB, then Gray | Correct print; compare small text and lines |
| R11 | 2-page duplex, long edge then short edge | Correct sides/order |
| R12 | A3 / A5 / landscape | Correct dimensions and orientation |
| R13 | 10-page document with mixed colors | All pages correct |
| R14 | Unmapped Tray4/Tray5 | Clear error, no print |
| R15 | Cancel a long job while rasterizing | Job stops, no partial PRN from filter |

Optional trays: obtain one Windows PCL6 PRN per installed tray with the
same sample and settings except for the tray. Inspect relevant PJL and
BeginPage attributes, do not publish the capture without removing personal
metadata. Provide firmware version, OS, Ghostscript version, CUPS version,
and result (including which tray actually fed). Avoid guessing values.
Special media should only be tested after normal paper works and with
manufacturer-approved settings.

Software checks:

```sh
python3 -m unittest discover -s tests -v
cupstestppd ppd/Sharp-MX-2651-Raster-v02.ppd
sudo apt install ./dist/sharp-mx2651-raster-v02_0.3.0_all.deb
cupsfilter --list-filters -p /usr/share/ppd/sharp-raster-v02/Sharp-MX-2651-Raster-v02.ppd \
 -m printer/foo -e test.pdf
cupsfilter -p /usr/share/ppd/sharp-raster-v02/Sharp-MX-2651-Raster-v02.ppd \
 -m printer/foo -e -o ColorModel=RGB test.pdf > test.prn
```

Tests exercise generated synthetic PDF input, PCL XL header and media
attributes, auto mode, quality, STDIN, PPD defaults, invalid selections
and failed jobs. They do not emulate a physical Sharp printer.

## Hardware PDF fixtures

Optional: install ReportLab (e.g. python3-reportlab) for these synthetic
documents. It is not needed by the driver. From the repository root:

```sh
python3 tests/hardware/generate.py hardware-fixtures
```

See [detailed commands in Czech](../tests/hardware/TESTY.cs.md) and
[recorded hardware results](HARDWARE-VALIDATION.md). In a new run, verify
explicit RGB/Gray/Auto choices using matching IPP and PPD options.
