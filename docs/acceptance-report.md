# Acceptance report

Status: current tree at `main`, one tested Windows host. This report maps the
capability requirements and the performance/reliability targets to evidence. It
is not a release approval: the unverified register below still blocks a v0.1.0
release.

## Evidence rules

- `A` — automated tests pass on the current tree.
- `M` — real-camera / real-PowerPoint manual evidence.
- `H` — host-specific measurement, not Tier 1/Tier 2 acceptance.
- `R` — replay-only measurement; cannot prove camera-to-action behavior.
- `U` — unverified; no evidence exists.
- `D` — deferred by design (double-click).
- `C` — CPU-only decision, not a GPU comparison.
- `X` — deferred by owner scope decision for v0.1.0; not a pass.

No result below is invented or copied from a proposal. Replay and live-camera
samples are never combined.

## Gesture recognition

| Requirement | Status | Evidence |
|---|---|---|
| Fixed gesture vocabulary | A | `tests/unit/test_classifiers.py`, `test_recognizer.py` |
| Semantic event output | A | `tests/unit/test_semantic.py`, `tests/integration/test_gesture_pipeline.py` |
| Context-sensitive thumbs-up | A | `tests/unit/test_activation.py`, `test_state_rules.py` |
| Context-sensitive fist | A | `tests/unit/test_state_rules.py`, `tests/integration/test_runtime_session.py` |
| Temporal confirmation for static gestures | A | `tests/unit/test_temporal.py` |
| Debounce and re-arm | A | `tests/unit/test_temporal.py` |
| Low-confidence rejection | A | `tests/unit/test_classifiers.py`, `tests/integration/test_fault_injection.py` |
| Slide navigation rotation | A, M | `tests/unit/test_rotation.py`; smoke steps 4-5 |
| Rotation jitter suppression | A | `tests/unit/test_rotation.py` |
| Continuous rotation | A | `tests/unit/test_rotation.py`; disabled by default |
| Pinch initiation and release | A | `tests/unit/test_pinch.py`, `test_pinch_recognizer.py` |
| Pointer pose geometry | A | `tests/unit/test_classifiers.py`, `test_features.py` |
| Pointer mode entry consumes the pinch | A | `tests/integration/test_runtime_session.py` |
| Long pinch priority | A | `tests/unit/test_pinch.py`, `test_click_controller.py` |
| Click candidate emission | A, M | `tests/unit/test_click_controller.py`; smoke step 8 |
| Pointer position updates | A, M | `tests/unit/test_pointer*.py`; smoke step 7 |
| Scroll gesture | A, M | `tests/unit/test_scroll.py`; smoke step 9 |
| Exit gesture | A, M | `tests/unit/test_activation.py`; smoke step 11 |
| Gesture priority | A | `tests/unit/test_priority.py` |

## Hardware adaptation

| Requirement | Status | Evidence |
|---|---|---|
| Hardware specifications are hints | A | `tests/unit/test_hardware.py`, `test_config.py` |
| Calibration overrides hints | A | `tests/unit/test_hardware.py`; host calibration not run |
| Baseline profile | A | `tests/unit/test_hardware.py`; Tier 1 hardware unverified |
| Mid-range profile | A | `tests/unit/test_hardware.py`; Tier 2 hardware unverified |
| High-end profile | A, H | `tests/unit/test_hardware.py`; tested host is forced Tier 3 |
| Benchmark gate | A | `tests/unit/test_backend_gate.py`; no production GPU candidate |
| No GPU technology assumption | A, C | `tests/unit/test_backend_gate.py`; `docs/backend-decision.md` |
| GPU acceleration is optional | C | `docs/backend-decision.md` |
| Adaptive frequency | A | `tests/unit/test_frequency.py` |
| Backend reporting | A, M | `tests/unit/test_hardware.py`; `aircue diagnose` output |
| Manual override | A, M | `tests/unit/test_config.py`; diagnose shows `profile=tier3` override |
| Resource limits | A, M | `tests/unit/test_resources.py`; `docs/soak-validation.md` |
| Architecture independence | A | `tests/unit/test_package.py` |

## Interaction state

| Requirement | Status | Evidence |
|---|---|---|
| State set | A | `tests/unit/test_machine.py`, `test_state_rules.py` |
| Authoritative transition table | A | `tests/unit/test_transitions.py` |
| Initialization transitions | A | `tests/integration/test_runtime_session.py` |
| Deliberate activation | A, M | `tests/unit/test_activation.py`; smoke step 3 |
| Capability gating | A | `tests/integration/test_pointer_scroll_gating.py` |
| Visible status feedback | A, M | `tests/unit/test_overlay.py`; smoke overlay observations |
| Tracking loss | A, M | `tests/unit/test_safety.py`; `docs/tracking-loss-validation.md` |
| Focus loss | A | `tests/integration/test_fault_injection.py` |
| Mode exclusivity | A | `tests/unit/test_state_rules.py` |
| Pause semantics | A, M | `tests/integration/test_runtime_session.py`; smoke step 6 |
| Gesture priority | A | `tests/unit/test_priority.py` |
| Command gating | A | `tests/unit/test_command_manager.py` |
| State generation and stale work | A | `tests/unit/test_command_worker.py` |
| Exit confirmation and shutdown | A, M | `tests/integration/test_runtime_session.py`; smoke step 11 |
| Error safe state | A | `tests/integration/test_fault_injection.py` |
| Transition observability | A | `tests/unit/test_session_log.py` |
| Keyboard shortcuts | A, M | `tests/unit/test_hotkeys.py`; smoke steps 10-11 |

## Performance and observability

| Requirement | Status | Evidence |
|---|---|---|
| Stage timing | A, H | `tests/unit/test_metrics.py`, `test_timing.py`; `docs/performance-overhead.md` |
| Pipeline latency | A, H | `tests/unit/test_metrics.py`; live benchmark implemented |
| Command dispatch latency | A, M | click evidence: 25-47 ms confirm-to-adapter (5 clicks) |
| Gesture response latency | A, M | click evidence: 71-94 ms release-onset-to-adapter; base capture latency not included |
| Capture-to-action latency | U | live benchmark exists but has not run on real hardware (8.11) |
| Onset metadata | A | `tests/unit/test_semantic.py`, `test_metrics.py` |
| Percentile reporting | A | `tests/unit/test_metrics.py` |
| Base latency targets | U | no Tier 1/Tier 2 acceptance run (2.8, 8.11) |
| Gesture response target formula | A | `tests/unit/test_metrics.py`; acceptance pending 8.11 |
| Recognition compute budget | H | p50 19.87 ms / p95 21.42 ms on this host, not Tier 1 |
| Replay benchmark | A, R | `tests/unit/test_replay.py`; no camera-to-action claim |
| Live-camera benchmark | A | `tests/unit/test_live_benchmark.py`; real run pending 8.11 |
| Benchmark mode separation | A | `tests/unit/test_metrics.py`, `test_live_benchmark.py` |
| Instrumentation overhead measurement | H, R | 0.021 ms median / 1.025 ms p95 delta; 2 ms target passed |
| Resource metrics | A, M | `tests/unit/test_resources.py`; soak memory/thread/handle data |
| FPS not an acceptance metric | A | `tests/unit/test_metrics.py`; design D7 |
| Privacy of telemetry | A | `tests/integration/test_privacy.py` |
| Log correlation | A | `tests/unit/test_session_log.py` |

## Pointer and scroll

| Requirement | Status | Evidence |
|---|---|---|
| Pointer coordinate mapping | A, M | `tests/unit/test_pointer_mapping.py`; smoke step 7 |
| Neutral region | A | `tests/unit/test_pointer.py` |
| Cursor stabilization | A | `tests/unit/test_pointer_smoothing.py` |
| Pointer freeze on loss | A, M | `tests/integration/test_runtime_session.py`; tracking-loss session |
| Pointer movement preconditions | A | `tests/unit/test_pointer_gate.py` |
| Immediate click dispatch | A, M | `tests/unit/test_click_controller.py`; smoke step 8 |
| Pinch click cycle | A, M | `tests/unit/test_pinch.py`; smoke step 8 |
| Long pinch priority | A | `tests/unit/test_pinch.py` |
| Click capability and focus gating | A | `tests/unit/test_click_gate.py`, `test_pointer_scroll_gating.py` |
| Scroll activation | A, M | `tests/unit/test_scroll.py`; smoke step 9 |
| Scroll mapping | A, M | `tests/unit/test_scroll.py`; smoke step 9 |
| Scroll stop | A | `tests/unit/test_scroll.py` |

## Presentation control

| Requirement | Status | Evidence |
|---|---|---|
| Command boundary | A | `tests/unit/test_adapter_contract.py` |
| PowerPoint discovery | A, M | `tests/unit/test_win32_discovery.py`; only PowerPoint Home 2024 smoke-tested |
| Presentation target identification | A, M | `tests/unit/test_target_classifier.py`; smoke `target=normal_slideshow` |
| Normal slideshow behavior | M | smoke steps 1-5 on PowerPoint Home 2024 |
| Presenter View behavior | U | automated tests only; no real Presenter View run |
| Desktop behavior | A, M | `tests/integration/test_pointer_scroll_gating.py`; smoke pointer outside PowerPoint |
| Extended displays | U | automated tests only; no extended-display run |
| Multiple monitors | U | automated tests only; no multi-monitor run |
| Edit mode rejection | U | automated tests only; no real edit-mode run |
| Unknown target fail-closed | A, M | `tests/unit/test_target_classifier.py`; startup target unknown |
| Target snapshot freshness | A | `tests/unit/test_target_cache.py` |
| Target revalidation | A | `tests/unit/test_win32_adapter.py` |
| Focus validation | A, M | `tests/integration/test_fault_injection.py`; smoke focus behavior |
| Slide navigation exactly once | A, M | `tests/unit/test_rotation.py`; smoke steps 4-5 |
| Pointer movement | A, M | `tests/unit/test_pointer*.py`; smoke step 7 |
| Click and double-click | A, M, D | single click smoke step 8; double-click deferred by design |
| Scroll | A, M | `tests/unit/test_scroll.py`; smoke step 9 |
| Bounded command dispatch | A | `tests/unit/test_command_worker.py` |
| Command freshness and deadlines | A | `tests/unit/test_command_worker.py` |
| State-change cancellation | A | `tests/unit/test_command_manager.py` |
| Unresponsive adapter recovery | A | `tests/integration/test_fault_injection.py` |
| Structured error mapping | A | `tests/unit/test_dispatch_errors.py` |
| Input isolation | A | `tests/unit/test_win32_input.py` |
| PowerPoint closure | A | `tests/integration/test_fault_injection.py` |

## Reliability and safety

| Requirement | Status | Evidence |
|---|---|---|
| Crash-free operation | A, M | full suite; 60.6-minute soak with zero faults |
| Tracking loss safety | A, M | `docs/tracking-loss-validation.md` |
| Multiple hands | A | `tests/unit/test_primary_hand.py`; no manual two-hand run |
| Poor lighting and motion blur | U | no lighting-condition matrix (9.7) |
| Invalid landmark handling | A | `tests/integration/test_fault_injection.py` |
| Camera freeze and disconnection | A | `tests/integration/test_fault_injection.py`; no physical disconnect run |
| Focus loss safety | A | `tests/integration/test_fault_injection.py` |
| Presentation adapter failure | A | `tests/integration/test_fault_injection.py` |
| Unresponsive adapter | A | `tests/integration/test_fault_injection.py` |
| Safe exit | A, M | `tests/integration/test_runtime_session.py`; smoke step 11 |
| Resource cleanup | A, M | `tests/unit/test_resources.py`; soak exit and no orphan process |
| Recovery to safe state | A, M | `tests/unit/test_recovery.py`; smoke restart step 12 |
| Frame privacy | A | `tests/integration/test_privacy.py` |
| Fault observability | A | `tests/unit/test_session_log.py` |

## Vision pipeline

| Requirement | Status | Evidence |
|---|---|---|
| Camera capture | A, M | `tests/unit/test_camera_source.py`; smoke camera 1280x720@30 |
| Latest-frame processing | A | `tests/unit/test_frame_mailbox.py` |
| Independent capture and inference | A | `tests/integration/test_runtime_session.py` |
| Single primary hand tracking | A, M | `tests/unit/test_primary_hand.py`; smoke tracking |
| Landmark validity | A | `tests/unit/test_tracker.py`, `test_features.py` |
| Feature extraction | A | `tests/unit/test_features.py` |
| Frame timestamps and sequence | A | `tests/unit/test_tracker.py`, `test_metrics.py` |
| Tracking presence and loss reporting | A, M | `tests/unit/test_presence.py`; tracking-loss session |
| Tracking continuity | A | `tests/unit/test_primary_hand.py` |
| Resolution independence | A | `tests/unit/test_features.py`, `test_pointer_mapping.py` |

## Performance and reliability targets

| Target | Status | Evidence |
|---|---|---|
| Base p50 < 100 ms / p95 < 150 ms | U | no Tier 1/Tier 2 acceptance run |
| Mid/high p50 < 70 ms / p95 < 100 ms | U | no Tier 2/Tier 3 acceptance run |
| Recognition compute 50 ms baseline / 35 ms mid-high | H | 19.87/21.42 ms on this host; Tier 1 pending |
| Static gesture target = base + confirmation | U | formula tested; acceptance pending |
| Single click target = base + 100 ms | U | click hold logic tested; release-onset-to-adapter 71-94 ms, but base capture latency is unverified |
| Exit target = base + 1,500 ms | U | hold logic tested; end-to-end timing not measured |
| Instrumentation overhead < 2 ms | H, R | 0.021 ms median / 1.025 ms p95 delta |
| 60-minute soak | M | `docs/soak-validation.md` |
| No orphan process / clean exit | M | soak and smoke step 11 |
| Camera reconnect 3 x 500 ms | A | `tests/integration/test_fault_injection.py` |
| Adapter deadline 150 ms / unresponsive 300 ms | A | `tests/integration/test_fault_injection.py` |
| Tracking loss freeze / 300 ms / 1,000 ms | A, M | `docs/tracking-loss-validation.md` |
| Target snapshot 250 ms / stale 1,000 ms | A | `tests/unit/test_target_cache.py` |

## Owner scope decision

On 2026-12-05 the owner deferred tasks 2.8, 5.9, 8.11, and 9.7 for v0.1.0.
Representative Tier 1/Tier 2 hardware, PowerPoint 2019/2021/Microsoft 365, and
five presenters across three environments were not available. These rows are
not passes and must not be described as verified. v0.1.0 is an experimental
pre-release for the tested configuration.

## Release gates

| Gate | Status | Evidence |
|---|---|---|
| Full tests, ruff, mypy | A | CI run on `main`; full suite passed |
| OpenSpec strict validation | A | `openspec validate ... --strict` clean |
| CI green on `main` | A | GitHub Actions runs 16 and 19-21 passed |
| README quickstart and troubleshooting | A | fresh clone install, CLI checks, and 1,226-test suite passed |
| PowerPoint 2019/2021/365 matrix | X | task 5.9 deferred; Home 2024 smoke-tested only |
| Tier 1/Tier 2/Tier 3 performance acceptance | X | tasks 2.8/8.11 deferred; only the Tier 3 host was available |
| Five presenters / three environments / lighting | X | task 9.7 deferred; fewer than five presenters available |
| GitHub settings and release draft | A | description/topics live, branch protection enforces `windows`, templates present, v0.1.0 draft created |
| Final commit and clean tree | A | final docs commit; 1,226 tests, ruff, mypy, OpenSpec strict passed; tree clean |

## Unverified register

The following are explicitly not verified and must not be claimed:

- PowerPoint 2019, 2021, and Microsoft 365; Presenter View; extended display;
  multiple monitors; edit mode; UIPI.
- Representative Tier 1 and Tier 2 hardware; any Tier 3 machine other than the
  tested Lenovo 83JE.
- Base latency, camera-to-action latency, and per-action targets on real
  hardware; live-camera benchmark acceptance.
- Five presenters, three environments, three lighting conditions.
- Other cameras, lighting, displays, and hardware profiles.
- GPU acceleration; v1 is CPU-only by decision.

## Conclusion

The implementation and automated evidence are complete for the tested host.
v0.1.0 may be published only as an experimental pre-release carrying this
report, the deferred-validation note, and the unverified register. It is not a
final or stable acceptance. No performance, compatibility, or hardware claim
may be made beyond the evidence listed here.
