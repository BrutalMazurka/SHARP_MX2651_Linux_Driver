# Changelog

## 0.3.0 — 2026-12-07 (beta candidate)
- No change to printing logic compared with 0.2.1; update version metadata.
- Record physical validation of C1–C4 and R6–R14 (A5 not tested).
- Document confirmed tray mapping, compatibility and queue error recovery.
- Add cancellation regression test and release-ready documentation.
- Physical cancellation and install smoke test of 0.3.0 remain pending.

## 0.2.1 — 2026-12-07 (experimental)
- Fix color mode conflict: explicit monochrome wins over conflicting color or
  automatic; automatic wins over color.
- Log both normalized color choices and the effective mode.
- Regression tests for conflicting PPD/IPP choices and single explicit choices.
- Keep package name, filter path, PPD and existing queues unchanged.
- 0.2.0 R1, R3, R4 and R5 passed on the physical printer; R2 fix awaits retest.

## 0.2.0 — 2026-12-07 (experimental)
- Side-by-side install with the verified 0.1.0 driver.
- Explicit paper source, manual feed, paper type; optional tray mapping file.
- Job-level automatic monochrome/color detection using rendered RGB.
- Standard and enhanced rendering; IPP print-quality mapping.
- Parse PPD defaults, validate input and options, log stages, check output
  before release, isolate temporary files and terminate Ghostscript on cancellation.
- Source archive, MIT license, build script, automated tests, GitHub CI and guides.
- Hardware validation of the new options remains pending.

## 0.1.0
- Verified raster workaround for color, direct monochrome PCL XL.
- Physically tested on Kubuntu 26.04, Ubuntu 24.04 and Linux Mint 22.
