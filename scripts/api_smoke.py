"""Live API smoke test used by scripts/run_system_tests.ps1.

Usage: python scripts/api_smoke.py [base_url] [image_path]
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import requests


def wait_for_health(base: str, attempts: int = 40) -> dict:
    last = None
    for _ in range(attempts):
        try:
            r = requests.get(f"{base}/api/v1/health", timeout=2)
            if r.ok:
                return r.json()
        except Exception as exc:  # noqa: BLE001
            last = exc
        time.sleep(0.5)
    raise SystemExit(f"backend health check failed: {last}")


def main() -> int:
    base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    image = Path(sys.argv[2]) if len(sys.argv) > 2 else None

    health = wait_for_health(base)
    print("health:", json.dumps(health, ensure_ascii=True))

    if image and image.exists():
        with open(image, "rb") as fh:
            r = requests.post(
                f"{base}/api/v1/predict",
                files={"file": (image.name, fh, "image/jpeg")},
                timeout=120,
            )
        print("predict status:", r.status_code)
        # ensure_ascii keeps output safe on non-UTF8 (e.g. cp1252) consoles
        print("predict body:", json.dumps(r.json(), ensure_ascii=True)[:900])
        if not r.ok:
            return 1
    else:
        print("no image provided; skipped predict call")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
