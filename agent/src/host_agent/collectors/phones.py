"""Phones collector: Android phones saved by phone-backup on this host.

The phone-backup receiver writes one status file per paired phone, removed when
the phone is revoked. The images follow the dirvish layout, hence the timeline.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import Any

from host_agent.collectors.base import Collector
from host_agent.collectors.dirvish import history, list_images
from host_agent.config import PhonesConfig, slugify
from host_agent.i18n import Translator
from host_agent.model import (
    WARNING,
    CollectorResult,
    EntitySpec,
    Issue,
    Reading,
    problem_reading,
)

# An interrupted transfer resumes by itself: an error matters only once the
# last complete backup is older than this
ERROR_GRACE_DAYS = 1
# Switched on and off in the application: not a permission that was lost
OPTIONAL_SECTIONS = {"WhatsApp"}


def _now() -> datetime:
    return datetime.now().astimezone()


def _time(value: Any) -> datetime | None:
    if isinstance(value, bool) or not isinstance(value, int | float) or value <= 0:
        return None
    try:
        return datetime.fromtimestamp(value).astimezone()
    except (OSError, OverflowError, ValueError):
        return None


def _iso(value: datetime | None) -> str | None:
    return value.isoformat() if value else None


def _strings(value: Any) -> list[str]:
    return [v for v in value if isinstance(v, str)] if isinstance(value, list) else []


class PhonesCollector(Collector):
    name = "phones"

    def __init__(self, cfg: PhonesConfig, translate: Translator, now: Callable[[], datetime] = _now) -> None:
        super().__init__(translate)
        self.cfg = cfg
        self.now = now

    @property
    def interval(self) -> int:
        return self.cfg.interval

    def collect(self) -> CollectorResult:
        result = CollectorResult()
        now = self.now()
        try:
            files = sorted(p for p in Path(self.cfg.status_dir).iterdir() if p.suffix == ".json")
        except FileNotFoundError:
            return result  # phone-backup is not installed on this host
        for path in files:
            # An unreadable file raises: the runner reports it and keeps the entities
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError(f"{path}: mapping expected")
            label = str(data.get("name") or path.stem)
            if path.stem in self.cfg.exclude or label in self.cfg.exclude:
                continue
            result.extend(self._phone(path.stem, label, data, now))
        return result

    def _section(self, name: str) -> str:
        key = f"phone_{name.lower()}"
        text = self.t(key)
        return name if text == key else text  # added by a newer phone-backup

    def _phone(self, slug: str, label: str, data: dict[str, Any], now: datetime) -> CollectorResult:
        key = f"phone_{slugify(slug)}"
        # Not persistent: a phone revoked on the server leaves without an alert
        common: dict[str, Any] = {"subject": key, "subject_label": label}
        entities = [
            EntitySpec(
                key,
                "binary_sensor",
                self.t("phone_problem", name=label),
                device_class="problem",
                icon="mdi:cellphone",
                role="problem",
                **common,
            ),
            EntitySpec(
                f"{key}_last_success",
                "sensor",
                self.t("phone_last_success", name=label),
                device_class="timestamp",
                icon="mdi:calendar-check",
                **common,
            ),
        ]
        last_ok = _time(data.get("last_success"))
        last_seen = _time(data.get("last_seen"))
        # Without any backup, the delay runs from the pairing
        since = last_ok or _time(data.get("paired")) or last_seen
        age = (now - since).total_seconds() / 86400 if since else None
        error = data.get("error")
        sections = _strings(data.get("sections"))
        lost = sorted(set(_strings(data.get("known_sections"))) - set(sections) - OPTIONAL_SECTIONS)

        issues: list[Issue] = []

        def add(code: str, severity: str, **kwargs: Any) -> None:
            issues.append(Issue(key, code, severity, self.t(code, **kwargs)))

        severity = self.cfg.max_age_days.check(age)
        if severity and age is not None:
            if last_ok:
                add(
                    "phone_outdated",
                    severity,
                    days=int(age),
                    seen=last_seen.strftime("%Y-%m-%d %H:%M") if last_seen else "?",
                )
            else:
                add("phone_never", severity, days=int(age))
        if error and age is not None and age >= ERROR_GRACE_DAYS:
            add("phone_error", WARNING, error=str(error)[:200])
        # Android withdraws the permissions of applications that are never opened
        if lost and last_ok and self.cfg.check_sections:
            add("phone_sections", WARNING, sections=", ".join(self._section(s) for s in lost))

        vault = data.get("vault")
        images = list_images(Path(vault), True) if isinstance(vault, str) and vault else []
        attrs = {
            "kind": "phone",
            "phone": label,
            "model": data.get("model"),
            "android": data.get("android"),
            "app_version": data.get("app_version"),
            "battery": data.get("battery"),
            "last_success": _iso(last_ok),
            "last_seen": _iso(last_seen),
            "last_error": error,
            "pending_files": data.get("pending_files") or 0,
            "skipped_files": data.get("skipped") or 0,
            "files": data.get("files"),
            "size_bytes": data.get("size_bytes"),
            "sections": sections,
            "lost_sections": lost,
            "path": vault,
            "images": len(images),
            "history": history(images, self.cfg.history_days, now),
            "warning_days": self.cfg.max_age_days.warning,
            "critical_days": self.cfg.max_age_days.critical,
        }
        return CollectorResult(
            entities=entities,
            readings=[
                problem_reading(key, issues, attrs),
                Reading(f"{key}_last_success", attrs["last_success"]),
            ],
            issues=issues,
        )
