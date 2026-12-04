# Real-camera smoke validation

Status: measured on one Windows host with one camera and one PowerPoint build.
This clears the real-camera smoke test (task 7.7). It is not a PowerPoint
compatibility matrix, a presenter test, or a hardware-matrix result.

## Environment

| Field | Value |
|---|---|
| Date | 2026-12-03 to 2026-12-04 |
| Tester | Shubham (owner) |
| Windows edition/build | Windows 11 Home Single Language, 10.0.26300, 64-bit |
| CPU / RAM | Intel Core i7-14700HX, 20 cores / 28 threads, 31.7 GB |
| Camera | Lenovo Integrated Camera (`USB\VID_174F&PID_11B5`) |
| Camera mode | requested 1280x720@30, actual 1280x720@30, fallback false |
| PowerPoint | Microsoft Office Home 2024, 16.0.20625.20142, x64 |
| Display | single monitor, 2560x1440 at 165 Hz, effective 1707x960 (150% scale) |

PowerPoint Home 2024 is outside the declared 2019 / 2021 / Microsoft 365
support matrix. This run is evidence that the build works on 2024; it does not
close the compatibility matrix (task 5.9).

## Results

| Step | Result | Evidence |
|---|---|---|
| 1. `aircue diagnose` | Pass | `target=normal_slideshow navigation=True pointer=True`, monitor `0,0,1707,960` |
| 2. `aircue run` startup | Pass | `aircue: ready (state=idle)`; camera 1280x720@30, no fallback |
| 3. Thumbs-up activation | Pass | `idle -> active [activation_confirmed]`, gesture confidence 0.99 |
| 4. Clockwise palm | Pass | `next_slide` dispatched and delivered; owner confirmed one advance per rotation and no repeat while holding |
| 5. Counter-clockwise palm | Pass | `prev_slide` dispatched and delivered; owner confirmed |
| 6. Fist pause / thumbs-up resume | Pass | 8 pause and 4 resume transitions in session `5fa3dfbb`; 0 dispatch records while paused |
| 7. Pinch to pointer mode | Pass | 143 `PointerMove` commands delivered; cursor tracked and stayed inside the monitor |
| 8. Pinch release click | Pass | 5 `Click` commands dispatched and delivered; owner confirmed the click registered |
| 9. Peace-sign scroll | Pass | 187 `Scroll` commands delivered; owner confirmed the page moved in the matching direction |
| 10. `Ctrl+Alt+D` deactivate | Pass | `scroll_mode -> idle [deactivation_hotkey]`, reason `hotkey: ctrl+alt+d` |
| 11. `Ctrl+Alt+Q` exit | Pass | `idle -> exiting [exit_request]`, reason `hotkey: ctrl+alt+q`; process gone; background shell completed without error |
| 12. Restart after exit | Pass | new session `fc719b52` reopened the camera at 1280x720@30; activation and pointer moves delivered |

## Log sessions

The test spanned a reboot, so it produced three sessions in
`%LOCALAPPDATA%\AirCue\logs\aircue.jsonl`:

| Session | Records | Coverage |
|---|---|---|
| `ecad998f98fc43a9b9fc35d109a3aac3` | 92 | diagnose, startup, activation, next/previous |
| `5fa3dfbbf53942b0b6b76d8ece005183` | 801 | pause/resume, pointer, click, scroll, deactivate, exit |
| `fc719b529bb245d8a7a447c3af8b7201` | 783 | clean restart, activation, pointer, exit |

No unexpected faults, camera reconnects, or adapter errors were recorded during
the run. Double-click was not tested because it is deferred out of this version.

## Still unverified

- PowerPoint 2019, 2021, and Microsoft 365.
- Presenter View, extended display, multi-monitor, edit mode, and UIPI.
- A second camera, host, or display configuration.
- Performance acceptance and hardware-matrix claims.
