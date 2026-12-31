from __future__ import annotations

from collections.abc import Iterable, Iterator
from typing import Protocol


class PresenceDetector(Protocol):
    def detect(self) -> bool:
        """Return True when a person/face is present in the current frame."""


class SequenceDetector:
    """Deterministic detector for simulation and tests."""

    def __init__(self, values: Iterable[bool]) -> None:
        self._values: Iterator[bool] = iter(values)
        self._last = False

    def detect(self) -> bool:
        self._last = next(self._values, self._last)
        return self._last


class OpenCVPresenceDetector:
    """Local webcam presence detection with OpenCV Haar cascade.

    Frames are processed in memory and discarded. No image is stored or sent
    anywhere. This detects presence only; it does not identify a person.
    """

    def __init__(self, camera_index: int = 0) -> None:
        try:
            import cv2
        except ImportError as exc:  # pragma: no cover - optional dependency
            raise RuntimeError("install the camera extra: pip install -e .[camera]") from exc
        self._cv2 = cv2
        self._capture = cv2.VideoCapture(camera_index)
        if not self._capture.isOpened():
            raise RuntimeError("camera unavailable")
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        self._cascade = cv2.CascadeClassifier(cascade_path)
        if self._cascade.empty():  # pragma: no cover - depends on OpenCV data
            raise RuntimeError("face cascade unavailable")

    def detect(self) -> bool:
        ok, frame = self._capture.read()
        if not ok or frame is None:
            raise RuntimeError("camera frame unavailable")
        gray = self._cv2.cvtColor(frame, self._cv2.COLOR_BGR2GRAY)
        faces = self._cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
        return len(faces) > 0

    def close(self) -> None:
        self._capture.release()
