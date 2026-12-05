# PowerPoint integration and compatibility

Status: v0.1.0 is tested only with Microsoft PowerPoint Home 2024 on one Windows
host. PowerPoint 2019, 2021, and Microsoft 365, plus Presenter View, extended
displays, multiple monitors, edit mode, and UIPI were deferred by the owner on
2026-12-05. They are not supported claims.

## Supported versions for v0.1.0

| Version | Status |
|---|---|
| Microsoft PowerPoint Home 2024, 64-bit | Tested by the real-camera smoke run |
| PowerPoint 2019, 2021, Microsoft 365 | Untested; deferred, not a pass |

The tested build was `16.0.20625.20142`, product ID `Home2024Retail`, x64.

## Target kinds and capabilities

| Target kind | Navigation | Pointer / click / scroll |
|---|---|---|
| `normal_slideshow` | Yes | Yes |
| `presenter_view` | Yes | Rejected (`UNSUPPORTED_PRESENTER_VIEW`) |
| `desktop` | Rejected | Yes |
| `edit_mode` | Rejected | Rejected |
| `unknown` | Rejected | Rejected |

Target identification fails closed. Pointer, click, and scroll work in any
foreground application; slide navigation requires a running slideshow in
`normal_slideshow` or `presenter_view`, with `normal_slideshow` foreground.

## Tested matrix

| Scenario | Result |
|---|---|
| Home 2024, normal slideshow, single monitor | 12/12 smoke steps passed |
| Navigation, pointer, click, scroll, pause/resume, exit | Passed in the smoke run |
| Presenter View | Untested manually |
| Extended display / multiple monitors | Untested manually |
| Edit mode | Untested manually |
| UIPI / elevation mismatch | Untested |
| PowerPoint 2019 / 2021 / Microsoft 365 | Untested |
| Other Windows hosts, cameras, or displays | Untested |

Evidence: [`smoke-validation.md`](smoke-validation.md),
[`PPT-MATRIX.md`](../openspec/changes/establish-aircue-gesture-navigation/PPT-MATRIX.md),
and [`acceptance-report.md`](acceptance-report.md).

## Window diagnostics

Run:

```powershell
aircue diagnose
```

It prints every candidate PowerPoint window with process ID, class, title,
visibility, foreground status, window rectangle, and monitor rectangle. The
summary lines are:

```text
target=<kind> navigation=<bool> pointer=<bool>
target-monitor=ScreenRect(...)
hardware hint=<tier> profile=<tier> source=<hint|forced> backend=cpu fps=<n> capture=<w>x<h>
```

Use the candidate list when the target is `unknown` or when the slideshow is on
a different monitor than expected. `target=desktop` with a slideshow running
means the slideshow is not foreground; bring it to the front and rerun
`aircue diagnose`.

## Known limitations

- Double-click is not implemented; every pinch release is one single click.
- Presenter View is navigation-only; pointer, click, and scroll are rejected.
- Only a single-monitor normal slideshow was manually tested.
- Edit-mode rejection, UIPI, and extended-display mapping are covered by
  automated tests but were not manually validated.
- PowerPoint may change window classes or titles between versions; target
  detection is conservative and fails closed.
- v1 is CPU-only. A GPU backend is optional and not shipped.
