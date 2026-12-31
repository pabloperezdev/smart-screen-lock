from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AppConfig:
    absence_timeout_seconds: float = 60.0
    detection_interval_seconds: float = 0.5
    presence_confirmation_count: int = 3
    absence_confirmation_count: int = 3
    camera_index: int = 0
    enable_native_lock: bool = False

    def __post_init__(self) -> None:
        if self.absence_timeout_seconds <= 0:
            raise ValueError("absence_timeout_seconds must be positive")
        if self.detection_interval_seconds <= 0:
            raise ValueError("detection_interval_seconds must be positive")
        if self.presence_confirmation_count < 1:
            raise ValueError("presence_confirmation_count must be at least 1")
        if self.absence_confirmation_count < 1:
            raise ValueError("absence_confirmation_count must be at least 1")
        if self.camera_index < 0:
            raise ValueError("camera_index cannot be negative")

    @classmethod
    def from_json_file(cls, path: str | Path) -> "AppConfig":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("configuration root must be a JSON object")
        allowed = set(cls.__dataclass_fields__)
        unknown = set(data) - allowed
        if unknown:
            raise ValueError(f"unknown configuration keys: {sorted(unknown)}")
        return cls(**data)
