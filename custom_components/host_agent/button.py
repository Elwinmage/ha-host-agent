"""Buttons: restart the agent, reboot, suspend or power off the host, wake it up, update its packages."""

from __future__ import annotations

from typing import Any

from homeassistant.components.button import ButtonDeviceClass, ButtonEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import HostAgentConfigEntry
from .const import (
    CONF_ALLOW_REBOOT,
    CONF_ALLOW_UPGRADE,
    CONF_WAKE_FALLBACK,
    CONF_WAKE_ON_LAN,
    DOMAIN,
    SHUTDOWN_POWEROFF,
    SHUTDOWN_SUSPEND,
)
from .entity import HostAgentEntity
from .runtime import HostAgentRuntime, shutdown_modes, wake_supported


async def async_setup_entry(
    hass: HomeAssistant, entry: HostAgentConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    runtime = entry.runtime_data
    # Refreshing the package lists installs nothing: always there (the helper refuses on non-apt hosts)
    entities: list[ButtonEntity] = [RestartAgentButton(runtime), UpdateListsButton(runtime)]
    # Opt-in per host: the entity does not exist unless the option is on
    if entry.options.get(CONF_ALLOW_REBOOT):
        entities.append(RebootHostButton(runtime))
    if entry.options.get(CONF_ALLOW_UPGRADE):
        entities.append(UpgradePackagesButton(runtime))
    # Suspending or powering off only makes sense when the host can be woken up again from here
    if entry.options.get(CONF_WAKE_ON_LAN) and wake_supported(dict(entry.data)):
        entities.append(WakeHostButton(runtime))
        modes = shutdown_modes(dict(entry.options))
        if SHUTDOWN_SUSPEND in modes:
            entities.append(SuspendHostButton(runtime))
        if SHUTDOWN_POWEROFF in modes:
            entities.append(PowerOffHostButton(runtime))
    _remove_dropped(hass, entry, {entity.unique_id for entity in entities})
    async_add_entities(entities)


# Opt-in buttons: when their option is turned off, their registry entry goes too (otherwise it
# lingers as a restored, unavailable entity)
OPT_IN_KEYS = ("reboot_host", "upgrade_packages", "wake_host", "suspend_host", "poweroff_host")


def _remove_dropped(hass: HomeAssistant, entry: HostAgentConfigEntry, kept: set[str | None]) -> None:
    registry = er.async_get(hass)
    for key in OPT_IN_KEYS:
        unique_id = f"{entry.unique_id}_{key}"
        if unique_id in kept:
            continue
        entity_id = registry.async_get_entity_id("button", DOMAIN, unique_id)
        if entity_id:
            registry.async_remove(entity_id)


class RestartAgentButton(HostAgentEntity, ButtonEntity):
    _attr_device_class = ButtonDeviceClass.RESTART
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, runtime: HostAgentRuntime) -> None:
        super().__init__(runtime, "restart_agent")

    async def async_press(self) -> None:
        await self.runtime.async_restart()


class _CardButton(HostAgentEntity, ButtonEntity):
    """Button the host card finds through its attributes (its entity id is not derived from the node)."""

    _attr_entity_category = EntityCategory.CONFIG
    action: str

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"node_id": self.runtime.node_id, "action": self.action}


class RebootHostButton(_CardButton):
    """Reboots the whole host (not just the agent) through the restricted helper."""

    _attr_device_class = ButtonDeviceClass.RESTART
    action = "reboot"

    def __init__(self, runtime: HostAgentRuntime) -> None:
        super().__init__(runtime, "reboot_host")

    @property
    def available(self) -> bool:
        return self.runtime.agent.online is True

    async def async_press(self) -> None:
        await self.runtime.async_reboot()


class _SleepButton(_CardButton):
    """Puts the host down until Wake-on-LAN (or the fallback alarm) brings it back."""

    @property
    def available(self) -> bool:
        return self.runtime.agent.online is True

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        # The card tells in its confirmation whether the host comes back on its own
        return {
            **super().extra_state_attributes,
            "wake_fallback": int(self.runtime.entry.options.get(CONF_WAKE_FALLBACK) or 0),
        }


class SuspendHostButton(_SleepButton):
    """Suspends the host to RAM; only offered on hosts that Wake-on-LAN can bring back."""

    _attr_icon = "mdi:sleep"
    action = SHUTDOWN_SUSPEND

    def __init__(self, runtime: HostAgentRuntime) -> None:
        super().__init__(runtime, "suspend_host")

    async def async_press(self) -> None:
        await self.runtime.async_suspend()


class PowerOffHostButton(_SleepButton):
    """Powers the host off; only offered on hosts that Wake-on-LAN can bring back."""

    _attr_icon = "mdi:power-standby"
    action = SHUTDOWN_POWEROFF

    def __init__(self, runtime: HostAgentRuntime) -> None:
        super().__init__(runtime, "poweroff_host")

    async def async_press(self) -> None:
        await self.runtime.async_poweroff()


class WakeHostButton(_CardButton):
    """Wake-on-LAN: only meaningful while the host is offline."""

    action = "wake"

    def __init__(self, runtime: HostAgentRuntime) -> None:
        super().__init__(runtime, "wake_host")

    @property
    def available(self) -> bool:
        return self.runtime.agent.online is not True

    async def async_press(self) -> None:
        await self.runtime.async_wake()


class UpdateListsButton(_CardButton):
    """apt-get update: refreshes the package lists, so the pending count is accurate."""

    action = "apt_update"

    def __init__(self, runtime: HostAgentRuntime) -> None:
        super().__init__(runtime, "update_lists")

    @property
    def available(self) -> bool:
        # Stays available while an upgrade runs: the card reads its progress from the attributes
        return self.runtime.agent.online is True

    async def async_press(self) -> None:
        await self.runtime.async_apt_update()


class UpgradePackagesButton(_CardButton):
    """apt-get upgrade in the background (opt-in); the result is in the attributes and an event."""

    _attr_icon = "mdi:package-up"
    action = "apt_upgrade"

    def __init__(self, runtime: HostAgentRuntime) -> None:
        super().__init__(runtime, "upgrade_packages")

    @property
    def available(self) -> bool:
        # Stays available while an upgrade runs: the card reads its progress from the attributes
        return self.runtime.agent.online is True

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        upgrade = self.runtime.upgrade
        return {
            **super().extra_state_attributes,
            "upgrade_state": upgrade.get("state", "idle"),
            "upgrade_started": upgrade.get("started"),
            "upgrade_finished": upgrade.get("finished"),
            "upgrade_exit": upgrade.get("exit"),
            "upgrade_log": upgrade.get("log", []),
        }

    async def async_press(self) -> None:
        await self.runtime.async_apt_upgrade()
