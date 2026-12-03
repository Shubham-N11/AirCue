"""Live-camera benchmark from design.md D7.

Runs the real capture and vision threads for the configured warm-up and
measurement windows, then returns a report labeled LIVE_CAMERA. A NOOP adapter
can measure recognition and dispatch, but it cannot prove a visible action.
"""

from __future__ import annotations

import threading

from aircue.app.runtime import AirCueRuntime
from aircue.capture.source import FrameSource
from aircue.config.schema import Config
from aircue.gestures.semantic import GestureAction, SemanticEvent
from aircue.gestures.vocabulary import Gesture
from aircue.performance.metrics import (
    AdapterMode,
    BenchmarkMode,
    PerformanceReport,
    PerformanceTargets,
    build_report,
)
from aircue.performance.replay import NoopAdapter
from aircue.presentation.adapter import PresentationAdapter
from aircue.vision.tracker import HandTracker


class LiveBenchmarkError(RuntimeError):
    """The live benchmark could not start or produced no samples."""


def _camera_label(source: FrameSource | None) -> str | None:
    mode = None if source is None else source.mode
    if mode is None:
        return None
    return f"{mode.width}x{mode.height}@{mode.fps:g}"


def run_live(
    config: Config,
    *,
    tracker: HandTracker,
    adapter: PresentationAdapter | None = None,
    source: FrameSource | None = None,
    warmup_s: float | None = None,
    measure_s: float | None = None,
) -> PerformanceReport:
    """Run one warm-up plus measurement window and return its LIVE_CAMERA report."""
    runtime = AirCueRuntime(
        config,
        source=source,
        tracker=tracker,
        adapter=adapter,
        key_down=lambda _key: False,
        resource_limits=False,
    )
    try:
        startup = runtime.initialize()
        if not startup.accepted:
            raise LiveBenchmarkError(f"live benchmark startup failed: {startup.reason}")
        camera = _camera_label(runtime.source)
        now_ns = runtime.clock_ns()
        # The harness activates directly; the recognizer still supplies the
        # gestures that the measurement window times.
        activated = runtime.handle_event(
            SemanticEvent(
                action=GestureAction.ACTIVATE,
                gesture=Gesture.THUMBS_UP,
                onset_ns=now_ns,
                onset_sequence=0,
                timestamp_ns=now_ns,
                confidence=1.0,
            )
        )
        if activated is None or not activated.accepted:
            raise LiveBenchmarkError(
                "live benchmark activation failed; open a slideshow or use a NOOP adapter"
            )

        warmup = config.timing.benchmark_warmup_s if warmup_s is None else warmup_s
        measure = config.timing.benchmark_measure_s if measure_s is None else measure_s
        stop = threading.Event()
        timer = threading.Timer(max(0.0, warmup + measure), stop.set)
        timer.daemon = True
        timer.start()
        try:
            runtime.run(stop)
        finally:
            timer.cancel()

        report = build_report(
            runtime.metrics,
            PerformanceTargets.from_tier(
                runtime.hardware.tier, basis=runtime.hardware.profile.value
            ),
            benchmark_mode=BenchmarkMode.LIVE_CAMERA,
            adapter_mode=(
                AdapterMode.NOOP
                if isinstance(adapter, NoopAdapter)
                else AdapterMode.REAL
            ),
            camera=camera,
            now_ns=runtime.clock_ns(),
        )
        if report.sample_count == 0:
            raise LiveBenchmarkError("live benchmark produced no samples")
        return report
    finally:
        runtime.close()
