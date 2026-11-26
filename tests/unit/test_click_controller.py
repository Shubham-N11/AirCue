from __future__ import annotations

import pytest

from aircue.commands.click import ClickController, ClickDispatch, ClickUpdate
from aircue.gestures.semantic import GestureAction, SemanticEvent
from aircue.gestures.vocabulary import Gesture
from aircue.state.machine import StateMachine
from aircue.state.states import InteractionState
from aircue.state.transitions import TransitionTrigger

MS = 1_000_000


def event(
    action: GestureAction,
    timestamp_ms: int,
    *,
    gesture: Gesture = Gesture.PINCH_RELEASE,
) -> SemanticEvent:
    return SemanticEvent(
        action=action,
        gesture=gesture,
        onset_ns=timestamp_ms * MS,
        onset_sequence=0,
        timestamp_ns=timestamp_ms * MS,
        confidence=0.9,
    )


def controller(state: InteractionState = InteractionState.POINTER_MODE) -> ClickController:
    return ClickController(StateMachine(state))


def candidate(timestamp_ms: int) -> SemanticEvent:
    return event(GestureAction.CLICK_CANDIDATE, timestamp_ms)


def long_pinch(timestamp_ms: int) -> SemanticEvent:
    return event(GestureAction.EXIT_POINTER_MODE, timestamp_ms, gesture=Gesture.PINCH)


def test_a_candidate_in_pointer_mode_dispatches_one_single_click() -> None:
    subject = controller()
    assert subject.on_event(candidate(0)) == ClickUpdate(dispatch=ClickDispatch.SINGLE)


def test_each_candidate_dispatches_its_own_single_click() -> None:
    subject = controller()
    assert subject.on_event(candidate(0)).dispatch is ClickDispatch.SINGLE
    assert subject.on_event(candidate(100)).dispatch is ClickDispatch.SINGLE


def test_long_pinch_exits_to_active_without_a_click() -> None:
    subject = controller()
    update = subject.on_event(long_pinch(800))

    assert update.dispatch is None
    assert update.transition is not None
    assert update.transition.accepted is True
    assert update.transition.trigger is TransitionTrigger.LONG_PINCH
    assert update.transition.previous is InteractionState.POINTER_MODE
    assert update.transition.resulting is InteractionState.ACTIVE


def test_a_release_after_long_pinch_dispatches_nothing() -> None:
    subject = controller()
    assert subject.on_event(long_pinch(800)).transition is not None

    # The release that follows the long pinch arrives once the state is ACTIVE.
    assert subject.on_event(candidate(900)) == ClickUpdate()


def test_repeated_long_pinch_events_are_rejected_without_a_click() -> None:
    subject = controller()
    assert subject.on_event(long_pinch(800)).transition is not None

    for timestamp_ms in range(900, 2000, 100):
        update = subject.on_event(long_pinch(timestamp_ms))
        assert update.dispatch is None
        assert update.transition is not None
        assert update.transition.accepted is False


@pytest.mark.parametrize(
    "state",
    [
        InteractionState.IDLE,
        InteractionState.ACTIVE,
        InteractionState.PAUSED,
        InteractionState.SCROLL_MODE,
        InteractionState.ERROR,
        InteractionState.EXITING,
    ],
)
def test_only_pointer_mode_accepts_a_click_candidate(state: InteractionState) -> None:
    subject = controller(state)
    assert subject.on_event(candidate(0)) == ClickUpdate()


def test_entering_pointer_mode_never_seeds_a_click() -> None:
    subject = controller(InteractionState.ACTIVE)
    update = subject.on_event(
        event(GestureAction.ENTER_POINTER_MODE, 100, gesture=Gesture.PINCH)
    )
    assert update == ClickUpdate()
