# Tracking-loss and recovery validation

Status: synthetic tests plus one manual camera session on the owner's host. This
clears task 9.2 for tracking loss, recovery, and primary-hand suppression. It is
not a multi-camera or hardware-matrix result.

## Synthetic evidence

| Check | Test |
|---|---|
| Output freezes on the first absent frame | `tests/unit/test_safety.py::test_output_freezes_on_the_first_absent_frame` |
| Absence is measured from the first absent frame | `tests/unit/test_safety.py::test_absence_duration_is_measured_from_the_first_absent_frame` |
| 300 ms freeze boundary and 1,000 ms timeout boundary | `tests/unit/test_safety.py::test_status_boundaries` |
| Timeout fires once per gap, not repeatedly | `tests/unit/test_safety.py::test_timeout_trigger_fires_once_per_absence_episode` |
| Presence restarts the absence clock | `tests/unit/test_safety.py::test_presence_restarts_the_absence_clock` |
| IDLE stays IDLE on further timeout triggers | `tests/unit/test_safety.py::test_timeout_is_rejected_outside_the_listed_states` |
| A timeout from ACTIVE, POINTER_MODE, SCROLL_MODE, or PAUSED reaches IDLE | `tests/unit/test_safety.py::test_timeout_moves_each_source_state_to_idle` |
| A higher-confidence second hand cannot steal primary | `tests/unit/test_primary_hand.py::test_higher_confidence_second_hand_does_not_steal_primary` |
| Recognition is suppressed while the primary switches | `tests/unit/test_primary_hand.py::test_primary_loss_waits_for_switch_window` |
| No hands yields no selection | `tests/unit/test_primary_hand.py::test_no_hands_yields_no_selection` |
| Runtime returns to IDLE after tracking loss | `tests/integration/test_runtime_session.py::test_tracking_timeout_returns_to_idle` |

Only the selected primary observation is passed to recognition, so a secondary
hand cannot emit a command.

## Manual camera session

Session `384f7f401443492e95c195ba0a44b514`, pointer mode, slideshow foreground.

| Observation | Evidence |
|---|---|
| Cursor stopped immediately when the hand left the frame | last `PointerMove` at `1073150112100`; estimated first absence `1073225340000` (75 ms later) |
| No command from the gap beyond 300 ms | 0 dispatch records after first absence + 300 ms |
| IDLE reached after the 1,000 ms timeout | `pointer_mode -> idle [tracking_timeout]` at `1074225340000` |
| IDLE remains IDLE | repeated timeout triggers were rejected as `trigger not permitted from idle` for about 68 s |
| Deliberate reactivation required | first accepted activation was a new thumbs-up at `1141891097300`; showing the hand again did not activate |
| Recovery repeats after a second gap | `active -> idle` at `1144159845000`, then only a new thumbs-up at `1153279838000` returned to ACTIVE |

No unexpected faults or adapter errors were recorded during the session.

## Still unverified

- A manual two-hand test; primary-hand suppression is covered by unit tests only.
- Other cameras, hosts, lighting conditions, and hardware profiles.
- Exact freeze latency beyond the log timestamps; the manual result is an
  owner-observed stop plus the absence of late dispatches.
