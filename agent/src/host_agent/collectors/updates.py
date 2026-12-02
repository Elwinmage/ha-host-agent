"""Pending updates: packages (apt, dnf) or system image (ostree hosts), without root."""

from __future__ import annotations

import json
import os
import re
import shutil
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from host_agent.collectors.base import Collector, CommandRunner, run_command
from host_agent.config import UpdatesConfig
from host_agent.i18n import Translator
from host_agent.model import WARNING, CollectorResult, EntitySpec, Issue, Reading, problem_reading

KEY = "updates"
# Image-based systems (Fedora Atomic, Bazzite, bootc...): apt and dnf do not
# manage the system there, the whole image is replaced at once.
OSTREE_MARKER = Path("/run/ostree-booted")
# Package names listed in the attributes (the counts are always exact)
MAX_LISTED = 50


@dataclass
class Pending:
    manager: str
    packages: list[str] = field(default_factory=list)
    security: list[str] = field(default_factory=list)
    attrs: dict[str, Any] = field(default_factory=dict)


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


def tool_env() -> list[str]:
    """`env` prefix giving a writable HOME to the tools that need one.

    The agent runs as a system user without a home directory, under
    ProtectHome=read-only and ProtectSystem=strict. Even for a cache-only
    query, dnf5 insists on creating $HOME/.local/state and fails with
    "Read-only file system" when $HOME is not writable, which is what happens
    on image-based systems (Fedora Atomic, Bazzite...) where /home is
    /var/home; skopeo writes under $HOME too. The service state directory is
    writable; /tmp (private to the unit) is the fallback outside systemd.
    """
    base = os.environ.get("STATE_DIRECTORY", "").split(":")[0] or tempfile.gettempdir()
    return [
        "env",
        f"HOME={base}",
        f"XDG_STATE_HOME={base}/tool-state",
        f"XDG_CACHE_HOME={base}/tool-cache",
        f"XDG_CONFIG_HOME={base}/tool-config",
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


def booted_image(payload: str) -> dict[str, Any]:
    """Image reference, version and manifest digest of the booted deployment.

    Reads `rpm-ostree status --json`. The reference carries its ostree
    transport ("ostree-image-signed:docker://ghcr.io/ublue-os/bazzite:stable"):
    only the registry part is kept, so that it can be inspected as is. A
    deployment that is not a container image leaves the reference empty.
    """
    deployments: list[dict[str, Any]] = json.loads(payload).get("deployments") or []
    booted: dict[str, Any] = next((d for d in deployments if d.get("booted")), {})
    raw = str(booted.get("container-image-reference") or booted.get("origin") or "")
    meta = booted.get("base-commit-meta") or {}
    layered = booted.get("packages") or booted.get("requested-packages") or []
    return {
        "image": raw.rpartition("docker://")[2] if "docker://" in raw else "",
        "version": str(booted.get("version") or ""),
        "digest": str(meta.get("ostree.manifest-digest") or ""),
        "layered_packages": [str(name) for name in layered],
    }


def remote_image(payload: str) -> dict[str, str]:
    """Version label and manifest digest of `skopeo inspect`."""
    data = json.loads(payload)
    labels = data.get("Labels") or {}
    return {
        "version": str(labels.get("org.opencontainers.image.version") or ""),
        "digest": str(data.get("Digest") or ""),
    }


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

    def image_pending(self) -> Pending:
        """Image hosts: one update at a time, the booted image against the registry."""
        res = self.run(["rpm-ostree", "status", "--json"], 120)
        if res.returncode != 0:
            raise RuntimeError(f"rpm-ostree status: {res.stderr.strip()[:200]}")
        booted = booted_image(res.stdout)
        pending = Pending("rpm-ostree")
        pending.attrs = {
            "image": booted["image"],
            "current_version": booted["version"],
            "current_digest": booted["digest"],
            "layered_packages": booted["layered_packages"][:MAX_LISTED],
        }
        if not self.cfg.image_remote_check:
            pending.attrs["remote_check"] = "disabled"
            return pending
        if not booted["image"]:
            pending.attrs["remote_check"] = "the deployment is not a container image"
            return pending
        if not shutil.which("skopeo"):
            pending.attrs["remote_check"] = "skopeo is not installed"
            return pending
        res = self.run([*tool_env(), "skopeo", "inspect", "--no-tags", f"docker://{booted['image']}"], 300)
        if res.returncode != 0:
            pending.attrs["remote_check"] = f"skopeo inspect: {res.stderr.strip()[:200]}"
            return pending
        remote = remote_image(res.stdout)
        pending.attrs["available_version"] = remote["version"]
        pending.attrs["available_digest"] = remote["digest"]
        pending.attrs["remote_check"] = "ok"
        if remote["digest"] and booted["digest"]:
            # skopeo resolves the manifest of the running platform, which is the
            # very digest rpm-ostree recorded when it pulled the image: they are
            # directly comparable, and a rebuild keeping the same version label
            # is caught as well.
            newer = remote["digest"] != booted["digest"]
        else:
            newer = bool(remote["version"] and booted["version"] and remote["version"] != booted["version"])
        if newer:
            pending.packages.append(remote["version"] or remote["digest"][:19] or "system image")
        return pending

    def pending(self) -> Pending | None:
        if OSTREE_MARKER.exists() and shutil.which("rpm-ostree"):
            return self.image_pending()
        if shutil.which("apt-get"):
            # LC_ALL=C: the phasing block header is parsed in its untranslated form
            res = self.run(
                ["env", "LC_ALL=C", "apt-get", "-s", "-o", "Debug::NoLocking=1", "dist-upgrade"], 300
            )
            if res.returncode != 0:
                raise RuntimeError(f"apt-get -s: {res.stderr.strip()[:200]}")
            return parse_apt_simulation(res.stdout)
        if shutil.which("dnf"):
            res = self.run([*tool_env(), "dnf", "-q", "-C", "check-update"], 300)
            if res.returncode not in (0, 100):
                raise RuntimeError(f"dnf check-update: {res.stderr.strip()[:200]}")
            sec = self.run([*tool_env(), "dnf", "-q", "-C", "updateinfo", "list", "--security"], 300)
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
            **pending.attrs,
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
