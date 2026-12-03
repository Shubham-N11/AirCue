# Soak validation

Status: measured on one Windows host with normal gesture activity. This clears
the 60-minute soak gate (task 9.6). It is not a presenter, hardware-matrix, or
PowerPoint-compatibility result.

## Result

The 60-minute soak passed.

| Measure | Value |
|---|---|
| Duration | 60.6 minutes (3,628 s) |
| Samples | 712, none unavailable |
| AirCue exit code | 0 (hotkey `Ctrl+Alt+Q`) |
| Warnings, errors, faults | 0 of 11,323 session records |
| Orphaned AirCue process | none after exit |
| Threads after warm-up | 98–101, last 99 |
| Handles after warm-up | 832–847, last 837 |
| Working set after warm-up | 224.7–247.9 MB, last 240.0 MB |

Memory rose by about 13 MiB between the 2-minute mark and the end, while
threads and handles stayed flat and the working set fell back from its 247.9 MB
peak. The trace does not show unbounded growth, but a longer run would be needed
to rule out a slow allocator drift.

Activity recorded during the soak: 360 gestures (130 next slide, 87 previous
slide, 79 activate, 21 enter pointer mode, 14 enter scroll mode, 13 click
candidates, 7 pause, 7 exit scroll mode, 1 resume, 1 exit pointer mode), 721
state records, and 5,073 dispatched commands with matching adapter records.
There was no crash, no unhandled fault, and no leftover child process.

## Protocol

1. Disable debug capture so the run measures normal operation.
2. Run `python tests/manual/soak.py --minutes 60` from the repository root.
   The harness launches `python -m aircue run` and samples memory, threads, and
   handles every 5 seconds.
3. Use AirCue normally for the hour.
4. Press `Ctrl+Alt+Q` after the harness reports that 60 minutes were reached.

The raw CSV and summary are written under `reports/`, which is gitignored; this
document records the measured result. The run analyzed here is
`reports/soak-20261203T102720Z.csv`.

## Environment

- Windows 11, build 10.0.26300
- Intel Core i7-14700HX, 20 physical cores, 31.7 GB RAM
- Python 3.14.2
- CPU backend, 1280x720 capture, 30 fps
- Hardware profile forced to `tier3`
- Debug capture disabled

## Limits

- One host, one camera, one display layout.
- No PowerPoint compatibility coverage; see task 5.9.
- Working-set drift is reported above but was not proven to be bounded beyond
  one hour.
