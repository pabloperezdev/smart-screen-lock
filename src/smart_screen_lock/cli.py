from __future__ import annotations

import argparse
import time

from .audit import AuditLogger
from .config import AppConfig
from .controller import ApplicationController
from .detector import OpenCVPresenceDetector, SequenceDetector
from .lock import MockLockService, WindowsLockService
from .state import State


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Smart Screen Lock proof of concept")
    parser.add_argument("--config", help="Path to a JSON configuration file")
    parser.add_argument("--simulate", action="store_true", help="Run a deterministic simulation")
    parser.add_argument("--camera", action="store_true", help="Use the local webcam (presence only)")
    parser.add_argument(
        "--enable-native-lock",
        action="store_true",
        help="Actually request the native Windows lock. Default is a safe mock.",
    )
    parser.add_argument("--audit-log", help="Optional JSONL audit log path")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    config = AppConfig.from_json_file(args.config) if args.config else AppConfig(
        absence_timeout_seconds=5 if args.simulate else 60,
        presence_confirmation_count=2,
        absence_confirmation_count=2,
        enable_native_lock=args.enable_native_lock,
    )
    if args.enable_native_lock and not config.enable_native_lock:
        config = AppConfig(**{**config.__dict__, "enable_native_lock": True})

    detector = OpenCVPresenceDetector(config.camera_index) if args.camera else SequenceDetector(
        [True, True, False, False, False, False, False, False, False, False, False, False]
    )
    lock_service = WindowsLockService() if config.enable_native_lock else MockLockService()
    controller = ApplicationController(config, detector, lock_service, AuditLogger(args.audit_log))
    controller.start()

    try:
        if args.simulate or not args.camera:
            now = 0.0
            for _ in range(12):
                result = controller.tick(now=now)
                print(f"t={now:04.1f}s present={result.present} state={result.state.value}")
                now += 1.0
                if result.state == State.LOCKED:
                    break
        else:
            print("Monitoring presence locally. Press Ctrl+C to stop.")
            while controller.state != State.LOCKED:
                result = controller.tick()
                print(f"present={result.present} state={result.state.value}")
                time.sleep(config.detection_interval_seconds)
    except KeyboardInterrupt:
        print("Stopped by user.")
    finally:
        close = getattr(detector, "close", None)
        if close:
            close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
