"""Host Agent: install, configure and update ha-host-agent on Linux hosts."""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path

from homeassistant.components import mqtt

try:
    # Home Assistant 2026.10+ validates schemas with probatio (voluptuous-compatible)
    import probatio as vol
except ImportError:  # older Home Assistant
    import voluptuous as vol  # type: ignore[no-redef,unused-ignore]
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import ConfigEntryNotReady, HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.service import async_register_admin_service
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from . import remote
from .bundle import BundleError, load_bundle
from .const import (
    CONF_NODE_ID,
    DEFAULT_DISCOVERY_PREFIX,
    DISK_ATTRIBUTE_IDS,
    DOMAIN,
    KERNEL_RULE_CATEGORIES,
    KERNEL_RULE_MODES,
    SERVICE_SET_DISK_THRESHOLD,
    SERVICE_SET_KERNEL_RULE,
)
from .events import ProblemEvents
from .runtime import HostAgentRuntime
from .ssh import SshError

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.UPDATE, Platform.BUTTON]

type HostAgentConfigEntry = ConfigEntry[HostAgentRuntime]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
CARD_FILE = Path(__file__).parent / "frontend" / "host-agent-card.js"
CARD_URL = f"/{DOMAIN}/frontend/host-agent-card.js"


SET_KERNEL_RULE_SCHEMA = vol.Schema(
    {
        vol.Required("node_id"): cv.string,
        vol.Required("category"): vol.In(KERNEL_RULE_CATEGORIES),
        vol.Required("mode"): vol.In(KERNEL_RULE_MODES),
        vol.Optional("threshold"): cv.positive_int,
    }
)


SET_DISK_THRESHOLD_SCHEMA = vol.Schema(
    {
        vol.Required("node_id"): cv.string,
        vol.Required("disk"): cv.string,
        # The card and the service selector send the id as a string
        vol.Required("attribute"): vol.All(vol.Coerce(int), vol.In(DISK_ATTRIBUTE_IDS)),
        vol.Optional("threshold"): cv.positive_int,
    }
)


def _entry_for_node(hass: HomeAssistant, node_id: str) -> HostAgentConfigEntry:
    entry = next(
        (
            e
            for e in hass.config_entries.async_entries(DOMAIN)
            if e.data.get(CONF_NODE_ID) == node_id and e.state is ConfigEntryState.LOADED
        ),
        None,
    )
    if entry is None:
        raise ServiceValidationError(f"No loaded Host Agent host with node id '{node_id}'")
    return entry


async def _async_set_disk_threshold(hass: HomeAssistant, call: ServiceCall) -> None:
    """Accept a number of weak sectors on one disk, instead of warning from the first one."""
    entry = _entry_for_node(hass, call.data["node_id"])
    await entry.runtime_data.async_set_disk_threshold(
        call.data["disk"], call.data["attribute"], call.data.get("threshold")
    )


async def _async_set_kernel_rule(hass: HomeAssistant, call: ServiceCall) -> None:
    """Hide the warnings of a kernel message category on a host, or give them a threshold."""
    entry = _entry_for_node(hass, call.data["node_id"])
    mode = call.data["mode"]
    rule: dict[str, object] | None
    if mode == "ignore":
        rule = {"ignore": True}
    elif mode == "threshold":
        if "threshold" not in call.data:
            raise ServiceValidationError("'threshold' is required with the 'threshold' mode")
        rule = {"threshold": call.data["threshold"]}
    else:
        rule = None
    await entry.runtime_data.async_set_kernel_rule(call.data["category"], rule)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the Lovelace card and load it in every frontend session (no resource to declare)."""

    async def set_kernel_rule(call: ServiceCall) -> None:
        await _async_set_kernel_rule(hass, call)

    async def set_disk_threshold(call: ServiceCall) -> None:
        await _async_set_disk_threshold(hass, call)

    async_register_admin_service(
        hass, DOMAIN, SERVICE_SET_KERNEL_RULE, set_kernel_rule, SET_KERNEL_RULE_SCHEMA
    )
    async_register_admin_service(
        hass, DOMAIN, SERVICE_SET_DISK_THRESHOLD, set_disk_threshold, SET_DISK_THRESHOLD_SCHEMA
    )
    if hass.http is None or "frontend" not in hass.config.components:
        return True
    if not await hass.async_add_executor_job(CARD_FILE.is_file):
        _LOGGER.warning(
            "Card not found in %s (run 'npm run build' in card/ for a development checkout)", CARD_FILE
        )
        return True
    from homeassistant.components.frontend import add_extra_js_url
    from homeassistant.components.http import StaticPathConfig

    version = (await async_get_integration(hass, DOMAIN)).version
    await hass.http.async_register_static_paths([StaticPathConfig(CARD_URL, str(CARD_FILE), True)])
    # The version busts the browser cache after each update of the integration
    add_extra_js_url(hass, f"{CARD_URL}?v={version}")
    return True


async def async_setup_entry(hass: HomeAssistant, entry: HostAgentConfigEntry) -> bool:
    if not await mqtt.async_wait_for_mqtt_client(hass):
        raise ConfigEntryNotReady("MQTT is not available")
    try:
        bundle = await hass.async_add_executor_job(load_bundle)
    except BundleError as err:
        raise ConfigEntryNotReady(str(err)) from err

    runtime = HostAgentRuntime(hass, entry, bundle)
    await runtime.async_start()
    entry.runtime_data = runtime
    # host_agent_problem events: alert automations without an entity list
    entry.async_on_unload(ProblemEvents(hass, entry).async_start())
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def _async_options_updated(hass: HomeAssistant, entry: HostAgentConfigEntry) -> None:
    # The options flow already pushed the agent configuration; only refresh entities
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: HostAgentConfigEntry) -> bool:
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    runtime = getattr(entry, "runtime_data", None)
    if unloaded and runtime is not None:
        await runtime.async_stop()
    return unloaded


async def async_remove_entry(hass: HomeAssistant, entry: HostAgentConfigEntry) -> None:
    """Uninstall the agent and remove its MQTT device (best effort)."""
    try:
        bundle = await hass.async_add_executor_job(load_bundle)
        runtime = HostAgentRuntime(hass, entry, bundle)
        async with asyncio.timeout(60):
            await runtime.async_uninstall(purge=True)
    except (BundleError, SshError, HomeAssistantError, OSError, TimeoutError, remote.RemoteError) as err:
        _LOGGER.warning("%s: could not uninstall the agent: %s", entry.title, err)
    try:
        # Empty retained discovery document: HA deletes the MQTT device and its entities
        await mqtt.async_publish(
            hass,
            f"{DEFAULT_DISCOVERY_PREFIX}/device/{entry.data[CONF_NODE_ID]}/config",
            "",
            qos=1,
            retain=True,
        )
    except HomeAssistantError as err:
        _LOGGER.warning("%s: could not remove the MQTT device: %s", entry.title, err)
