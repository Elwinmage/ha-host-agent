"""Pending package updates (apt, dnf), without root and without refreshing the indexes."""

from __future__ import annotations

import os
import re
import shutil
import tempfile
from dataclasses import dataclass, field
from typing import Any

from host_agent.collectors.base import Collector, CommandRunner, run_command
from host_agent.config import UpdatesConfig
from host_agent.i18n import Translator
from host_agent.model import WARNING, CollectorResult, EntitySpec, Issue, Reading, problem_reading

KEY = "updates"
# Package names listed in the attributes (the counts are always exact)
MAX_LISTED = 50


@dataclass
class Pending:
    manager: str
    packages: list[str] = field(default_factory=list)
    security: list[str] = field(default_factory=list)


# Ubuntu phases some updates in over several days: apt lists them as upgradable but holds
# them back ("The following upgrades have been deferred due to phasing:" + indented names)
PHASING_HEADER = re.compile(r"due to phasing", re.I)


def deferred_packages(text: str) -> set[str]:
    """Names listed in the 'deferred due to phasing' block(s) of an apt simulation."""
    names: set[str] = set()
    in_block = False
    for line in text.splitlines():
        if PHASING_HEADER.search(line) and not line.startswith(" "):
            in_block = True
        elif in_block and line.startswith(" "):
            names.update(line.split())
        else:
            in_block = False
    return names


def dnf_env() -> list[str]:
    """`env` prefix giving dnf a writable HOME, whatever the host layout.

    The agent runs as a system user without a home directory, under
    ProtectHome=read-only and ProtectSystem=strict. Even for a cache-only
    query, dnf5 insists on creating $HOME/.local/state and fails with
    "Read-only file system" when $HOME is not writable, which is what happens
    on image-based systems (Fedora Atomic, Bazzite...) where /home is
    /var/home. The service state directory is writable; /tmp (private to the
    unit) is the fallback when the agent runs outside systemd.
    """
    base = os.environ.get("STATE_DIRECTORY", "").split(":")[0] or tempfile.gettempdir()
    return [
        "env",
        f"HOME={base}",
        f"XDG_STATE_HOME={base}/dnf-state",
        f"XDG_CACHE_HOME={base}/dnf-cache",
        f"XDG_CONFIG_HOME={base}/dnf-config",
    ]


def parse_apt_simulation(text: str) -> Pending:
    """`apt-get -s dist-upgrade`: 'Inst pkg [old] (new Debian:13.1/stable-security [amd64])'.

    Only what can really be installed is counted: packages deferred by phasing are left out.
    """
    pending = Pending("apt")
    deferred = deferred_packages(text)
    for line in text.splitlines():
        if not line.startswith("Inst "):
            continue
        name = line.split()[1]
        if name in deferred:
            continue
        pending.packages.append(name)
        origin = line[line.find("(") :] if "(" in line else ""
        if re.search(r"[-/]security", origin, re.I):
            pending.security.append(name)
    return pending


def parse_dnf(check_update: str, security: str) -> Pending:
    """`dnf -q check-update` (exit 100 when updates) and `dnf -q updateinfo list --security`."""
    pending = Pending("dnf")
    for line in check_update.splitlines():
        parts = line.split()
        if len(parts) == 3 and "." in parts[0] and not line.startswith(" "):
            pending.packages.append(parts[0].rsplit(".", 1)[0])
        elif line.startswith("Obsoleting"):
            break
    for line in security.splitlines():
        parts = line.split()
        if len(parts) >= 3:
            pending.security.append(parts[-1])
    return pending


class UpdatesCollector(Collector):
    name = "updates"

    def __init__(
        self, cfg: UpdatesConfig, translate: Translator, runner: CommandRunner = run_command
    ) -> None:
        super().__init__(translate, runner)
        self.cfg = cfg

    @property
    def interval(self) -> int:
        return self.cfg.interval

    def pending(self) -> Pending | None:
        if shutil.which("apt-get"):
            # LC_ALL=C: the phasing block header is parsed in its untranslated form
            res = self.run(
                ["env", "LC_ALL=C", "apt-get", "-s", "-o", "Debug::NoLocking=1", "dist-upgrade"], 300
            )
            if res.returncode != 0:
                raise RuntimeError(f"apt-get -s: {res.stderr.strip()[:200]}")
            return parse_apt_simulation(res.stdout)
        if shutil.which("dnf"):
            res = self.run([*dnf_env(), "dnf", "-q", "-C", "check-update"], 300)
            if res.returncode not in (0, 100):
                raise RuntimeError(f"dnf check-update: {res.stderr.strip()[:200]}")
            sec = self.run([*dnf_env(), "dnf", "-q", "-C", "updateinfo", "list", "--security"], 300)
            return parse_dnf(res.stdout, sec.stdout if sec.returncode == 0 else "")
        return None

    def collect(self) -> CollectorResult:
        pending = self.pending()
        if pending is None:
            return CollectorResult()
        issues: list[Issue] = []
        if pending.security and self.cfg.security_is_warning:
            issues.append(
                Issue(
                    KEY, "security_updates", WARNING, self.t("security_updates", count=len(pending.security))
                )
            )
        common: dict[str, Any] = {"subject": KEY, "subject_label": "updates"}
        attrs = {
            "kind": "updates",
            "manager": pending.manager,
            "security_count": len(pending.security),
            "packages": pending.packages[:MAX_LISTED],
            "security_packages": pending.security[:MAX_LISTED],
        }
        return CollectorResult(
            entities=[
                EntitySpec(
                    KEY,
                    "binary_sensor",
                    self.t("updates_problem"),
                    device_class="problem",
                    icon="mdi:package-up",
                    role="problem",
                    **common,
                ),
                EntitySpec(
                    f"{KEY}_pending",
                    "sensor",
                    self.t("updates_pending"),
                    state_class="measurement",
                    icon="mdi:package-up",
                    **common,
                ),
                EntitySpec(
                    f"{KEY}_security",
                    "sensor",
                    self.t("updates_security"),
                    state_class="measurement",
                    icon="mdi:shield-alert",
                    **common,
                ),
            ],
            readings=[
                problem_reading(KEY, issues, attrs),
                Reading(f"{KEY}_pending", len(pending.packages)),
                Reading(f"{KEY}_security", len(pending.security)),
            ],
            issues=issues,
        )
