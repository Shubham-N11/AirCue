# AirCue

AirCue turns a standard laptop webcam into a hands-free PowerPoint controller.
A small set of deliberate hand gestures drives slide navigation, pause/resume,
a pointer, clicking, and scrolling without touching the keyboard or mouse.

AirCue is under active development. The behavioral contract, architecture,
performance targets, and reliability requirements live in
[`openspec/changes/establish-aircue-gesture-navigation`](openspec/changes/establish-aircue-gesture-navigation).

## What it does

- Controls a PowerPoint slideshow with hand gestures seen by a normal webcam.
- Next and previous slide, pause/resume, pointer, click, and scroll.
- Runs locally on the laptop CPU; camera frames are not uploaded.
- Shows a small status overlay and supports hotkeys for activate, deactivate,
  and exit.

## Status

Experimental pre-release. v0.1.0 is tested on one Windows 11 laptop with
PowerPoint Home 2024 only. Representative Tier 1/Tier 2 performance, PowerPoint
2019/2021/Microsoft 365, and the five-presenter validation were deferred by the
owner; they are not passes. See
[`docs/acceptance-report.md`](docs/acceptance-report.md) for the evidence map
and the unverified register.

## Requirements

- Windows 10 or 11, 64-bit
- Python 3.11 or newer
- Git for Windows, or the repository ZIP download
- A standard webcam
- Microsoft PowerPoint Home 2024 for presentation control (the only version tested; 2019, 2021, and Microsoft 365 are untested)

v1 is CPU-only. A GPU backend is optional and not currently supported; see
[`docs/backend-decision.md`](docs/backend-decision.md).

## Quickstart

A fresh Windows install in three steps. Run these commands in Windows
PowerShell.

### 1. Install AirCue

Clone the repository, or download and extract the ZIP and open PowerShell in that
folder:

```powershell
git clone https://github.com/Shubham-N11/AirCue.git
cd AirCue
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
```

If PowerShell blocks `Activate.ps1`, allow it for this window only and retry:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 2. Download the model and create the config

The hand-landmark model is not bundled. This downloads it once and points the
default config at it:

```powershell
$modelDir = Join-Path $env:LOCALAPPDATA 'AirCue'
New-Item -ItemType Directory -Force $modelDir | Out-Null
$model = Join-Path $modelDir 'hand_landmarker.task'
Invoke-WebRequest 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task' -OutFile $model

$configDir = Join-Path $env:APPDATA 'AirCue'
New-Item -ItemType Directory -Force $configDir | Out-Null
@{ vision = @{ model_path = $model } } | ConvertTo-Json -Depth 5 | Set-Content (Join-Path $configDir 'config.json') -Encoding utf8
```

The expected SHA-256 is
`FBC2A30080C3C557093B5DDFC334698132EB341044CCEE322CCF8BCF3607CDE1`; check it
with `(Get-FileHash $model -Algorithm SHA256).Hash`. If you already have
`%APPDATA%\AirCue\config.json`, add `vision.model_path` to it instead of
overwriting the file.

### 3. Run it

1. Open a PowerPoint presentation, start the slideshow (`Slide Show > From
   Beginning`, or `F5`), then run:

   ```powershell
   aircue diagnose
   ```

   The `target=` line should report `normal_slideshow`. `edit_mode` and
   `unknown` targets cannot be controlled.

2. Start AirCue:

   ```powershell
   aircue run
   ```

   `aircue run --config PATH` reads a configuration other than the default
   `%APPDATA%\AirCue\config.json`.

3. Switch back to the slideshow, then hold a thumbs-up for 0.8 s or press
   `Ctrl+Alt+A` to activate. `Ctrl+Alt+Q` exits at any time.

If the camera cannot start, allow desktop apps to use it under **Settings >
Privacy & security > Camera**. AirCue runs non-elevated, so keep PowerPoint
non-elevated too; otherwise Windows blocks synthetic input.

## Benchmark

`aircue benchmark --mode replay --fixture PATH` runs the deterministic replay
benchmark. `aircue benchmark --mode live` runs a real-camera benchmark using the
configured warm-up and measurement windows (`timing.benchmark_warmup_s` and
`timing.benchmark_measure_s`). The default NOOP adapter measures timing without
sending input; `--adapter real` sends input to a foreground slideshow. A NOOP
report never claims camera-to-action acceptance.

### Exit codes

| Code | Meaning |
|---|---|
| 0 | Clean exit |
| 1 | Startup failed (camera, tracker, or adapter) |
| 2 | Invalid command line or configuration |

## Gestures

| Action | Gesture |
|---|---|
| Activate | Thumbs-up held 0.8 s in IDLE, or `Ctrl+Alt+A` |
| Resume | Thumbs-up held 0.25 s in PAUSED |
| Pause | Fist held 0.2 s |
| Deactivate | `Ctrl+Alt+D` |
| Next / previous slide | Rotate an open palm clockwise / counterclockwise |
| Enter pointer mode | Pinch in ACTIVE (the entry pinch is consumed) |
| Click | Pinch and release in POINTER_MODE |
| Leave pointer mode | Release the entry pinch, then hold a new pinch for 0.7 s |
| Enter / leave scroll mode | Peace sign held 0.25 s |
| Scroll | Move the hand up or down in SCROLL_MODE |
| Exit AirCue | Shaka held 1.5 s, or `Ctrl+Alt+Q` |

A pinch release dispatches one click immediately. Double-click is deferred to a
later version. Pointer, click, and scroll work device-wide in any foreground
app, including outside PowerPoint. Slide navigation requires a normal
slideshow; Presenter View is navigation-only. Edit mode and unknown targets are
refused.

## Configuration

The configuration file is JSON merged over the code defaults. Unknown keys,
wrong types, and out-of-range values are rejected at startup with exit code 2.
The defaults used most often:

```json
{
  "vision": { "model_path": "C:\\path\\to\\hand_landmarker.task" },
  "camera": { "device_index": 0 },
  "hotkeys": {
    "activate": "ctrl+alt+a",
    "deactivate": "ctrl+alt+d",
    "exit": "ctrl+alt+q"
  },
  "ui": { "overlay_enabled": true, "overlay_opacity": 0.85 },
  "diagnostics": { "log_level": "INFO" }
}
```

Hotkey strings use `ctrl`, `alt`, `shift`, and `win` modifiers plus one letter,
digit, or named key (`space`, `tab`, `enter`, `esc`).

Debug capture is off by default. When enabled, AirCue writes at most one JPEG
per second to the configured directory and records the opt-in in the session
log. A write failure disables capture and is logged; the session continues.

```json
{ "diagnostics": { "debug_capture": true, "debug_capture_dir": "C:\\path\\to\\frames" } }
```

## Troubleshooting

### Camera

`aircue run` reports `startup failed: camera: ...` when the camera cannot be
opened. Close applications that may hold the camera (Teams, Zoom, Camera), then
retry. If the wrong camera is selected, set `camera.device_index`. During a
session, a missing camera frame for 2 s moves AirCue to `ERROR` and stops input.
AirCue then makes three reconnect attempts with 500 ms backoff. If one succeeds,
it returns to `IDLE` and still requires deliberate activation; if all three fail,
fix the camera and restart AirCue.

### Permissions

Windows must allow desktop applications to use the camera: **Settings > Privacy
& security > Camera > Let desktop apps access your camera**. A corporate policy
that blocks camera access produces the same startup failure as a busy camera.
No image is recorded; frames stay in memory unless debug capture is explicitly
enabled.

### PowerPoint

AirCue navigates only a running slideshow in **Normal Slideshow** or **Presenter
View**. Start the slideshow before activating. In edit mode the target is
`edit_mode` and activation is refused. Run `aircue diagnose` to see the detected
windows, target kind, and capabilities; when more than one candidate cannot be
resolved, the target is `unknown` and AirCue sends no input.

### Focus

Slide navigation is sent only while a slideshow is foreground. Pointer, click,
and scroll work in any foreground app, including outside PowerPoint. If no
target can be identified (target `unknown`), AirCue pauses without sending
input; bring a valid target back to the front and resume with a thumbs-up hold.
Navigation is rejected when the slideshow is not foreground, even if the mode is
still active.

### Overlay

The status overlay is a 480 x 112 topmost bar at the top of the primary monitor.
It shows the state, target kind, capabilities, the activation/resume prompt, and
a fault reason. It never takes keyboard focus and is click-through, so it cannot
intercept a click from the pointer. Hide it with `"overlay_enabled": false` or
change its transparency with `overlay_opacity` (0.1 to 1.0).

### Logs

Session logs are JSON lines in `%LOCALAPPDATA%\AirCue\logs\aircue.jsonl` with
rotation. Each record carries a `session` identifier, `ts_ns` (monotonic
nanoseconds), `severity`, `event`, and, for gesture, state, dispatch, adapter,
and fault records, the `generation` that produced it. Logged fields include the
command sequence, elapsed time, and fault reason. Logs contain no camera images.

## Limitations

- Tested on one Windows 11 laptop with one camera and PowerPoint Home 2024.
- PowerPoint 2019, 2021, Microsoft 365, Presenter View, extended displays,
  multiple monitors, edit mode, and UIPI were not manually validated.
- Representative Tier 1 and Tier 2 performance was not measured. Performance
  targets are proposed, not accepted; see the acceptance report.
- Five presenters across three environments and lighting conditions were not
  tested.
- Double-click is not implemented; each pinch release is one single click.
- Presenter View supports slide navigation only.
- v1 is CPU-only; GPU acceleration is not shipped.

## Privacy and security

- Camera frames stay in memory and are not transmitted over the network.
- Session logs and performance reports contain no camera images by default.
  Any debug image capture is explicit opt-in and recorded.
- The hand-landmark model is downloaded separately and is not redistributed.
- AirCue runs non-elevated. If PowerPoint is elevated, Windows UIPI blocks
  synthetic input and AirCue reports `INPUT_BLOCKED` instead of sending it.
- `Ctrl+Alt+Q` exits at any time, including from `ERROR`.

## Development setup

Install the development tools, then run the checks:

```powershell
pip install -e ".[dev]"
python -m pytest -q
python -m ruff check src tests
python -m mypy src
```

## Documentation

- [Vision pipeline](docs/vision-pipeline.md)
- [Tracker selection](docs/tracker-selection.md)
- [PowerPoint integration](docs/presentation-integration.md)
- [Acceptance report](docs/acceptance-report.md)
- [Real-camera smoke validation](docs/smoke-validation.md)
- [Tracking-loss validation](docs/tracking-loss-validation.md)
- [Hardware validation matrix](docs/hardware-validation.md)
- [Soak validation](docs/soak-validation.md)
- [PowerPoint validation matrix](openspec/changes/establish-aircue-gesture-navigation/PPT-MATRIX.md)

## License

AirCue is released under the [MIT License](LICENSE).
