"""Click dispatch from design.md D9."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from aircue.commands.commands import Command, CommandRejection
from aircue.commands.manager import CommandManager
from aircue.gestures.semantic import GestureAction, SemanticEvent
from aircue.gestures.vocabulary import Gesture
from aircue.presentation.adapter import Click, DoubleClick
from aircue.presentation.target import TargetCapabilities
from aircue.state.machine import StateMachine, TransitionRecord
from aircue.state.states import InteractionState
from aircue.state.transitions import TransitionTrigger


class ClickDispatch(StrEnum):
    SINGLE = "single"
    DOUBLE = "double"


@dataclass(frozen=True)
class ClickUpdate:
    dispatch: ClickDispatch | None = None
    transition: TransitionRecord | None = None


class ClickController:
    """Applies click-related gesture events to the state machine.

    A valid pinch release in POINTER_MODE dispatches one click immediately.
    Long pinch applies the LONG_PINCH row, which exits POINTER_MODE to ACTIVE;
    its release produces no candidate, so nothing is dispatched after the exit.
    """

    def __init__(self, machine: StateMachine) -> None:
        self._machine = machine

    def on_event(self, event: SemanticEvent) -> ClickUpdate:
        if event.action is GestureAction.CLICK_CANDIDATE:
            if self._machine.state is not InteractionState.POINTER_MODE:
                return ClickUpdate()
            return ClickUpdate(dispatch=ClickDispatch.SINGLE)
        if (
            event.action is GestureAction.EXIT_POINTER_MODE
            and event.gesture is Gesture.PINCH
        ):
            return ClickUpdate(
                transition=self._machine.apply(
                    TransitionTrigger.LONG_PINCH,
                    event.timestamp_ns,
                    reason="long pinch",
                )
            )
        return ClickUpdate()


class ClickRejection(StrEnum):
    STATE = "state"
    CAPABILITY = "capability"
    FOCUS = "focus"


@dataclass(frozen=True)
class ClickDecision:
    """The command-path record for one click; a rejection sends nothing."""

    command: Command
    state: InteractionState
    payload: Click | DoubleClick | None = None
    rejection: ClickRejection | None = None
    reason: str = ""

    @property
    def allowed(self) -> bool:
        return self.rejection is None


def gate_click(
    manager: CommandManager,
    dispatch: ClickDispatch,
    state: InteractionState,
    capabilities: TargetCapabilities,
    *,
    foreground: bool,
) -> ClickDecision:
    """Convert a click into a payload, or record why it may not be sent."""
    if dispatch is ClickDispatch.SINGLE:
        command = Command.CLICK
        payload: Click | DoubleClick = Click()
    else:
        command = Command.DOUBLE_CLICK
        payload = DoubleClick()
    decision = manager.validate(command, state, capabilities)
    if decision.rejection is CommandRejection.STATE:
        return ClickDecision(
            command, state, rejection=ClickRejection.STATE, reason=decision.reason
        )
    if decision.rejection is CommandRejection.CAPABILITY:
        return ClickDecision(
            command, state, rejection=ClickRejection.CAPABILITY, reason=decision.reason
        )
    if not foreground:
        return ClickDecision(
            command,
            state,
            rejection=ClickRejection.FOCUS,
            reason=f"{command.value} requires a foreground presentation target",
        )
    return ClickDecision(command, state, payload=payload)
