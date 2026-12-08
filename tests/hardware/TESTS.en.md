# Practical Testing Guide

## Preparation
Generate the test documents: `python3 tests/hardware/generate.py hardware-fixtures` (requires reportlab); then change to the `hardware-fixtures` directory. The commands use a single copy,
standard quality, and plain paper. If the printer prompts for missing
or incorrect paper, cancel the job; do not confirm a substitution with a different paper size.
`Q=SHARP_RASTER_V02`

## C1–C4: Color Mode Verification

```sh
Q=SHARP_RASTER_V02
lp -d "$Q" -o ColorModel=RGB -o print-color-mode=color -o Duplex=None -o PageSize=A4 -o InputSlot=Tray1 color-A4.pdf
lp -d "$Q" -o ColorModel=Gray -o print-color-mode=monochrome -o Duplex=None -o PageSize=A4 -o InputSlot=Tray1 color-A4.pdf
lp -d "$Q" -o ColorModel=Auto -o print-color-mode=auto -o Duplex=None -o PageSize=A4 -o InputSlot=Tray1 mono-A4.pdf
lp -d "$Q" -o ColorModel=Auto -o print-color-mode=auto -o Duplex=None -o PageSize=A4 -o InputSlot=Tray1 color-A4.pdf
```

C1 should be in color, C2 monochrome, C3 grayscale with mono selected in the log, and C4 in color with color selected. Using matching IPP and PPD options isolates the underlying rendering process from potential conflicts in client settings.

For C3 and C4, check the filter log (a grayscale appearance alone does not confirm that mono mode was selected). If the log contains no INFO messages, temporarily enable CUPS diagnostic logging; restore the original settings after testing.

```sh
sudo grep -E 'Color selection|Conflicting color options|Automatic color mode selected' /var/log/cups/error_log | tail -30
```

## R11 – Duplex Printing

Each command should produce one sheet with two numbered pages.

```sh
lp -d "$Q" -o PageSize=A4 -o InputSlot=Tray1 -o ColorModel=RGB -o print-color-mode=color -o MediaType=Plain -o Duplex=DuplexNoTumble -o sides=two-sided-long-edge duplex-A4.pdf
lp -d "$Q" -o PageSize=A4 -o InputSlot=Tray1 -o ColorModel=RGB -o print-color-mode=color -o MediaType=Plain -o Duplex=DuplexTumble -o sides=two-sided-short-edge duplex-A4.pdf
```

Read the first sheet by flipping it along the long edge (like a book), and the second along
the short edge (like a calendar). The heading should remain at the top in both cases.

## R12 – Paper Sizes and Orientation

```sh
lp -d "$Q" -o PageSize=A3 -o InputSlot=Tray2 -o Duplex=None -o sides=one-sided size-A3.pdf
# Load the correct A5 paper into the bypass tray and set its size on the printer.
lp -d "$Q" -o PageSize=A5 -o InputSlot=Bypass -o Duplex=None -o sides=one-sided size-A5.pdf
lp -d "$Q" -o PageSize=A4 -o InputSlot=Tray1 -o Duplex=None -o sides=one-sided landscape-A4.pdf
```

If you do not have A5 paper, skip that test. Check that the paper size and orientation are correct; the border must be complete, with no clipping. The landscape PDF is already in landscape orientation, so do not add another landscape option.

## R13 – Multipage Printing and Automatic Mode

```sh
lp -d "$Q" -o PageSize=A4 -o InputSlot=Tray1 -o Duplex=None -o sides=one-sided -o ColorModel=Auto -o print-color-mode=auto -o Resolution=300dpi mixed-10pages-A4.pdf
```

All 10 pages must be in the correct order; pages 2, 5, and 10 have colored boxes, while the others have only gray boxes. The entire job uses the color processing path.

## R14 – Protection Against Unsupported Tray Selection

Perform this test only if you have no custom mapping for Tray4.

```sh
lp -d "$Q" -o PageSize=A4 -o InputSlot=Tray4 -o media-source=tray-4 mono-A4.pdf
lpstat -p "$Q"
lpstat -o "$Q"
sudo tail -n 60 /var/log/cups/error_log
```

A filter error is expected, with no printed output. If the job remains pending,
cancel it using the cancel command with its job ID. If the queue is paused,
resume it after canceling the job: `sudo cupsenable "$Q"`.

## R15 – Canceling a Long Print Job

```sh
lp -d "$Q" -o PageSize=A4 -o InputSlot=Tray1 -o ColorModel=RGB -o print-color-mode=color -o Resolution=600dpi -o SharpQuality=Enhanced mixed-10pages-A4.pdf
# Immediately after submission, use the actual job ID reported by lp, for example:
# cancel SHARP_RASTER_V02-123
lpstat -o "$Q"
```

If the job has already been sent to the printer, it may still print. This
test is intended to verify cancellation during rasterization, not after transmission to the printer.

Then verify that a subsequent normal print job succeeds. Remove personal information before sharing the log.
