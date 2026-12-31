from __future__ import annotations

import sys
from typing import Protocol


class LockService(Protocol):
    def lock(self) -> bool:
        """Request native session lock. Return True when request succeeded."""


class MockLockService:
    """Safe default for tests and simulation: records requests, locks nothing."""

    def __init__(self) -> None:
        self.requests = 0

    def lock(self) -> bool:
        self.requests += 1
        return True


class WindowsLockService:
    """Call the native Windows LockWorkStation API.

    This only locks the session. It never unlocks, captures credentials, or
    replaces Windows authentication / Windows Hello.
    """

    def lock(self) -> bool:
        if sys.platform != "win32":
            raise RuntimeError("native lock is only available on Windows")
        import ctypes

        return bool(ctypes.windll.user32.LockWorkStation())
