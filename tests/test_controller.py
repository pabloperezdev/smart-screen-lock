from smart_screen_lock.audit import AuditLogger
from smart_screen_lock.config import AppConfig
from smart_screen_lock.controller import ApplicationController
from smart_screen_lock.detector import SequenceDetector
from smart_screen_lock.lock import MockLockService
from smart_screen_lock.state import State


def make_controller(values, timeout=5):
    lock = MockLockService()
    audit = AuditLogger()
    controller = ApplicationController(
        AppConfig(
            absence_timeout_seconds=timeout,
            presence_confirmation_count=2,
            absence_confirmation_count=2,
        ),
        SequenceDetector(values),
        lock,
        audit,
    )
    controller.start()
    return controller, lock, audit


def test_absence_locks_once_after_timeout():
    controller, lock, audit = make_controller([True, False, False, False, False, False, False])
    controller.tick(now=0)
    controller.tick(now=1)
    assert controller.tick(now=2).state == State.ABSENCE_DETECTED
    controller.tick(now=6)
    result = controller.tick(now=7)
    assert result.state == State.LOCKED
    assert result.lock_requested is True
    assert lock.requests == 1
    assert [event["event"] for event in audit.events][-1] == "lock_requested"


def test_return_before_timeout_cancels_absence():
    controller, lock, _ = make_controller([False, False, True, True])
    controller.tick(now=0)
    assert controller.tick(now=1).state == State.ABSENCE_DETECTED
    controller.tick(now=2)
    assert controller.tick(now=3).state == State.MONITORING
    assert lock.requests == 0


def test_camera_error_never_locks_or_unlocks():
    class BrokenDetector:
        def detect(self):
            raise RuntimeError("camera unavailable")

    lock = MockLockService()
    controller = ApplicationController(AppConfig(), BrokenDetector(), lock, AuditLogger())
    controller.start()
    result = controller.tick(now=0)
    assert result.state == State.CAMERA_ERROR
    assert result.present is None
    assert lock.requests == 0


def test_session_resumed_only_after_explicit_confirmation():
    controller, _, _ = make_controller([False, False, False])
    controller.tick(now=0)
    controller.tick(now=1)
    assert controller.tick(now=6).state == State.LOCKED
    controller.session_resumed()
    assert controller.state == State.MONITORING
