from __future__ import annotations

import json
from datetime import datetime, timedelta

import pytest

from host_agent.collectors import build_collectors
from host_agent.collectors.phones import PhonesCollector
from host_agent.config import ConfigError, PhonesConfig, Thresholds, parse_config

NOW = datetime(2026, 12, 25, 14, 0).astimezone()


def ago(**delta) -> int:
    return int((NOW - timedelta(**delta)).timestamp())


@pytest.fixture
def phone(tmp_path, t_en):
    """Write a status file as phone-backup does, and collect it."""
    status = tmp_path / "status"
    status.mkdir()

    def collect(translate=t_en, slug="galaxy-elwin", cfg=None, **values):
        data = {"name": "Galaxy Elwin", "last_seen": ago(hours=1), **values}
        (status / f"{slug}.json").write_text(json.dumps(data), encoding="utf-8")
        cfg = cfg or PhonesConfig()
        cfg.status_dir = str(status)
        return PhonesCollector(cfg, translate, now=lambda: NOW).collect()

    return collect


def codes(result) -> dict[str, str]:
    return {i.code: i.severity for i in result.issues}


def test_recent_backup(phone, tmp_path):
    image = tmp_path / "vault/20261225-120000"
    image.mkdir(parents=True)
    (image / "summary").write_text(
        "Backup-begin: 2026-12-25 12:00:00\nBackup-complete: 2026-12-25 12:01:00\nStatus: success\n"
    )
    result = phone(
        last_success=ago(hours=2),
        files=12000,
        size_bytes=5_000_000_000,
        battery=80,
        sections=["Contacts", "Photos"],
        known_sections=["Contacts", "Photos", "WhatsApp"],
        vault=str(tmp_path / "vault"),
    )
    assert [e.key for e in result.entities] == ["phone_galaxy_elwin", "phone_galaxy_elwin_last_success"]
    problem, last = result.readings
    assert problem.state == "OFF" and result.issues == []
    assert problem.attrs["kind"] == "phone" and problem.attrs["phone"] == "Galaxy Elwin"
    assert problem.attrs["images"] == 1
    assert len(problem.attrs["history"]) == 14
    assert problem.attrs["history"][-1]["status"] == "success"
    assert datetime.fromisoformat(last.state) == NOW - timedelta(hours=2)


@pytest.mark.parametrize(
    ("days", "expected"),
    [(2.9, {}), (3, {"phone_outdated": "warning"}), (7, {"phone_outdated": "critical"})],
)
def test_age(phone, days, expected):
    assert codes(phone(last_success=ago(days=days))) == expected


def test_never_backed_up(phone):
    assert codes(phone(paired=ago(days=1))) == {}
    result = phone(paired=ago(days=8))
    assert codes(result) == {"phone_never": "critical"}
    assert result.readings[1].state is None


def test_error_only_when_it_lasts(phone):
    assert codes(phone(last_success=ago(hours=3), error="timeout")) == {}
    assert codes(phone(last_success=ago(days=2), error="disk full")) == {"phone_error": "warning"}


def test_lost_sections(phone, t_fr):
    values = {
        "last_success": ago(hours=1),
        "sections": ["Photos"],
        "known_sections": ["Contacts", "Photos", "Future", "WhatsApp"],
    }
    result = phone(t_fr, **values)
    assert codes(result) == {"phone_sections": "warning"}
    assert "contacts, Future" in result.issues[0].message
    assert codes(phone(cfg=PhonesConfig(check_sections=False), **values)) == {}


def test_exclude_and_status_of_older_receivers(phone):
    assert phone(cfg=PhonesConfig(exclude=["Galaxy Elwin"])).entities == []
    assert phone(cfg=PhonesConfig(exclude=["galaxy-elwin"])).entities == []
    # 0.1.0 has neither the pairing date, nor the vault, nor the known sections
    assert codes(phone(last_success=True, sections=None)) == {}


def test_not_installed(tmp_path, t_en):
    assert PhonesCollector(PhonesConfig(status_dir=str(tmp_path / "none")), t_en).collect().entities == []


def test_damaged_status_is_reported(tmp_path, t_en):
    (tmp_path / "a.json").write_text("[]")
    with pytest.raises(ValueError, match="mapping"):
        PhonesCollector(PhonesConfig(status_dir=str(tmp_path)), t_en).collect()


def test_config(t_en):
    cfg = parse_config({"collectors": {"phones": {"max_age_days": {"warning": 5, "critical": 10}}}})
    assert cfg.phones.max_age_days == Thresholds(5, 10)
    assert "phones" in [c.name for c in build_collectors(cfg, t_en)]
    off = parse_config({"collectors": {"phones": {"enabled": False}}})
    assert "phones" not in [c.name for c in build_collectors(off, t_en)]
    for bad in ({"history_days": 0}, {"max_age_days": {"warning": 9}}, {"unknown": 1}):
        with pytest.raises(ConfigError):
            parse_config({"collectors": {"phones": bad}})
