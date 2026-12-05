# Hardware validation matrix

Status: one machine has been tested. This is not a Tier 1 / Tier 2 / Tier 3
matrix result, and no hardware claim is made beyond the tested row.

## Tested

| Field | Value |
|---|---|
| Machine | Lenovo 83JE laptop |
| OS | Windows 11 Home Single Language, 10.0.26300, 64-bit |
| CPU | Intel Core i7-14700HX, 20 cores / 28 threads |
| RAM | 31.7 GB |
| GPU | NVIDIA GeForce RTX 5060 Laptop GPU + Intel UHD Graphics (CPU backend) |
| Camera | Lenovo Integrated Camera (`USB\VID_174F&PID_11B5`) |
| Camera mode | 1280x720@30, no fallback |
| Display | single 2560x1440 at 165 Hz, effective 1707x960 (150% scale) |
| Profile | tier3 forced, CPU, 30 fps |
| Calibration / benchmark | not run |

| Validation | Result | Evidence |
|---|---|---|
| Real-camera smoke test | 12 of 12 steps passed | `docs/smoke-validation.md` |
| Tracking loss and recovery | passed | `docs/tracking-loss-validation.md` |
| 60-minute soak | passed, 60.6 minutes | `docs/soak-validation.md` |
| Instrumentation overhead | 2 ms target passed on synthetic replay | `docs/performance-overhead.md` |
| Vision latency spike on Tier 1 | not run | task 2.8 open |
| Performance acceptance protocol | not run | task 8.11 open |
| PowerPoint compatibility matrix | only PowerPoint Home 2024 smoke-tested | task 5.9 open |

## Unverified

| Configuration | Status |
|---|---|
| Representative Tier 1 hardware at 640x360 | unverified |
| Tier 2 hardware | unverified |
| Other Tier 3 machines | unverified |
| Other cameras and camera modes | unverified |
| Multi-monitor, extended display, Presenter View | unverified |
| PowerPoint 2019, 2021, and Microsoft 365 | unverified |
| Five presenters, three environments, three lighting conditions | unverified |
| GPU backend | not supported; CPU-only decision in `docs/backend-decision.md` |

The tested machine is a forced Tier 3 profile, not a representative Tier 1
machine. The smoke, tracking, and soak results must not be read as Tier 1
latency or compatibility approval. The owner deferred representative Tier 1,
Tier 2, and performance-acceptance validation for v0.1.0 on 2026-12-05; those
rows remain unverified.
