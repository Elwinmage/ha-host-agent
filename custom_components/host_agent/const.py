"""Constants for the Host Agent integration."""

from __future__ import annotations

from typing import Final

DOMAIN: Final = "host_agent"

# MQTT contract version understood by this integration (see agent PROTOCOL_VERSION)
PROTOCOL_VERSION: Final = 1

ADMIN_USER: Final = "host-agent-admin"
HELPER: Final = "/usr/local/lib/host-agent/host-agent-admin"
INCOMING_DIR: Final = "/var/lib/host-agent-admin/incoming"
MIN_PYTHON: Final = (3, 11)

DEFAULT_SSH_PORT: Final = 22
DEFAULT_MQTT_PORT: Final = 1883
DEFAULT_BASE_TOPIC: Final = "host_agent"
DEFAULT_DISCOVERY_PREFIX: Final = "homeassistant"

# Config entry data
CONF_NODE_ID: Final = "node_id"
CONF_MACHINE_ID: Final = "machine_id"
CONF_MAC: Final = "mac"
CONF_HOST_KEY: Final = "host_key"
CONF_PRIVATE_KEY: Final = "private_key"
CONF_SUDO_PASSWORD: Final = "sudo_password"
CONF_MQTT_HOST: Final = "mqtt_host"
CONF_MQTT_PORT: Final = "mqtt_port"
CONF_MQTT_USERNAME: Final = "mqtt_username"
CONF_MQTT_PASSWORD: Final = "mqtt_password"
CONF_DEVICE_NAME: Final = "device_name"
CONF_DEPLOYED_VERSION: Final = "deployed_version"
CONF_MODEL: Final = "model"

# Options
CONF_AUTO_UPDATE: Final = "auto_update"
CONF_LANGUAGE: Final = "language"
CONF_COLLECTORS: Final = "collectors"
# Remote host actions (opt-in, per host)
CONF_ALLOW_REBOOT: Final = "allow_reboot"
CONF_WAKE_ON_LAN: Final = "wake_on_lan"
CONF_ALLOW_UPGRADE: Final = "allow_upgrade"
CONF_WOL_BROADCAST: Final = "wol_broadcast"
CONF_WAKE_FALLBACK: Final = "wake_fallback"
# How the host can be put to sleep from Home Assistant (Wake-on-LAN hosts only): none, one or both
CONF_SHUTDOWN_MODES: Final = "shutdown_modes"
SHUTDOWN_SUSPEND: Final = "suspend"
SHUTDOWN_POWEROFF: Final = "poweroff"
SHUTDOWN_MODES: Final = [SHUTDOWN_SUSPEND, SHUTDOWN_POWEROFF]
# Entries created before the choice existed had the suspend button with Wake-on-LAN
DEFAULT_SHUTDOWN_MODES: Final = [SHUTDOWN_SUSPEND]

LANGUAGES: Final = ["fr", "en"]

# Timings (seconds)
SSH_CONNECT_TIMEOUT: Final = 15
COMMAND_TIMEOUT: Final = 180
HEALTH_TIMEOUT: Final = 120
AUTO_UPDATE_DELAY: Final = 120
AUTO_UPDATE_RETRY: Final = 24 * 3600
# A reboot requested from Home Assistant is "planned" for this long (offline alerts muted)...
REBOOT_GRACE: Final = 15 * 60
# ...and this long after the agent reports again (so the "back online" event is planned too)
REBOOT_RETURN_GRACE: Final = 60

# Package upgrade: status polling while it runs (the host may reboot or lose SSH meanwhile)
UPGRADE_POLL: Final = 10
UPGRADE_MAX_SECONDS: Final = 3 * 3600
UPGRADE_RECOVER_DELAY: Final = 30
EVENT_UPGRADE: Final = "host_agent_upgrade"

DEFAULT_WOL_BROADCAST: Final = "255.255.255.255"
WOL_PORT: Final = 9
# Fallback wake up: longest delay (minutes) the hardware clock may be armed for when the
# host is suspended or powered off from Home Assistant, so a failing Wake-on-LAN never locks the host away
WAKE_FALLBACK_MAX: Final = 1440

SERVICE_SET_KERNEL_RULE: Final = "set_kernel_rule"
SERVICE_SET_DISK_THRESHOLD: Final = "set_disk_threshold"
# Kernel message categories a rule can hide (the critical ones, filesystem and io, are protected)
KERNEL_RULE_CATEGORIES: Final = ["nvme", "ata", "usb", "power", "custom"]
KERNEL_RULE_MODES: Final = ["ignore", "threshold", "remove"]
# ATA attributes the agent watches, and whose per-disk ceiling can be raised
DISK_ATTRIBUTE_IDS: Final = [5, 187, 197, 198]

ISSUE_HOST_KEY: Final = "host_key_changed"
ISSUE_PROTOCOL: Final = "protocol_mismatch"
PROJECT_URL: Final = "https://github.com/Elwinmage/ha-host-agent"
