"""Live-camera benchmark: labels, camera identity, and clean shutdown."""

from __future__ import annotations

import time

import numpy as np
import pytest

from aircue.capture.types import CaptureOpenResult, Frame
from aircue.config.schema import Config, HardwareConfig, TimingConfig
from aircue.performance.live import LiveBenchmarkError, run_live
from aircue.performance.metrics import AdapterMode, BenchmarkMode
from aircue.performance.replay import NoopAdapter
from aircue.performance.timing import Stage, measure
from aircue.presentation.target import TargetKind


class SpinningSource:
    """Produces frames at a camera-like pace without a device."""

    def __init__(self) -> None:
        self.mode = None
        self.closed = False
        self.sequence = 0

    def open(self, mode):
        self.mode = mode
        return CaptureOpenResult(mode, mode, ())

    def read(self) -> Frame:
        time.sleep(0.002)
        self.sequence += 1
        return Frame(np.zeros((2, 2, 3), np.uint8), time.monotonic_ns(), self.sequence)

    def close(self) -> None:
        self.closed = True
        self.mode = None


class StageTracker:
    def __init__(self) -> None:
        self.detects = 0
        self.closed = False

    def detect(self, frame):
        self.detects += 1
        with measure(frame.timings, Stage.PREPROCESSING):
            pass
        with measure(frame.timings, Stage.INFERENCE):
            pass
        return ()

    def close(self) -> None:
        self.closed = True


def live_config(warmup_s: float = 0.0, measure_s: float = 0.4) -> Config:
    return Config(
        timing=TimingConfig(
            benchmark_warmup_s=warmup_s, benchmark_measure_s=measure_s
        ),
        hardware=HardwareConfig(profile="tier3"),
    )


def test_a_live_run_labels_the_camera_adapter_and_mode() -> None:
    source = SpinningSource()
    tracker = StageTracker()

    report = run_live(
        live_config(),
        tracker=tracker,
        adapter=NoopAdapter(),
        source=source,
    )

    assert report.benchmark_mode is BenchmarkMode.LIVE_CAMERA
    assert report.adapter_mode is AdapterMode.NOOP
    assert report.camera == "1280x720@60"
    assert report.fixture_hash is None
    assert report.visible_action_accepted is False
    assert tracker.detects > 0
    assert tracker.closed is True
    assert source.closed is True
    names = {metric.name for metric in report.metrics}
    assert {"preprocessing", "inference", "classification"} <= names


def test_a_rejected_activation_fails_before_the_timer_starts() -> None:
    source = SpinningSource()
    tracker = StageTracker()

    with pytest.raises(LiveBenchmarkError, match="activation failed"):
        run_live(
            live_config(measure_s=60.0),
            tracker=tracker,
            adapter=NoopAdapter(kind=TargetKind.UNKNOWN),
            source=source,
        )

    assert source.closed is True
    assert tracker.closed is True
