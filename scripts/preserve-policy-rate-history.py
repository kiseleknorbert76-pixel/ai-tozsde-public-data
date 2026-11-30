#!/usr/bin/env python3
"""Keep the last verified Fed/ECB policy-rate history through source outages.

Current observations keep their own status. Only the dated history is carried
forward, and it is explicitly marked stale so consumers can label it honestly.
"""
from __future__ import annotations

import copy
import json
import re
import subprocess
import sys
from pathlib import Path

TARGETS = ("DFEDTARL", "DFEDTARU", "ECBDFR")
DATE_RE = re.compile(r"^\\d{4}-\\d{2}-\\d{2}$")


def valid_history(history: object) -> bool:
    if not isinstance(history, dict) or history.get("unit") != "percent":
        return False
    points = history.get("points")
    if not isinstance(points, list) or len(points) < 2:
        return False
    dates = []
    for point in points:
        if not isinstance(point, dict) or not DATE_RE.fullmatch(str(point.get("date", ""))):
            return False
        value = point.get("value")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not -5 <= value <= 30:
            return False
        dates.append(point["date"])
    return dates == sorted(set(dates))


def policy_rates(document: dict) -> dict:
    for series in document.get("series", []):
        if isinstance(series, dict) and series.get("key") == "ecb_eur_usd":
            rates = series.get("policy_rates")
            return rates if isinstance(rates, dict) else {}
    return {}


def main() -> int:
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "official-sources.json")
    current = json.loads(path.read_text(encoding="utf-8"))
    try:
        old_text = subprocess.check_output(
            ["git", "show", "HEAD^:official-sources.json"], text=True, stderr=subprocess.DEVNULL
        )
        previous = json.loads(old_text)
    except (subprocess.CalledProcessError, json.JSONDecodeError):
        return 0

    current_rates = policy_rates(current)
    previous_rates = policy_rates(previous)
    changed = False

    for key in TARGETS:
        current_item = current_rates.get(key)
        previous_item = previous_rates.get(key)
        if not isinstance(current_item, dict) or not isinstance(previous_item, dict):
            continue

        current_history = current_item.get("history")
        previous_history = previous_item.get("history")

        if current_item.get("status") == "ok" and current_item.get("history_status") == "ok" and valid_history(current_history):
            if current_history.get("stale") or current_item.get("history_status") != "ok":
                current_history.pop("stale", None)
                current_history.pop("last_verified_at", None)
                changed = True
            continue

        if not valid_history(previous_history):
            continue

        if valid_history(current_history) and current_history.get("stale") is True:
            continue

        history = copy.deepcopy(previous_history)
        history["stale"] = True
        history["last_verified_at"] = (
            previous_history.get("last_verified_at")
            or previous_item.get("history_verified_at")
            or previous.get("checked_at")
        )
        current_item["history"] = history
        current_item["history_status"] = "stale"
        changed = True

    if changed:
        path.write_text(json.dumps(current, ensure_ascii=False, separators=(",", ":")) + "\\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
