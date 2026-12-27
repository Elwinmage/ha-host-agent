"""Host actions (reboot, suspend, power off, Wake-on-LAN, package updates) and kernel rules set from the card."""

from __future__ import annotations

import asyncio
import json
from unittest.mock import patch

import pytest
from conftest import entry_data
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_capture_events,
    async_fire_mqtt_message,
)

try:
    import probatio as vol  # Home Assistant 2026.10+
except ImportError:
    import voluptuous as vol  # type: ignore[no-redef,unused-ignore]

from custom_components.host_agent import remote
from custom_components.host_agent.const import DOMAIN
from custom_components.host_agent.events import EVENT_PROBLEM
from custom_components.host_agent.wol import magic_packet

pytestmark = pytest.mark.parametrize("expected_lingering_timers", [True])

REBOOT = "button.serveur_de_sauvegarde_reboot_host"
SUSPEND = "button.serveur_de_sauvegarde_suspend_host"
POWEROFF = "button.serveur_de_sauvegarde_power_off_host"
WAKE = "button.serveur_de_sauvegarde_wake_host"
UPDATE_LISTS = "button.serveur_de_sauvegarde_update_package_lists"
UPGRADE = "button.serveur_de_sauvegarde_upgrade_packages"
OPTIONS = {"auto_update": False, "language": "fr", "collectors": {}}


async def setup(hass: HomeAssistant, options: dict | None = None, **data) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id="0123456789abcdef",
        title="Serveur de sauvegarde",
        data=entry_data(**data),
        options={**OPTIONS, **(options or {})},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def online(hass: HomeAssistant, up: bool = True) -> None:
    async_fire_mqtt_message(hass, "host_agent/bkup/availability", "online" if up else "offline")


# --------------------------------------------------------------------------- #
# Wake-on-LAN packet
# --------------------------------------------------------------------------- #


def test_magic_packet() -> None:
    packet = magic_packet("DC:a6:32:00-00-01")
    assert len(packet) == 102
    assert packet[:6] == b"\xff" * 6
    assert packet[6:] == bytes.fromhex("dca632000001") * 16
    with pytest.raises(ValueError):
        magic_packet("dc:a6:32")


# --------------------------------------------------------------------------- #
# Reboot
# --------------------------------------------------------------------------- #


async def test_reboot_button_is_opt_in(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    await setup(hass)
    assert hass.states.get(REBOOT) is None
    assert hass.states.get(WAKE) is None


async def test_reboot_asks_the_helper_and_plans_the_outage(
    hass: HomeAssistant, mqtt_mock, fake_remote
) -> None:
    entry = await setup(hass, {"allow_reboot": True})
    online(hass)
    await hass.async_block_till_done()
    state = hass.states.get(REBOOT)
    assert state.state != "unavailable"
    # found by the card through its attributes
    assert state.attributes["node_id"] == "bkup" and state.attributes["action"] == "reboot"
    runtime = entry.runtime_data
    assert not runtime.reboot_planned

    await hass.services.async_call("button", "press", {"entity_id": REBOOT}, blocking=True)
    fake_remote.reboot.assert_awaited_once()
    assert runtime.reboot_planned

    # the offline and back online transitions of the host are flagged as planned
    online(hass, False)
    await hass.async_block_till_done()
    assert runtime.reboot_planned
    assert hass.states.get(REBOOT).state == "unavailable"  # nothing to reboot while it is down
    online(hass)
    await hass.async_block_till_done()
    assert runtime.reboot_planned  # still planned for the "back online" event
    # then the flag lapses shortly after the host is back
    assert runtime._reboot_deadline is not None
    with patch("custom_components.host_agent.runtime.time.monotonic", return_value=1e9):
        assert not runtime.reboot_planned


# --------------------------------------------------------------------------- #
# Suspend (hosts that Wake-on-LAN can bring back)
# --------------------------------------------------------------------------- #


async def test_suspend_needs_wake_on_lan(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    await setup(hass, {"allow_reboot": True})
    assert hass.states.get(SUSPEND) is None


async def test_suspend_asks_the_helper_and_plans_a_long_outage(
    hass: HomeAssistant, mqtt_mock, fake_remote
) -> None:
    entry = await setup(hass, {"wake_on_lan": True})
    online(hass)
    await hass.async_block_till_done()
    state = hass.states.get(SUSPEND)
    assert state.state != "unavailable"
    assert state.attributes["node_id"] == "bkup" and state.attributes["action"] == "suspend"
    runtime = entry.runtime_data
    assert not runtime.outage_planned

    await hass.services.async_call("button", "press", {"entity_id": SUSPEND}, blocking=True)
    fake_remote.suspend.assert_awaited_once()
    assert runtime.suspend_planned and runtime.outage_planned

    # the host sleeps for as long as it takes: no deadline while it is offline
    online(hass, False)
    await hass.async_block_till_done()
    assert hass.states.get(SUSPEND).state == "unavailable"
    assert hass.states.get(WAKE).state != "unavailable"
    with patch("custom_components.host_agent.runtime.time.monotonic", return_value=1e9):
        assert runtime.suspend_planned

    # back after the wake up: still planned for a short while, then the flag lapses
    online(hass)
    await hass.async_block_till_done()
    assert runtime.suspend_planned
    with patch("custom_components.host_agent.runtime.time.monotonic", return_value=1e9):
        assert not runtime.suspend_planned and not runtime.outage_planned


async def test_suspend_without_a_fallback_leaves_the_clock_alone(
    hass: HomeAssistant, mqtt_mock, fake_remote
) -> None:
    await setup(hass, {"wake_on_lan": True})
    online(hass)
    await hass.async_block_till_done()
    assert hass.states.get(SUSPEND).attributes["wake_fallback"] == 0

    await hass.services.async_call("button", "press", {"entity_id": SUSPEND}, blocking=True)
    fake_remote.suspend.assert_awaited_once()
    fake_remote.arm_wake_alarm.assert_not_awaited()


async def test_fallback_alarm_is_armed_then_disarmed_on_the_way_back(
    hass: HomeAssistant, mqtt_mock, fake_remote
) -> None:
    await setup(hass, {"wake_on_lan": True, "wake_fallback": 45})
    online(hass)
    await hass.async_block_till_done()
    assert hass.states.get(SUSPEND).attributes["wake_fallback"] == 45

    await hass.services.async_call("button", "press", {"entity_id": SUSPEND}, blocking=True)
    assert fake_remote.arm_wake_alarm.await_args.args[1] == 45
    fake_remote.suspend.assert_awaited_once()

    # Woken by the magic packet before the alarm fired: it must not fire later on
    online(hass, False)
    await hass.async_block_till_done()
    online(hass)
    await hass.async_block_till_done()
    assert fake_remote.arm_wake_alarm.await_count == 2
    assert fake_remote.arm_wake_alarm.await_args.args[1] == 0


async def test_host_stays_up_when_the_fallback_alarm_cannot_be_armed(
    hass: HomeAssistant, mqtt_mock, fake_remote
) -> None:
    await setup(hass, {"wake_on_lan": True, "wake_fallback": 45})
    online(hass)
    await hass.async_block_till_done()
    fake_remote.arm_wake_alarm.side_effect = remote.RemoteError("rtcwake is not available on this host")
    with pytest.raises(HomeAssistantError, match="rtcwake"):
        await hass.services.async_call("button", "press", {"entity_id": SUSPEND}, blocking=True)
    # The promised safety net is missing: better awake than asleep and unreachable
    fake_remote.suspend.assert_not_awaited()


async def test_a_refused_suspend_leaves_no_alarm_behind(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    await setup(hass, {"wake_on_lan": True, "wake_fallback": 45})
    online(hass)
    await hass.async_block_till_done()
    fake_remote.suspend.side_effect = remote.RemoteError("a dirvish backup is running, suspend refused")
    with pytest.raises(HomeAssistantError, match="backup is running"):
        await hass.services.async_call("button", "press", {"entity_id": SUSPEND}, blocking=True)
    assert [call.args[1] for call in fake_remote.arm_wake_alarm.await_args_list] == [45, 0]


async def test_suspend_refused_while_packages_are_upgrading(
    hass: HomeAssistant, mqtt_mock, fake_remote
) -> None:
    entry = await setup(hass, {"wake_on_lan": True})
    online(hass)
    await hass.async_block_till_done()
    entry.runtime_data.upgrade = {"state": "running"}
    with pytest.raises(HomeAssistantError, match="upgrade is running"):
        await hass.services.async_call("button", "press", {"entity_id": SUSPEND}, blocking=True)
    fake_remote.suspend.assert_not_awaited()


# --------------------------------------------------------------------------- #
# Shutdown modes chosen per host: none, suspend, power off or both
# --------------------------------------------------------------------------- #


async def test_hosts_set_up_before_the_choice_keep_the_suspend_only(
    hass: HomeAssistant, mqtt_mock, fake_remote
) -> None:
    await setup(hass, {"wake_on_lan": True})
    assert hass.states.get(SUSPEND) is not None
    assert hass.states.get(POWEROFF) is None


async def test_no_shutdown_mode_keeps_the_wake_button_only(
    hass: HomeAssistant, mqtt_mock, fake_remote
) -> None:
    await setup(hass, {"wake_on_lan": True, "shutdown_modes": []})
    assert hass.states.get(WAKE) is not None
    assert hass.states.get(SUSPEND) is None and hass.states.get(POWEROFF) is None


async def test_both_shutdown_modes(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    await setup(hass, {"wake_on_lan": True, "shutdown_modes": ["poweroff", "suspend"]})
    assert hass.states.get(SUSPEND) is not None and hass.states.get(POWEROFF) is not None


async def test_power_off_needs_wake_on_lan(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    await setup(hass, {"shutdown_modes": ["poweroff"]})
    assert hass.states.get(POWEROFF) is None


async def test_power_off_asks_the_helper_and_plans_a_long_outage(
    hass: HomeAssistant, mqtt_mock, fake_remote
) -> None:
    # unknown values (hand-edited options) are ignored
    entry = await setup(hass, {"wake_on_lan": True, "shutdown_modes": ["poweroff", "hibernate"]})
    assert hass.states.get(SUSPEND) is None
    online(hass)
    await hass.async_block_till_done()
    state = hass.states.get(POWEROFF)
    assert state.state != "unavailable"
    assert state.attributes["node_id"] == "bkup" and state.attributes["action"] == "poweroff"
    assert state.attributes["wake_fallback"] == 0
    runtime = entry.runtime_data

    await hass.services.async_call("button", "press", {"entity_id": POWEROFF}, blocking=True)
    fake_remote.poweroff.assert_awaited_once()
    fake_remote.suspend.assert_not_awaited()
    fake_remote.arm_wake_alarm.assert_not_awaited()
    assert runtime.suspend_planned and runtime.outage_planned

    online(hass, False)
    await hass.async_block_till_done()
    assert hass.states.get(POWEROFF).state == "unavailable"
    with patch("custom_components.host_agent.runtime.time.monotonic", return_value=1e9):
        assert runtime.outage_planned


async def test_power_off_arms_the_fallback_alarm_first(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    await setup(hass, {"wake_on_lan": True, "shutdown_modes": ["poweroff"], "wake_fallback": 30})
    online(hass)
    await hass.async_block_till_done()
    fake_remote.poweroff.side_effect = remote.RemoteError("a dirvish backup is running, power off refused")
    with pytest.raises(HomeAssistantError, match="backup is running"):
        await hass.services.async_call("button", "press", {"entity_id": POWEROFF}, blocking=True)
    # armed before, disarmed after the refusal
    assert [call.args[1] for call in fake_remote.arm_wake_alarm.await_args_list] == [30, 0]


async def test_a_mode_not_chosen_is_refused(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    entry = await setup(hass, {"wake_on_lan": True, "shutdown_modes": ["suspend"]})
    with pytest.raises(HomeAssistantError, match="poweroff is not allowed"):
        await entry.runtime_data.async_poweroff()
    fake_remote.poweroff.assert_not_awaited()


async def test_shutdown_modes_in_the_options_flow(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    entry = await setup(hass, {"wake_on_lan": True})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": "general"})
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            "auto_update": False,
            "language": "fr",
            "allow_reboot": False,
            "allow_upgrade": False,
            "wake_on_lan": True,
            "shutdown_modes": ["poweroff"],
        },
    )
    assert result["type"] == "create_entry"
    assert entry.options["shutdown_modes"] == ["poweroff"]
    await hass.async_block_till_done()
    assert hass.states.get(POWEROFF) is not None and hass.states.get(SUSPEND) is None


async def test_event_carries_the_planned_flag(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    entry = await setup(hass, {"allow_reboot": True})
    discovery = {
        "dev": {"ids": ["host_agent_bkup"], "name": "bkup", "cns": [["mac", "dc:a6:32:00:00:01"]]},
        "o": {"name": "ha-host-agent"},
        "avty_t": "host_agent/bkup/availability",
        "cmps": {
            "problem": {
                "p": "binary_sensor",
                "unique_id": "host_agent_bkup_problem",
                "default_entity_id": "binary_sensor.bkup_problem",
                "name": "Problem",
                "device_class": "problem",
                "state_topic": "host_agent/bkup/state/problem",
                "value_template": "{{ value_json.state }}",
                "payload_on": "ON",
                "payload_off": "OFF",
            }
        },
    }
    async_fire_mqtt_message(hass, "homeassistant/device/bkup/config", json.dumps(discovery))
    await hass.async_block_till_done()
    online(hass)
    async_fire_mqtt_message(hass, "host_agent/bkup/state/problem", json.dumps({"state": "OFF", "attrs": {}}))
    await hass.async_block_till_done()
    events = async_capture_events(hass, EVENT_PROBLEM)

    online(hass, False)  # a real outage
    await hass.async_block_till_done()
    online(hass)
    await hass.async_block_till_done()
    assert [(e.data["transition"], e.data["planned"]) for e in events] == [
        ("offline", False),
        ("online", False),
    ]

    events.clear()
    await hass.services.async_call("button", "press", {"entity_id": REBOOT}, blocking=True)
    online(hass, False)
    await hass.async_block_till_done()
    online(hass)
    await hass.async_block_till_done()
    assert [(e.data["transition"], e.data["planned"]) for e in events] == [
        ("offline", True),
        ("online", True),
    ]
    assert entry.runtime_data.reboot_planned


async def test_outdated_helper_is_explained(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    await setup(hass, {"allow_reboot": True})
    online(hass)
    await hass.async_block_till_done()
    fake_remote.reboot.side_effect = remote.RemoteError("usage: host-agent-admin status|install ...")
    with pytest.raises(HomeAssistantError, match="outdated"):
        await hass.services.async_call("button", "press", {"entity_id": REBOOT}, blocking=True)


# --------------------------------------------------------------------------- #
# Wake-on-LAN button
# --------------------------------------------------------------------------- #


async def test_wake_button(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    await setup(hass, {"wake_on_lan": True, "wol_broadcast": "192.168.0.255"})
    online(hass)
    await hass.async_block_till_done()
    assert hass.states.get(WAKE).state == "unavailable"  # the host is up: nothing to wake
    online(hass, False)
    await hass.async_block_till_done()
    assert hass.states.get(WAKE).state != "unavailable"
    assert hass.states.get(WAKE).attributes["action"] == "wake"
    with patch("custom_components.host_agent.runtime.send_magic_packet") as send:
        await hass.services.async_call("button", "press", {"entity_id": WAKE}, blocking=True)
    send.assert_called_once_with("dc:a6:32:00:00:01", "192.168.0.255")


async def test_no_wake_on_raspberry_pi_or_without_mac(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    await setup(hass, {"wake_on_lan": True}, model="Raspberry Pi 5 Model B Rev 1.0")
    assert hass.states.get(WAKE) is None


async def test_no_wake_without_mac(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    await setup(hass, {"wake_on_lan": True}, mac=None)
    assert hass.states.get(WAKE) is None


# --------------------------------------------------------------------------- #
# Kernel log rules
# --------------------------------------------------------------------------- #


async def test_set_kernel_rule(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    entry = await setup(hass)

    async def call(**data):
        await hass.services.async_call(DOMAIN, "set_kernel_rule", {"node_id": "bkup", **data}, blocking=True)

    await call(category="usb", mode="threshold", threshold=4)
    # validated and applied by the agent on the host first
    config = fake_remote.configure.await_args.args[1]
    assert "threshold: 4" in config and "usb:" in config and "kernel:" in config
    assert entry.options["collectors"]["kernel"]["rules"] == {"usb": {"threshold": 4}}

    await call(category="ata", mode="ignore")
    assert entry.options["collectors"]["kernel"]["rules"] == {
        "usb": {"threshold": 4},
        "ata": {"ignore": True},
    }
    await call(category="usb", mode="remove")
    assert entry.options["collectors"]["kernel"]["rules"] == {"ata": {"ignore": True}}
    await call(category="ata", mode="remove")
    # the last rule removed: no empty section left behind
    assert "rules" not in entry.options["collectors"]["kernel"]


async def test_set_disk_threshold(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    entry = await setup(hass)

    async def call(**data):
        await hass.services.async_call(
            DOMAIN, "set_disk_threshold", {"node_id": "bkup", **data}, blocking=True
        )

    # a disk with a few stable reallocated sectors stops warning below the ceiling
    await call(disk="WD-WCC4N1234567", attribute=5, threshold=8)
    config = fake_remote.configure.await_args.args[1]
    assert "device_attribute_thresholds:" in config and "WD-WCC4N1234567" in config
    assert entry.options["collectors"]["smart"]["device_attribute_thresholds"] == {
        "WD-WCC4N1234567": {"5": 8}
    }

    # the selector sends the attribute id as a string, and a disk can hold several
    await call(disk="WD-WCC4N1234567", attribute="197", threshold=2)
    await call(disk="/dev/sdb", attribute=5, threshold=1)
    assert entry.options["collectors"]["smart"]["device_attribute_thresholds"] == {
        "WD-WCC4N1234567": {"5": 8, "197": 2},
        "/dev/sdb": {"5": 1},
    }

    # no threshold: back to the common setting, and no empty section left behind
    await call(disk="WD-WCC4N1234567", attribute=5)
    await call(disk="WD-WCC4N1234567", attribute=197)
    assert entry.options["collectors"]["smart"]["device_attribute_thresholds"] == {"/dev/sdb": {"5": 1}}
    await call(disk="/dev/sdb", attribute=5)
    assert "device_attribute_thresholds" not in entry.options["collectors"]["smart"]


async def test_set_disk_threshold_errors(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    await setup(hass)
    with pytest.raises(ServiceValidationError, match="No loaded"):
        await hass.services.async_call(
            DOMAIN, "set_disk_threshold", {"node_id": "nope", "disk": "sda", "attribute": 5}, blocking=True
        )
    # only the attributes the agent watches
    with pytest.raises(vol.Invalid):
        await hass.services.async_call(
            DOMAIN, "set_disk_threshold", {"node_id": "bkup", "disk": "sda", "attribute": 9}, blocking=True
        )
    fake_remote.configure.side_effect = remote.RemoteError("invalid agent configuration")
    with pytest.raises(HomeAssistantError, match="refused"):
        await hass.services.async_call(
            DOMAIN,
            "set_disk_threshold",
            {"node_id": "bkup", "disk": "sda", "attribute": 5, "threshold": 2},
            blocking=True,
        )


async def test_set_kernel_rule_errors(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    entry = await setup(hass)
    with pytest.raises(ServiceValidationError, match="No loaded"):
        await hass.services.async_call(
            DOMAIN, "set_kernel_rule", {"node_id": "nope", "category": "usb", "mode": "ignore"}, blocking=True
        )
    with pytest.raises(ServiceValidationError, match="threshold"):
        await hass.services.async_call(
            DOMAIN,
            "set_kernel_rule",
            {"node_id": "bkup", "category": "usb", "mode": "threshold"},
            blocking=True,
        )
    # critical categories cannot be hidden
    with pytest.raises(vol.Invalid):
        await hass.services.async_call(
            DOMAIN, "set_kernel_rule", {"node_id": "bkup", "category": "io", "mode": "ignore"}, blocking=True
        )
    # the agent refuses the configuration: nothing is saved
    fake_remote.configure.side_effect = remote.RemoteError("invalid agent configuration")
    with pytest.raises(HomeAssistantError, match="refused"):
        await hass.services.async_call(
            DOMAIN, "set_kernel_rule", {"node_id": "bkup", "category": "usb", "mode": "ignore"}, blocking=True
        )
    assert entry.options["collectors"] == {}


# --------------------------------------------------------------------------- #
# Options
# --------------------------------------------------------------------------- #


async def test_options_general_and_kernel_rules(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    entry = await setup(
        hass, {"collectors": {"kernel": {"rules": {"usb": {"threshold": 4}, "ata": {"ignore": True}}}}}
    )
    result = await hass.config_entries.options.async_init(entry.entry_id)
    # the rules created from the card are listed in the menu
    assert "kernel_rules" in result["menu_options"]

    result = await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": "general"})
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            "auto_update": False,
            "language": "fr",
            "allow_reboot": True,
            "wake_on_lan": True,
            "wol_broadcast": "not-an-ip",
        },
    )
    assert result["errors"] == {"wol_broadcast": "invalid_broadcast"}
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            "auto_update": False,
            "language": "fr",
            "allow_reboot": True,
            "wake_on_lan": True,
            "wol_broadcast": "192.168.0.255",
        },
    )
    assert result["type"] == "create_entry"
    assert entry.options["allow_reboot"] is True and entry.options["wol_broadcast"] == "192.168.0.255"
    await hass.async_block_till_done()
    assert hass.states.get(REBOOT) is not None and hass.states.get(WAKE) is not None

    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "kernel_rules"}
    )
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"remove": ["usb"]})
    assert result["type"] == "create_entry"
    assert entry.options["collectors"]["kernel"]["rules"] == {"ata": {"ignore": True}}


# --------------------------------------------------------------------------- #
# Package updates
# --------------------------------------------------------------------------- #


def assert_refresh_asked(mqtt_mock) -> None:
    # Newer Home Assistant versions add keyword arguments (message_expiry_interval): compare the positional ones
    assert any(
        call.args[:4] == ("host_agent/bkup/cmd/refresh", "PRESS", 1, False)
        for call in mqtt_mock.async_publish.call_args_list
    )


async def wait_for(hass: HomeAssistant, predicate, timeout: float = 3.0) -> None:
    for _ in range(int(timeout / 0.02)):
        if predicate():
            return
        await asyncio.sleep(0.02)
        await hass.async_block_till_done()
    raise AssertionError("condition not reached")


async def test_update_lists_is_always_there_and_asks_for_a_refresh(
    hass: HomeAssistant, mqtt_mock, fake_remote
) -> None:
    await setup(hass)
    online(hass)
    await hass.async_block_till_done()
    state = hass.states.get(UPDATE_LISTS)
    assert state.attributes["node_id"] == "bkup" and state.attributes["action"] == "apt_update"
    # the upgrade itself is opt-in
    assert hass.states.get(UPGRADE) is None

    await hass.services.async_call("button", "press", {"entity_id": UPDATE_LISTS}, blocking=True)
    fake_remote.apt_update.assert_awaited_once()
    # the agent is asked to recount the pending packages
    assert_refresh_asked(mqtt_mock)


async def test_update_lists_error_is_reported(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    await setup(hass)
    online(hass)
    await hass.async_block_till_done()
    fake_remote.apt_update.side_effect = remote.RemoteError("apt is not available on this host")
    with pytest.raises(HomeAssistantError, match="apt is not available"):
        await hass.services.async_call("button", "press", {"entity_id": UPDATE_LISTS}, blocking=True)
    fake_remote.apt_update.side_effect = remote.RemoteError("usage: host-agent-admin status|install")
    with pytest.raises(HomeAssistantError, match="outdated"):
        await hass.services.async_call("button", "press", {"entity_id": UPDATE_LISTS}, blocking=True)
    # the user is offered the re-authentication that reinstalls the helper
    await hass.async_block_till_done()
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert [flow["context"]["source"] for flow in flows] == ["reauth"]


async def test_upgrade_runs_in_the_background_and_reports(
    hass: HomeAssistant, mqtt_mock, fake_remote, monkeypatch
) -> None:
    monkeypatch.setattr("custom_components.host_agent.runtime.UPGRADE_POLL", 0.01)
    entry = await setup(hass, {"allow_upgrade": True})
    online(hass)
    await hass.async_block_till_done()
    events = async_capture_events(hass, "host_agent_upgrade")
    fake_remote.upgrade_status.side_effect = [
        {"state": "running", "started": "100"},
        {"state": "ok", "started": "100", "finished": "160", "exit": "0"},
    ]
    fake_remote.upgrade_log.return_value = "== apt-get upgrade\n0 upgraded\n"

    assert hass.states.get(UPGRADE).attributes["upgrade_state"] == "idle"
    await hass.services.async_call("button", "press", {"entity_id": UPGRADE}, blocking=True)
    fake_remote.apt_upgrade.assert_awaited_once()
    state = hass.states.get(UPGRADE)
    assert state.attributes["upgrade_state"] == "running"
    # nothing else can be started meanwhile
    with pytest.raises(HomeAssistantError, match="already running"):
        await hass.services.async_call("button", "press", {"entity_id": UPGRADE}, blocking=True)
    with pytest.raises(HomeAssistantError, match="upgrade is running"):
        await hass.services.async_call("button", "press", {"entity_id": UPDATE_LISTS}, blocking=True)

    await wait_for(hass, lambda: entry.runtime_data.upgrade["state"] == "ok")
    state = hass.states.get(UPGRADE)
    assert state.attributes["upgrade_state"] == "ok"
    assert state.attributes["upgrade_exit"] == "0"
    assert state.attributes["upgrade_log"] == ["== apt-get upgrade", "0 upgraded"]
    await wait_for(hass, lambda: bool(events))
    assert events[0].data["result"] == "ok" and events[0].data["node_id"] == "bkup"
    assert_refresh_asked(mqtt_mock)


async def test_failed_upgrade_fires_the_event(
    hass: HomeAssistant, mqtt_mock, fake_remote, monkeypatch
) -> None:
    monkeypatch.setattr("custom_components.host_agent.runtime.UPGRADE_POLL", 0.01)
    entry = await setup(hass, {"allow_upgrade": True})
    online(hass)
    await hass.async_block_till_done()
    events = async_capture_events(hass, "host_agent_upgrade")
    # an unreachable host (reboot, sshd restart) does not end the follow-up
    fake_remote.upgrade_status.side_effect = [
        None,
        {"state": "failed", "exit": "100"},
    ]
    from custom_components.host_agent.ssh import SshError

    fake_remote.upgrade_status.side_effect = [
        SshError("down"),
        {"state": "failed", "exit": "100"},
    ]
    fake_remote.upgrade_log.return_value = "E: broken\n"
    await hass.services.async_call("button", "press", {"entity_id": UPGRADE}, blocking=True)
    await wait_for(hass, lambda: entry.runtime_data.upgrade["state"] == "failed")
    await wait_for(hass, lambda: bool(events))
    assert events[0].data["result"] == "failed" and events[0].data["exit_code"] == "100"


async def test_upgrade_refused_while_a_backup_runs(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    entry = await setup(hass, {"allow_upgrade": True})
    online(hass)
    await hass.async_block_till_done()
    fake_remote.apt_upgrade.side_effect = remote.RemoteError("a dirvish backup is running, upgrade refused")
    with pytest.raises(HomeAssistantError, match="backup is running"):
        await hass.services.async_call("button", "press", {"entity_id": UPGRADE}, blocking=True)
    assert entry.runtime_data.upgrade["state"] == "idle"


async def test_upgrade_needs_the_option(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    entry = await setup(hass)
    with pytest.raises(HomeAssistantError, match="not enabled"):
        await entry.runtime_data.async_apt_upgrade()
    fake_remote.apt_upgrade.assert_not_awaited()


async def test_upgrade_in_progress_is_recovered_after_a_restart(
    hass: HomeAssistant, mqtt_mock, fake_remote, monkeypatch
) -> None:
    monkeypatch.setattr("custom_components.host_agent.runtime.UPGRADE_POLL", 0.01)
    monkeypatch.setattr("custom_components.host_agent.runtime.UPGRADE_RECOVER_DELAY", 0.01)
    fake_remote.upgrade_status.side_effect = [
        {"state": "running", "started": "100"},
        {"state": "ok", "started": "100", "finished": "160", "exit": "0"},
    ]
    entry = await setup(hass, {"allow_upgrade": True})
    await wait_for(hass, lambda: entry.runtime_data.upgrade["state"] == "ok")


async def test_upgrade_option_in_the_options_flow(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    entry = await setup(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": "general"})
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {"auto_update": False, "language": "fr", "allow_reboot": False, "allow_upgrade": True},
    )
    assert result["type"] == "create_entry"
    assert entry.options["allow_upgrade"] is True
    await hass.async_block_till_done()
    assert hass.states.get(UPGRADE) is not None


async def test_phones_in_the_options_flow(hass: HomeAssistant, mqtt_mock, fake_remote) -> None:
    entry = await setup(hass)
    flow = hass.config_entries.options
    result = await flow.async_init(entry.entry_id)
    assert "phones" in result["menu_options"]
    result = await flow.async_configure(result["flow_id"], {"next_step_id": "phones"})
    result = await flow.async_configure(result["flow_id"], {"age_warning": 9, "age_critical": 7})
    assert result["errors"] == {"age_warning": "warning_above_critical"}
    result = await flow.async_configure(result["flow_id"], {"age_warning": 5, "age_critical": 10})
    assert result["type"] == "create_entry"
    phones = entry.options["collectors"]["phones"]
    assert phones["max_age_days"] == {"warning": 5, "critical": 10}
    assert phones["status_dir"] == "/var/lib/phone-backup/status"
