# Sharp MX-2651 Raster PCL6 0.3.0 — beta candidate

An independent Linux CUPS driver for the Sharp MX-2651 using Ghostscript
to rasterize color pages before PCL XL encoding, without vendor binaries
or a PostScript option.

## Highlights

- Color, grayscale and automatic color mode (job-level).
- Confirmed A4/A3 cassette selections, bypass and manual feed.
- 300/600 dpi and enhanced rendering.
- Duplex (long and short edge), mixed-color multipage documents.
- Explicit validation of unsupported options, including unmapped trays.
- Debian package, installation instructions, automated tests, English and
  Czech documentation.

This release retains the printing logic of the hardware-tested 0.2.1.
The 0.3.0 package remains a beta candidate pending an installation smoke
test; physical cancellation, A5/Letter and optional trays are unverified.
See docs/HARDWARE-VALIDATION.md for details.

Install: `sudo apt install ./sharp-mx2651-raster-v02_0.3.0_all.deb`

Existing 0.2.x queues are preserved. For a new queue, follow README.md.
CUPS 2.x (PPD-based printing), Python 3 and system Ghostscript are required.

