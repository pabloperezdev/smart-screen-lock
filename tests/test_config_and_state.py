import pytest

from smart_screen_lock.config import AppConfig
from smart_screen_lock.state import State, StateManager


def test_config_rejects_unsafe_values():
    with pytest.raises(ValueError):
        AppConfig(absence_timeout_seconds=0)
    with pytest.raises(ValueError):
        AppConfig(presence_confirmation_count=0)


def test_state_manager_rejects_invalid_transition():
    manager = StateManager()
    with pytest.raises(ValueError):
        manager.transition(State.LOCKED)


def test_native_lock_disabled_by_default():
    assert AppConfig().enable_native_lock is False
