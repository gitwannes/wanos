# --- file: core/event_handlers/integration_handlers.py ---
import time
from typing import Any, Optional, Set, Tuple
from loguru import logger
from core.models import Event, EventType
from logic.alert_manager import AlertManager


def _emit_integration_toggle_alerts(
    manager: Any,
    *,
    integration: str,
    display_name: str,
    is_enabled: bool,
    raw_error: Optional[str] = None,
    turned_phrase: Optional[str] = None,
) -> Tuple[bool, Set[str]]:
    """
    G14: disable rows use ERROR: (bell-only) + integration/kind for READY chip;
    successful enable always emits a success "turned ON" bell.
    """
    state_changed = False
    domains: Set[str] = set()
    state_str = "ON" if is_enabled else "OFF"
    color = "🟢" if is_enabled else "⚪"
    phrase = turned_phrase or f"{display_name} Integration turned {state_str}"

    if (not is_enabled) and raw_error:
        ch, dom = AlertManager.process_alert(
            manager._state,
            f"ERROR: {raw_error}",
            integration=integration,
            kind="integration_disabled",
        )
        state_changed |= ch
        domains |= dom

    ch, dom = AlertManager.process_alert(
        manager._state,
        f"{color} {phrase}",
        integration=integration if is_enabled else None,
        kind="integration_enabled" if is_enabled else None,
    )
    state_changed |= ch
    domains |= dom
    return state_changed, domains


async def handle_automations_toggled(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}
    is_enabled = payload.get("enabled", True)
    state_str = "ON" if is_enabled else "OFF"
    manager._state.system.automations_enabled = is_enabled
    state_changed = True
    changed_domains = {"system"}

    color = "🟢" if is_enabled else "⚪"
    ch, dom = AlertManager.process_alert(manager._state, f"{color} Automations engine turned {state_str}")
    state_changed |= ch
    changed_domains |= dom

    from core.logger import automation_logger
    automation_logger.info(f"Master Toggle -> Automations Engine set to {state_str}")
    return state_changed, changed_domains


async def handle_rfxcom_toggled(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()
    is_enabled = payload.get("enabled", False)

    if is_enabled and not manager._state.system.rfxcom_connected:
        await manager.logger.warning("🟡 [Native RFX] Command rejected: USB Transceiver is offline or unplugged.")
        ch, dom = AlertManager.process_alert(manager._state, "🟡 Command rejected: RFXCOM Transceiver is offline.")
        state_changed |= ch
        changed_domains |= dom
    else:
        manager._state.system.rfxcom_integration_enabled = is_enabled
        state_changed = True
        changed_domains.add("system")

        ch, dom = _emit_integration_toggle_alerts(
            manager,
            integration="rfxcom",
            display_name="Native RFXCOM Engine",
            is_enabled=is_enabled,
            raw_error=payload.get("error_msg"),
            turned_phrase=(
                f"Native RFXCOM Engine turned {'ON' if is_enabled else 'OFF'}"
            ),
        )
        state_changed |= ch
        changed_domains |= dom

    return state_changed, changed_domains


async def handle_owm_toggled(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()
    is_enabled = payload.get("enabled", False)

    if is_enabled and not manager._state.system.wanos_mqtt_connected:
        await manager.logger.warning("🟡 [OWM] Command rejected: Local WanOS broker is offline.")
        ch, dom = AlertManager.process_alert(manager._state, "🟡 Command rejected: WanOS Broker is offline.")
        state_changed |= ch
        changed_domains |= dom
    else:
        manager._state.system.owm_integration_enabled = is_enabled
        state_changed = True
        changed_domains.add("system")

        ch, dom = _emit_integration_toggle_alerts(
            manager,
            integration="owm",
            display_name="OWM",
            is_enabled=is_enabled,
            raw_error=payload.get("error_msg"),
        )
        state_changed |= ch
        changed_domains |= dom

    return state_changed, changed_domains


async def handle_hue_toggled(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()
    is_enabled = payload.get("enabled", False)

    if is_enabled and not manager._state.system.hue_connected:
        await manager.logger.warning("🟡 [Hue] Command rejected: Hue Bridge is offline.")
        ch, dom = AlertManager.process_alert(manager._state, "🟡 Command rejected: Hue Bridge is offline.")
        state_changed |= ch
        changed_domains |= dom
    else:
        manager._state.system.hue_integration_enabled = is_enabled
        state_changed = True
        changed_domains.add("system")

        ch, dom = _emit_integration_toggle_alerts(
            manager,
            integration="hue",
            display_name="Hue",
            is_enabled=is_enabled,
            raw_error=payload.get("error_msg"),
        )
        state_changed |= ch
        changed_domains |= dom

    return state_changed, changed_domains


async def handle_epson_toggled(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()
    is_enabled = payload.get("enabled", False)

    if is_enabled and not manager._state.system.epson_connected:
        await manager.logger.warning("🟡 [Epson] Command rejected: Epson Projector is offline.")
        ch, dom = AlertManager.process_alert(manager._state, "🟡 Command rejected: Epson Projector is offline.")
        state_changed |= ch
        changed_domains |= dom
    else:
        manager._state.system.epson_integration_enabled = is_enabled
        state_changed = True
        changed_domains.add("system")

        ch, dom = _emit_integration_toggle_alerts(
            manager,
            integration="epson",
            display_name="Epson",
            is_enabled=is_enabled,
            raw_error=payload.get("error_msg"),
        )
        state_changed |= ch
        changed_domains |= dom

    return state_changed, changed_domains


async def handle_lg_toggled(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    """Admin / boot enable for LG webOS TV bridge (G16)."""
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()
    is_enabled = payload.get("enabled", False)

    if is_enabled and not manager._state.system.lg_connected:
        await manager.logger.warning("🟡 [LG] Command rejected: LG bridge is offline.")
        ch, dom = AlertManager.process_alert(manager._state, "🟡 Command rejected: LG bridge is offline.")
        state_changed |= ch
        changed_domains |= dom
    else:
        manager._state.system.lg_integration_enabled = is_enabled
        state_changed = True
        changed_domains.add("system")

        ch, dom = _emit_integration_toggle_alerts(
            manager,
            integration="lg",
            display_name="LG",
            is_enabled=is_enabled,
            raw_error=payload.get("error_msg"),
        )
        state_changed |= ch
        changed_domains |= dom

    return state_changed, changed_domains


async def handle_homewizard_toggled(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    """Admin / boot enable for HomeWizard Energy poll bridge (G10)."""
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()
    is_enabled = payload.get("enabled", False)

    bridge = getattr(manager, "homewizard_bridge", None)
    if is_enabled and bridge is None:
        await manager.logger.warning(
            "🟡 [HomeWizard] Command rejected: bridge not loaded "
            "(homewizard: missing from config, or bridge failed to start)."
        )
        ch, dom = AlertManager.process_alert(
            manager._state,
            "🟡 Command rejected: HomeWizard bridge not loaded.",
        )
        state_changed |= ch
        changed_domains |= dom
        return state_changed, changed_domains

    # Readiness is the last measurement, including the disabled probe.
    # Boot still passes: start() seeds last-OK when a token exists.
    if (
        is_enabled
        and bridge is not None
        and hasattr(bridge, "_health_ok")
        and not bridge._health_ok()
    ):
        await manager.logger.warning(
            "🟡 [HomeWizard] Command rejected: meters are not ready."
        )
        ch, dom = AlertManager.process_alert(
            manager._state,
            "🟡 Command rejected: HomeWizard is offline.",
        )
        state_changed |= ch
        changed_domains |= dom
        return state_changed, changed_domains

    manager._state.system.homewizard_integration_enabled = is_enabled
    if bridge is not None and hasattr(bridge, "set_enabled"):
        bridge.set_enabled(bool(is_enabled))
    # Enable is only accepted when a meter already answered, so the badge
    # follows that check. The rearm hold is unused on the Admin path.
    rearm = bool(is_enabled and bridge is not None and getattr(bridge, "awaiting_enable_poll", False))
    if is_enabled and not rearm:
        manager._state.system.homewizard_connected = True
        if bridge is not None:
            bridge.is_connected = True
    state_changed = True
    changed_domains.add("system")

    ch, dom = _emit_integration_toggle_alerts(
        manager,
        integration="homewizard",
        display_name="HomeWizard",
        is_enabled=is_enabled,
        raw_error=payload.get("error_msg"),
    )
    state_changed |= ch
    changed_domains |= dom

    return state_changed, changed_domains


async def handle_shelly_toggled(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    """Admin / boot enable for the Shelly Gen2+ bridge (G27)."""
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()
    is_enabled = payload.get("enabled", False)

    bridge = getattr(manager, "shelly_bridge", None)
    if is_enabled and bridge is None:
        await manager.logger.warning(
            "[Shelly] Command rejected: bridge not loaded."
        )
        ch, dom = AlertManager.process_alert(
            manager._state,
            "Command rejected: Shelly bridge not loaded.",
        )
        state_changed |= ch
        changed_domains |= dom
        return state_changed, changed_domains

    # Same readiness rule as HomeWizard G25: last status, including the disabled probe.
    if (
        is_enabled
        and bridge is not None
        and hasattr(bridge, "_health_ok")
        and not bridge._health_ok()
    ):
        await manager.logger.warning(
            "[Shelly] Command rejected: no included plug is ready."
        )
        ch, dom = AlertManager.process_alert(
            manager._state,
            "Command rejected: Shelly is offline.",
        )
        state_changed |= ch
        changed_domains |= dom
        return state_changed, changed_domains

    manager._state.system.shelly_integration_enabled = is_enabled
    if bridge is not None and hasattr(bridge, "set_enabled"):
        bridge.set_enabled(bool(is_enabled))
    rearm = bool(is_enabled and bridge is not None and getattr(bridge, "awaiting_enable_poll", False))
    if is_enabled and not rearm:
        manager._state.system.shelly_connected = True
        if bridge is not None:
            bridge.is_connected = True
    state_changed = True
    changed_domains.add("system")

    ch, dom = _emit_integration_toggle_alerts(
        manager,
        integration="shelly",
        display_name="Shelly",
        is_enabled=is_enabled,
        raw_error=payload.get("error_msg"),
    )
    state_changed |= ch
    changed_domains |= dom

    return state_changed, changed_domains


async def handle_waterlink_toggled(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    """Admin / boot enable for Water-Link portal poll bridge (G24)."""
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()
    is_enabled = payload.get("enabled", False)

    bridge = getattr(manager, "waterlink_bridge", None)
    if is_enabled and bridge is None:
        await manager.logger.warning(
            "🟡 [WaterLink] Command rejected: bridge not loaded "
            "(check config.yaml waterlink: + sync)."
        )
        ch, dom = AlertManager.process_alert(
            manager._state,
            "🟡 Command rejected: Water-Link bridge not loaded.",
        )
        state_changed |= ch
        changed_domains |= dom
        return state_changed, changed_domains

    manager._state.system.waterlink_integration_enabled = is_enabled
    if bridge is not None and hasattr(bridge, "set_enabled"):
        bridge.set_enabled(bool(is_enabled))
    # G25 re-enable clears the streak inside set_enabled and stays OFFLINE
    # until that poll returns. Boot still mirrors process-up.
    rearm = bool(is_enabled and bridge is not None and getattr(bridge, "awaiting_enable_poll", False))
    if is_enabled and not rearm:
        manager._state.system.waterlink_connected = True
        if bridge is not None:
            bridge.is_connected = True
    elif is_enabled and bridge is not None and hasattr(bridge, "_fail_streak"):
        # set_enabled already zeroed a tripped streak; keep the handler's clear
        # so a later health tick cannot see the old kill streak.
        if bridge._fail_streak >= 2:
            bridge._fail_streak = 0
    state_changed = True
    changed_domains.add("system")

    ch, dom = _emit_integration_toggle_alerts(
        manager,
        integration="waterlink",
        display_name="Water-Link",
        is_enabled=is_enabled,
        raw_error=payload.get("error_msg"),
    )
    state_changed |= ch
    changed_domains |= dom

    return state_changed, changed_domains


async def handle_zwave_toggled(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()
    is_enabled = payload.get("enabled", False)

    # Tier 1 Intercept: Physical Stick Missing (definitive — not a boot race)
    if is_enabled and not manager._state.system.zwave_hardware_connected:
        await manager.logger.warning("🟡 [Z-Wave] Command rejected: USB Stick is unplugged.")
        ch, dom = AlertManager.process_alert(manager._state, "🟡 Command rejected: Z-Wave USB Stick is unplugged.")
        state_changed |= ch
        changed_domains |= dom
    # Tier 2 Intercept: Control Plane (Web Server) Offline
    elif is_enabled and not manager._state.system.zwave_web_alive:
        if _zwave_enable_is_boot_race(manager):
            # G14/G8: silent defer; telemetry boot-arm enables when planes are up (<120s).
            await manager.logger.info(
                "[Z-Wave] Enable deferred until JS Web Panel (8091) is ready (boot arm)."
            )
        else:
            await manager.logger.warning("🟡 [Z-Wave] Command rejected: JS Web Panel (8091) is unreachable.")
            ch, dom = AlertManager.process_alert(manager._state, "🟡 Command rejected: Z-Wave JS Web Panel is offline.")
            state_changed |= ch
            changed_domains |= dom
    # Tier 3 Intercept: Data Plane (MQTT Data) Frozen
    elif is_enabled and not manager._state.system.zwave_data_alive:
        if _zwave_enable_is_boot_race(manager):
            await manager.logger.info(
                "[Z-Wave] Enable deferred until MQTT Data stream is ready (boot arm)."
            )
        else:
            await manager.logger.warning("🟡 [Z-Wave] Command rejected: MQTT Data stream is frozen.")
            ch, dom = AlertManager.process_alert(manager._state, "🟡 Command rejected: Z-Wave Data stream is frozen.")
            state_changed |= ch
            changed_domains |= dom
    else:
        manager._state.system.zwave_integration_enabled = is_enabled
        state_changed = True
        changed_domains.add("system")

        ch, dom = _emit_integration_toggle_alerts(
            manager,
            integration="zwave",
            display_name="Z-Wave",
            is_enabled=is_enabled,
            raw_error=payload.get("error_msg"),
        )
        state_changed |= ch
        changed_domains |= dom

    return state_changed, changed_domains


def _zwave_enable_is_boot_race(manager: Any) -> bool:
    """True when enable is racing ahead of the first proven MQTT data plane this boot."""
    sys = manager._state.system
    if sys.last_zwave_heartbeat_unix is None:
        return True
    boot = sys.app_boot_unix
    if boot is None:
        return True
    return (time.time() - boot) < 90.0


async def handle_sonos_toggled(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    """Handles the UI master switch to enable/disable the local Sonos integration."""
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()
    is_enabled = payload.get("enabled", False)

    manager._state.system.sonos_integration_enabled = is_enabled
    state_changed = True
    changed_domains.add("system")

    ch, dom = _emit_integration_toggle_alerts(
        manager,
        integration="sonos",
        display_name="Sonos",
        is_enabled=is_enabled,
        raw_error=payload.get("error_msg"),
    )
    state_changed |= ch
    changed_domains |= dom

    # Dynamically spin up or tear down the async polling bridge
    if is_enabled:
        if not getattr(manager, "sonos_bridge", None):
            from integrations.sonos import SonosBridge
            manager.sonos_bridge = SonosBridge(manager)
        await manager.sonos_bridge.start()
    else:
        if getattr(manager, "sonos_bridge", None):
            await manager.sonos_bridge.stop()

    return state_changed, changed_domains


async def handle_onkyo_toggled(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    """Handles the UI master switch to enable/disable the local Onkyo integration."""
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()
    is_enabled = payload.get("enabled", False)

    manager._state.system.onkyo_integration_enabled = is_enabled
    state_changed = True
    changed_domains.add("system")

    ch, dom = _emit_integration_toggle_alerts(
        manager,
        integration="onkyo",
        display_name="Onkyo",
        is_enabled=is_enabled,
        raw_error=payload.get("error_msg"),
    )
    state_changed |= ch
    changed_domains |= dom

    # Dynamically spin up or tear down the async polling bridge
    if is_enabled:
        if not getattr(manager, "onkyo_bridge", None):
            from integrations.onkyo import OnkyoBridge
            manager.onkyo_bridge = OnkyoBridge(manager)
        await manager.onkyo_bridge.start()
    else:
        if getattr(manager, "onkyo_bridge", None):
            await manager.onkyo_bridge.stop()

    return state_changed, changed_domains


async def handle_lcd_toggled(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    """Master UI switch to block/allow MQTT payloads to the LCD Pi agent."""
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()
    is_enabled = payload.get("enabled", False)

    if is_enabled and not manager._state.system.wanos_mqtt_connected:
        await manager.logger.warning("🟡 [LCD] Command rejected: Local WanOS broker is offline.")
        ch, dom = AlertManager.process_alert(
            manager._state, "🟡 Command rejected: WanOS Broker is offline."
        )
        state_changed |= ch
        changed_domains |= dom
    else:
        manager._state.system.lcd_integration_enabled = is_enabled
        state_changed = True
        changed_domains.add("system")

        ch, dom = _emit_integration_toggle_alerts(
            manager,
            integration="lcd",
            display_name="LCD",
            is_enabled=is_enabled,
            raw_error=payload.get("error_msg"),
        )
        state_changed |= ch
        changed_domains |= dom

        if is_enabled:
            mqtt_pub = getattr(manager, "mqtt_publisher", None)
            if mqtt_pub is not None:
                snap = manager.get_state_snapshot()
                line1, line2 = mqtt_pub._compose_lcd_screen1(snap)
                await mqtt_pub.publish_lcd_screen1(line1, line2)

    return state_changed, changed_domains


async def handle_sonos_command(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    """Routes rich automation payloads (volume, radio station URI) to the Sonos bridge."""
    import asyncio

    if manager._state.system.sonos_integration_enabled and getattr(manager, "sonos_bridge", None):
        # Offload execution to prevent blocking the WanOS event loop
        asyncio.create_task(manager.sonos_bridge.execute_command(event.payload))
    else:
        from core.logger import automation_logger
        automation_logger.warning("🟡 [Sonos] Command rejected: Integration is disabled in UI.")

    return False, set()


async def handle_simulations_toggled(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}
    manager._state.hardware.simulations_enabled = payload.get("enabled", False)
    return True, {"hardware"}