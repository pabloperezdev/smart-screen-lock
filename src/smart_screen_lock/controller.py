from __future__ import annotations

import time
from dataclasses import dataclass

from .audit import AuditLogger
from .config import AppConfig
from .detector import PresenceDetector
from .lock import LockService, MockLockService
from .state import State, StateManager


@dataclass
class TickResult:
    state: State
    present: bool | None
    lock_requested: bool = False


class ApplicationController:
    """Coordinate presence observations, absence timing, and native lock.

    Safety rules:
    - camera failure never unlocks anything;
    - lock is requested at most once per absence episode;
    - returning presence only resumes monitoring after the caller confirms
      the Windows session is active again (``session_resumed``).
    """

    def __init__(
        self,
        config: AppConfig,
        detector: PresenceDetector,
        lock_service: LockService | None = None,
        audit: AuditLogger | None = None,
    ) -> None:
        self.config = config
        self.detector = detector
        self.lock_service = lock_service or MockLockService()
        self.audit = audit or AuditLogger()
        self.states = StateManager()
        self._present_streak = 0
        self._absent_streak = 0
        self._absence_started_at: float | None = None
        self._lock_requested = False

    @property
    def state(self) -> State:
        return self.states.state

    def start(self) -> None:
        self.states.transition(State.MONITORING)
        self.audit.record("application_started", native_lock=self.config.enable_native_lock)

    def tick(self, now: float | None = None) -> TickResult:
        now = time.monotonic() if now is None else now
        if self.state == State.INITIALIZING:
            self.start()
        try:
            present = self.detector.detect()
        except Exception as exc:
            if self.state != State.CAMERA_ERROR:
                self.states.transition(State.CAMERA_ERROR)
                self.audit.record("camera_error", error=str(exc))
            return TickResult(self.state, None)

        if self.state == State.CAMERA_ERROR:
            self.states.transition(State.MONITORING)
            self.audit.record("camera_recovered")

        if present:
            self._present_streak += 1
            self._absent_streak = 0
            if (
                self.state == State.ABSENCE_DETECTED
                and self._present_streak >= self.config.presence_confirmation_count
            ):
                self._absence_started_at = None
                self.states.transition(State.MONITORING)
                self.audit.record("absence_cancelled")
            return TickResult(self.state, True)

        self._absent_streak += 1
        self._present_streak = 0
        if self.state == State.MONITORING and self._absent_streak >= self.config.absence_confirmation_count:
            self._absence_started_at = now
            self._lock_requested = False
            self.states.transition(State.ABSENCE_DETECTED)
            self.audit.record("absence_detected")

        if (
            self.state == State.ABSENCE_DETECTED
            and self._absence_started_at is not None
            and now - self._absence_started_at >= self.config.absence_timeout_seconds
            and not self._lock_requested
        ):
            self._lock_requested = True
            self.states.transition(State.LOCKING)
            success = self.lock_service.lock()
            self.audit.record("lock_requested", success=success)
            if success:
                self.states.transition(State.LOCKED)
            else:
                self.states.transition(State.OPERATIONAL_ERROR)
                self.audit.record("lock_failed")
            return TickResult(self.state, False, lock_requested=True)

        return TickResult(self.state, False)

    def session_resumed(self) -> None:
        """Call only after Windows authentication/session activity is confirmed."""
        if self.state == State.LOCKED:
            self._absence_started_at = None
            self._lock_requested = False
            self._absent_streak = 0
            self.states.transition(State.MONITORING)
            self.audit.record("session_resumed")
