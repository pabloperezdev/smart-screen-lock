from __future__ import annotations

from enum import Enum


class State(str, Enum):
    INITIALIZING = "initializing"
    MONITORING = "monitoring"
    ABSENCE_DETECTED = "absence_detected"
    LOCKING = "locking"
    LOCKED = "locked"
    CAMERA_ERROR = "camera_error"
    OPERATIONAL_ERROR = "operational_error"


ALLOWED_TRANSITIONS: dict[State, set[State]] = {
    State.INITIALIZING: {State.MONITORING, State.CAMERA_ERROR, State.OPERATIONAL_ERROR},
    State.MONITORING: {State.ABSENCE_DETECTED, State.CAMERA_ERROR, State.OPERATIONAL_ERROR},
    State.ABSENCE_DETECTED: {
        State.MONITORING,
        State.LOCKING,
        State.CAMERA_ERROR,
        State.OPERATIONAL_ERROR,
    },
    State.LOCKING: {State.LOCKED, State.OPERATIONAL_ERROR},
    State.LOCKED: {State.MONITORING, State.CAMERA_ERROR, State.OPERATIONAL_ERROR},
    State.CAMERA_ERROR: {State.MONITORING, State.OPERATIONAL_ERROR},
    State.OPERATIONAL_ERROR: {State.INITIALIZING},
}


class StateManager:
    def __init__(self, initial: State = State.INITIALIZING) -> None:
        self._state = initial

    @property
    def state(self) -> State:
        return self._state

    def transition(self, target: State) -> State:
        if target == self._state:
            return self._state
        if target not in ALLOWED_TRANSITIONS[self._state]:
            raise ValueError(f"invalid transition: {self._state.value} -> {target.value}")
        self._state = target
        return self._state
