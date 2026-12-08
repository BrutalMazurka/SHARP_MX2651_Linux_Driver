# Sharp MX-2651 Raster PCL6 driver (0.3.0)

Unofficial, independent CUPS 2.x driver for the Sharp MX-2651. No Sharp binary
filter or PostScript option is needed. This project is not affiliated with Sharp
or Artifex. Their names identify compatible hardware and software.

**Status: public beta candidate.** The 0.1.0 driver was physically tested on
Kubuntu 26.04, Ubuntu 24.04 and Linux Mint 22. Subsequent 0.2.1 acceptance
tests on one MX-2651 verified color, monochrome, automatic mode, two paper
trays, bypass/manual feed, tested media type, enhanced rendering, duplex,
A3/A4 and mixed-color multipage printing. Unsupported tray selection was
rejected. A5, optional trays, other media types and physical cancellation
remain unverified. 0.3.0 retains the 0.2.1 printing logic, updates version
metadata, tests and documentation; it has not yet been physically tested.
See [hardware validation](docs/HARDWARE-VALIDATION.md) for evidence and
limitations.

## Why this exists

The official SHARP driver for Linux does not support PCL; it only supports PostScript. To use this driver, one must purchase an (overpriced) optional extension for PostScript support, as noted in the manufacturer's documentation:

> *"STD PCL 6 emulation; OPT Adobe® PostScript® 3™"*

In other words, PCL6 is a standard feature of the printer, whereas PostScript 3 is an optional accessory.

The unofficial SHARP Universal Driver (Sharp-1.18-UD-PCL6-64bit) only works partially, and only in monochrome mode.

On the tested MX-2651, standard Ghostscript vector PCL XL color output
printed black, green, blue and cyan as black while red, magenta and yellow disappeared; this is consistent with interpreting a single RGB component as gray.
Replacing PJL headers, changing RGB array lengths and changing the declared
protocol version did not resolve it. Windows PCL6 data worked when sent
directly from Linux. Rasterizing the PDF first, then generating PCL XL,
produced correct color. The exact incompatible operator is still unknown.

Color path: PDF -> Ghostscript pdfimage24 -> pxlcolor -> printer.
Mono path: PDF -> pxlmono -> printer (enhanced mode uses pdfimage8 first).
CUPS performs page layout/PDF preprocessing (pdftopdf). No vendor PPD,
proprietary binaries, printer credentials or captured jobs are distributed.

## Final Driver Architecture

SHARP MX-2651 Raster PCL6 Driver — v0.3.0

Print quality settings
Parameter	Standard	Enhanced
Output resolution	300 / 600 DPI	300 / 600 DPI
Internal rasterization resolution	Native resolution	2× output resolution
Downsampling	None	Factor of 2
Color rasterization	pdfimage24	pdfimage24
Monochrome rasterization	Not required	pdfimage8

The rasterization stage bypasses the observed incompatibility between Ghostscript's vector-based PCL XL color output and the SHARP MX-2651, enabling correct full-color printing without proprietary SHARP binary filters.


## Final Driver Architecture

SHARP MX-2651 Raster PCL6 Driver — v0.3.0:

![Architecture](architecture-diagram_en.png)


**Print quality settings**

|Parameter|Standard|Enhanced|
|:---|:---|:---|
|Output resolution|300 / 600 DPI|300 / 600 DPI|
|Internal rasterization resolution|Native resolution|2× output resolution|
|Downsampling|None|Factor of 2|
|Color rasterization|`pdfimage24`|`pdfimage24`|
|Monochrome rasterization|Not required|`pdfimage8`|

The rasterization stage bypasses the observed incompatibility between Ghostscript's vector-based PCL XL color output and the SHARP MX-2651, enabling correct full-color printing without proprietary SHARP binary filters.

## Installation

Requirements: a CUPS 2.x system with legacy PPD filters, cups-filters, Python
3.8+, Ghostscript with pdfimage24, pdfimage8, ppmraw, pxlcolor and pxlmono.
Use a trusted printer network, with TCP port 9100 enabled on the printer.
The socket protocol does not encrypt print data.

```sh
gs -h | grep -E 'pdfimage24|pdfimage8|ppmraw|pxlcolor|pxlmono'
sudo apt install ./sharp-mx2651-raster-v02_0.3.0_all.deb
IP=192.168.1.100 # replace with the actual printer address
sudo lpadmin -p SHARP_RASTER_V02 -E -v "socket://${IP}:9100" \
  -P /usr/share/ppd/sharp-raster-v02/Sharp-MX-2651-Raster-v02.ppd
lpoptions -p SHARP_RASTER_V02 -l
cupstestppd /usr/share/ppd/sharp-raster-v02/Sharp-MX-2651-Raster-v02.ppd
```

The package uses a different name, filter and PPD path from 0.1.0; the old
queue remains unchanged. If 0.2.0 or 0.2.1 is already installed, run only
the apt install command to upgrade the filter; do not recreate the queue.
Existing queues keep their PPD and settings (the old display name may
remain). The available option choices are unchanged in 0.3.0. Check the
installed filter version with:

```sh
/usr/lib/cups/filter/sharp-mx2651-raster-v02 --version
```

CUPS 2.x may warn that PPD drivers are deprecated.

CUPS 3.x is not supported.

## Options

| Option | Choices |
|:---|:---|
| ColorModel | RGB (default), Gray, Auto |
| Resolution | 300dpi, 600dpi (default) |
| SharpQuality | Standard (default), Enhanced (2x supersampling, slower) |
| InputSlot | Auto (default), Tray1, Tray2, Tray3, Bypass, Manual, Tray4/Tray5 (mapping required) |
| MediaType | Auto (use tray settings), Plain, Recycled, Letterhead, Preprinted, Prepunched, Colored, Heavy, Labels |
| Duplex | None, DuplexNoTumble, DuplexTumble |
| PageSize | A4, A3, A5, Letter |


```sh
lp -d SHARP_RASTER_V02 -o ColorModel=Auto test.pdf
lp -d SHARP_RASTER_V02 -o ColorModel=RGB -o Resolution=300dpi test.pdf
lp -d SHARP_RASTER_V02 -o InputSlot=Tray1 -o MediaType=Plain test.pdf
lp -d SHARP_RASTER_V02 -o InputSlot=Bypass -o MediaType=Auto test.pdf
lp -d SHARP_RASTER_V02 -o InputSlot=Manual -o Duplex=None test.pdf
lp -d SHARP_RASTER_V02 -o SharpQuality=Enhanced -o Resolution=600dpi test.pdf
```

IPP options print-color-mode, printer-resolution, print-quality, sides,
media-source and media-type also have explicit aliases. If both the
corresponding PPD option and an IPP option occur, IPP wins except for color.
For conflicting explicit color options, monochrome wins, then automatic, then
color, so a grayscale request cannot be silently overridden. If only one
color option is present, it is used; otherwise the PPD default is used when
neither is supplied. print-quality 3/4/5 selects 300 standard/600 standard/600 enhanced respectively.

For reliable selection from the CLI supply matching values when a client
or queue supplies both naming conventions, e.g.:

```sh
lp -d SHARP_RASTER_V02 -o ColorModel=RGB -o print-color-mode=color test.pdf
lp -d SHARP_RASTER_V02 -o ColorModel=Gray -o print-color-mode=monochrome test.pdf
lp -d SHARP_RASTER_V02 -o ColorModel=Auto -o print-color-mode=auto test.pdf
```

The filter reads PPD defaults and does not execute PPD code.

Auto mode is job-level, not page-level. Ghostscript renders RGB at the chosen
output resolution and the filter tests whether each pixel has equal R/G/B
channels. If any rendered pixel differs, the entire job uses the color path.
A gray-looking document with color-management deviations may be treated as
color; this intentionally favors retaining color. If probing fails it uses
color, never silently drops color. Enhanced mode probes at output resolution
before supersampling. The probe may miss details below the chosen resolution.
Auto requires an extra rendering pass (about 104 MB of uncompressed RGB
per A4 page at 600 dpi, streamed in bounded chunks rather than stored on disk).
For large documents select RGB or Gray explicitly to avoid extra computation.

## Media sources and optional tray calibration

The default Auto preserves the successful 0.1.0 behavior: no explicit
MediaSource is emitted. These are standard PCL XL values, not the PostScript PPD numbering.

The following were tested on one physical MX-2651:

| Source | PCL XL MediaSource | Hardware result |
|:---|:---:|:---|
| Manual | 2 | Feeds from side tray |
| Bypass | 3 | Feeds from side tray |
| Tray1 | 4 | A4 cassette confirmed |
| Tray2 | 5 | A3 cassette confirmed |
| Tray3 | 7 | Not installed/tested |
| Tray4, Tray5 | unknown | Rejected until configured |

An older Sharp universal PPD lists bypass MediaPosition 19, but the proprietary
filter may translate that value. Do not assume its numbers are wire-level
PCL XL values. The same applies to the official PS PPD. Third cassette 7 is a
PCL XL 2.0 enumeration; support with the Ghostscript stream must be tested.
For an unverified tray, capture a Windows PCL6 print-to-file job explicitly selecting it, then inspect the BeginPage MediaSource attribute. Use only observed values.

If the Windows driver instead uses proprietary PJL selection, investigate
rather than guessing a PCL XL mapping.

After obtaining actual values, an administrator may create
`/etc/sharp-mx2651-raster-v02/media-sources.json` (root-owned 0644).
For example, **only if confirmed on your printer**, this overrides Bypass:

```json
{"bypass": 19}
```

Keys: tray1, tray2, tray3, tray4, tray5, bypass, manual; numbers 0-255 except
1 (Ghostscript omits its default source value). No mapping exists for
unconfigured optional trays. Manual and bypass may refer to the same physical
feeder; a manual-feed prompt is firmware dependent.

Paper types are emitted as PCL XL MediaType strings, with names based on the
available Sharp universal PCL6 options. The tested selection worked; not every available media type has been physically validated.
Auto sends no explicit type; use printer tray settings when uncertain.
Set the same actual paper type/size on the printer before printing. Use
supported laser printer media only, and simplex for labels/heavy paper.
Labels require bypass/manual. No envelope or transparency option is included.

## Limitations

Only single-copy jobs are validated; the filter rejects copy counts other than
1 rather than risking missing/duplicate copies. Some pdftopdf versions handle
copies upstream differently; verify before expanding support. Print jobs are
spooled to private temporary files and released only once conversion succeeds.
A5/Letter, additional trays, all media types, very large jobs and cancellation
at the physical printer still require hardware validation. Finishing and
authentication/account codes are not implemented. If an unsupported tray
job remains in CUPS, cancel that specific job before retrying with a valid
source; do not assume that idle means the queue is empty.
The driver does not change firmware or printer settings. A successful
conversion is not proof of correct physical output.

## Development

```sh
python3 -m unittest discover -s tests -v
cupstestppd ppd/Sharp-MX-2651-Raster-v02.ppd
./packaging/build-deb.sh
```

The tests generate their own PDF fixtures (no private documents or jobs).
See [testing](docs/TESTING.md), [hardware validation](docs/HARDWARE-VALIDATION.md),[reproduction](docs/REPRODUCE.md) and [Czech guide](docs/README.cs.md).
Proposed MIT license for this project (confirm before public release); Ghostscript and CUPS are separate system dependencies under their own licenses.

References:

- https://www.cups.org/doc/man-filter.html
- https://www.cups.org/doc/spec-ppd.html
- https://ghostscript.readthedocs.io/en/latest/Devices.html
- https://developers.hp.com/system/files/attachments/PCL6_XL_Page-Handling-ERS.pdf

## Remove

```sh
sudo lpadmin -x SHARP_RASTER_V02
sudo apt remove sharp-mx2651-raster-v02
```

The v0.1.0 queue/package is not removed. Administrator-created mappings remain
in /etc; remove them separately only if no longer needed.
