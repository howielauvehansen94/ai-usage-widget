"""Collect Google Antigravity account quotas through the authenticated agy CLI."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def resolve_antigravity() -> str | None:
    """Plasma's PATH may not include the default agy installation directory."""
    configured = os.environ.get("AGY_BIN", "").strip()
    if configured:
        binary = shutil.which(os.path.expanduser(configured))
        if binary:
            return binary
    return shutil.which("agy") or shutil.which(str(Path.home() / ".local/bin/agy"))


def reset_time(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).isoformat()
    except ValueError:
        return None


def parse_limits(groups: list[Any]) -> list[dict[str, Any]]:
    limits = []
    for group in groups:
        if not isinstance(group, dict) or not isinstance(group.get("buckets"), list):
            continue
        for bucket in group["buckets"]:
            if not isinstance(bucket, dict):
                continue
            remaining = bucket.get("remaining_fraction")
            if type(remaining) not in (float, int) or not 0 <= remaining <= 1:
                continue
            window = bucket.get("window")
            if window == "weekly":
                label, minutes = "Weekly", 10080
            elif window == "5h":
                label, minutes = "5-hour", 300
            else:
                label, minutes = str(window or "Quota"), None
            group_name = str(group.get("name") or "").strip()
            full_label = f"{group_name} · {label}" if group_name else label
            limits.append({
                "id": str(bucket.get("id") or full_label),
                "label": full_label,
                "groupName": group_name,
                "windowLabel": label,
                "usedPercent": round((1 - remaining) * 100, 6),
                "windowMinutes": minutes,
                "resetsAt": reset_time(bucket.get("reset_time")),
            })
    return limits


def account_usage(binary: str) -> dict[str, Any]:
    try:
        result = subprocess.run(
            [binary, "usage", "--json"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=12,
            check=True,
        )
        payload = json.loads(result.stdout)
    except subprocess.TimeoutExpired:
        return {"status": "error", "message": "Antigravity quota lookup timed out.", "limits": []}
    except (OSError, subprocess.CalledProcessError, ValueError):
        return {
            "status": "error",
            "message": "Could not read Antigravity quotas. Check sign-in and run agy usage --json in a terminal.",
            "limits": [],
        }

    command = payload.get("command") if isinstance(payload, dict) else None
    data = command.get("data") if isinstance(command, dict) else None
    groups = data.get("groups") if isinstance(data, dict) else None
    if not isinstance(groups, list) or payload.get("status") != "SUCCESS":
        return {"status": "error", "message": "Unexpected response from agy usage.", "limits": []}
    limits = parse_limits(groups)
    if not limits:
        return {"status": "unavailable", "message": "Antigravity reported no percentage quotas.", "limits": []}
    return {"status": "ok", "message": "", "limits": limits}


def collect(binary: str, skip_remote: bool = False) -> dict[str, Any]:
    account = (
        {"status": "skipped", "message": "Account lookup skipped.", "limits": []}
        if skip_remote
        else account_usage(binary)
    )
    return {
        "schemaVersion": 1,
        "provider": {
            "id": "antigravity", "name": "Google Antigravity", "shortName": "Antigravity",
            "icon": "applications-development",
        },
        "updatedAt": datetime.now(timezone.utc).isoformat(),
        "account": account,
        # The CLI's top-level token counters only describe the current invocation.
        "localActivity": {"scope": "machine", "totals": {}, "daily": [], "models": []},
    }
