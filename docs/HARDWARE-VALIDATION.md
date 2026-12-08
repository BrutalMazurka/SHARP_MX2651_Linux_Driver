# Hardware validation

User-reported results, 2026-12-07, one Sharp MX-2651. This record does not
claim independent testing on another printer or firmware. The 0.3.0 driver
keeps the same print logic as 0.2.1.

## Distribution compatibility

| Distribution | Driver release | Status |
|:---|:---|:---|
| Ubuntu 24.04 | 0.1.0 | Color printing confirmed |
| Kubuntu 26.04 | 0.1.0 | Color printing confirmed |
| Linux Mint 22 | 0.1.0 | Color printing confirmed |
| Ubuntu 26.04 | — | New driver not confirmed |
| Linux Mint 21 | — | New driver not confirmed |

The OS, CUPS/Ghostscript versions and printer firmware for the 0.2.1
hardware acceptance run were not recorded. The earlier compatibility
results are not a claim of full acceptance on every distribution.

## 0.2.1 physical acceptance

| Test | Result | Notes |
|:---|:---|:---|
| C1 RGB | Pass | Color |
| C2 Gray | Pass | Same image in grayscale |
| C3 Auto gray | Pass (visual) | Three gray boxes; tester reported mono, but no persistent CUPS log for this job |
| C4 Auto color | Pass (visual) | Color output; tester reported color, but no persistent CUPS log for this job |
| R6 Tray1/Tray2 | Pass | A4 in Tray1 and A3 in Tray2; actual source confirmed |
| R7 Bypass / R8 Manual | Pass | Both feed from side tray |
| R9 MediaType | Pass for tested setting | Exact media type not recorded; not all types validated |
| R10 Enhanced | Pass | Visible improvement, especially blue background behind text |
| R11 Duplex | Pass | Both long and short edge |
| R12 A3 and A4 | Pass | Size and orientation correct |
| R12 A5 | Not tested | Paper unavailable |
| R13 Multipage | Pass | Mixed-color document with 10 pages |
| R14 Tray4 without mapping | Pass | Clear rejection; no calibrated source, job remains listed |
| R15 Cancellation | Inconclusive | Queue listing showed both test jobs; cancellation completion not established |

The original R1–R5 numbering of the 0.2.1 retest was ambiguous; C1–C4
supersede that ambiguity for color modes. Resolution choices and enhanced
rendering are covered by automated tests. Earlier 0.2.0 R1 and R3 user
results were successful.

## R14 and R15 follow-up

The printer state message on R14 was:

```text
sharp-mx2651: Optional tray has no calibrated PCL XL MediaSource; see README
```

The backend (socket) exited without error, but the filter rejection is
reported independently. CUPS can retain a failed job even while the queue
is idle. Cancel the specific failed job if still present. A queue listing
alone does not show whether R15 was cancelled during rasterization.

No measured print speed, toner saving or physical cancellation success
is asserted. A separate automated cancellation test covers the filter
process itself, not the CUPS backend or printer.
