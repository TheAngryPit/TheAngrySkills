#!/usr/bin/env python3
"""Check external skill-audit tool versions without installing them."""

from __future__ import annotations

import json
import subprocess
import sys
from dataclasses import dataclass, asdict


@dataclass
class ToolCheck:
    package: str
    version: str | None
    modified: str | None
    ok: bool
    error: str | None = None


def npm_view(package: str) -> ToolCheck:
    try:
        result = subprocess.run(
            ["npm", "view", package, "version", "time", "--json"],
            check=True,
            timeout=30,
            capture_output=True,
            text=True,
        )
        payload = json.loads(result.stdout)
        if not isinstance(payload, dict) or not isinstance(payload.get("version"), str) or not payload["version"].strip():
            raise ValueError("npm response is missing a valid version")
        times = payload.get("time")
        if times is not None and not isinstance(times, dict):
            raise ValueError("npm response has malformed time metadata")
        modified = (times or {}).get("modified")
        if modified is not None and not isinstance(modified, str):
            raise ValueError("npm response has malformed modified timestamp")
        return ToolCheck(package=package, version=payload["version"], modified=modified, ok=True)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        return ToolCheck(package=package, version=None, modified=None, ok=False, error=str(exc))


def main() -> int:
    checks = [npm_view("@spboyer/sensei")]
    print(json.dumps({"checks": [asdict(check) for check in checks]}, indent=2))
    return 0 if all(check.ok for check in checks) else 1


if __name__ == "__main__":
    sys.exit(main())
