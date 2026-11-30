# --- file: core/event_handlers/hardware_handlers.py ---
import asyncio
import uuid
from typing import Any, Set, Tuple
from loguru import logger
from core.models import Event, EventType, device_name, format_device_ref
from core.well_known_entities import ENTITY_SAUNA_HIGH, ENTITY_SAUNA_LOW
from logic.alert_manager import AlertManager


async def handle_hardware_bus_health_updated(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()

    bus = payload.get("bus")
    is_connected = payload.get("connected", False)

    if bus == "sht11" and manager._state.hardware.sht11_connected != is_connected:
        manager._state.hardware.sht11_connected = is_connected
        state_changed = True
        changed_domains.add("hardware")

        # Failsafe: If the SHT11 bus physically dies, we must instantly disable the software toggle
        if not is_connected and manager._state.hardware.sht11_enabled:
            manager._state.hardware.sht11_enabled = False
            asyncio.create_task(logger.error("🔴 SHT11 Bus dropped! Disabling sensor polling loop."))

    elif bus == "gpio_input" and manager._state.hardware.gpio_input_connected != is_connected:
        manager._state.hardware.gpio_input_connected = is_connected
        state_changed = True
        changed_domains.add("hardware")

    elif bus == "gpio_output" and manager._state.hardware.gpio_output_connected != is_connected:
        manager._state.hardware.gpio_output_connected = is_connected
        state_changed = True
        changed_domains.add("hardware")

    return state_changed, changed_domains


async def handle_sht11_toggled(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()
    is_enabled = payload.get("enabled", False)

    if is_enabled and not manager._state.hardware.sht11_connected:
        await manager.logger.warning("🟡 [SHT11] Autostart rejected: SHT11 Sensor Bus is unplugged.")
        ch, dom = AlertManager.process_alert(manager._state, "🔴 Command rejected: SHT11 Sensor Bus is unplugged.")
        state_changed |= ch
        changed_domains |= dom
    else:
        manager._state.hardware.sht11_enabled = is_enabled
        state_changed = True
        changed_domains.add("hardware")
        if is_enabled:
            hw_sensors = getattr(manager, "_hw_sensors", None)
            if hw_sensors is not None and hasattr(hw_sensors, "wake_poll"):
                hw_sensors.wake_poll()

    return state_changed, changed_domains


async def handle_gpio_input_toggled(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()
    is_enabled = payload.get("enabled", False)

    if is_enabled and not manager._state.hardware.gpio_input_connected:
        await manager.logger.warning("🟡 [GPIO Input] Autostart rejected: GPIO Input Bus is offline.")
        ch, dom = AlertManager.process_alert(manager._state, "🔴 Command rejected: GPIO Input Bus is offline.")
        state_changed |= ch
        changed_domains |= dom
    else:
        manager._state.hardware.gpio_input_enabled = is_enabled
        state_changed = True
        changed_domains.add("hardware")
        if is_enabled and manager._state.hardware.sht11_enabled:
            hw_sensors = getattr(manager, "_hw_sensors", None)
            if hw_sensors is not None and hasattr(hw_sensors, "wake_poll"):
                hw_sensors.wake_poll()

    return state_changed, changed_domains


async def handle_gpio_output_toggled(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()
    is_enabled = payload.get("enabled", False)

    # ⚡ PRE-FLIGHT CHECK 1: Is the physical chip alive?
    if is_enabled and not manager._state.hardware.gpio_output_connected:
        await manager.logger.warning("🟡 [GPIO Output] Autostart rejected: GPIO Output Bus is offline.")
        ch, dom = AlertManager.process_alert(manager._state, "🔴 Command rejected: GPIO Output Bus is offline.")
        state_changed |= ch
        changed_domains |= dom
    # ⚡ PRE-FLIGHT CHECK 2: Hardware Interlock Chain (Eyes & Ears must be verified)
    elif is_enabled and (
            not manager._state.hardware.gpio_input_enabled or manager._state.sensors.sauna_calc_temp is None):
        await manager.logger.warning(
            "🟡 [GPIO Output] Pre-Flight Interlock Failed: Cannot arm GPIO outputs while flying blind (Inputs or Telemetry offline).")
        ch, dom = AlertManager.process_alert(manager._state,
                                             "🔴 Safety Interlock: Cannot arm outputs without active sensors.")
        state_changed |= ch
        changed_domains |= dom
    else:
        manager._state.hardware.gpio_output_enabled = is_enabled
        # Master Safety Gate Link: The safety contactor ONLY engages if outputs are armed.
        manager._set_hardware_safety_gate(is_enabled)
        state_changed = True
        changed_domains.add("hardware")

        # 🛡️ FATAL DROP PROTECTION: If the user drops outputs while the sauna is running,
        # we must cascade the OFF signal to the software PID controller immediately!
        if not is_enabled:
            if manager._state.sauna.active:
                manager.dispatch(Event(type=EventType.SAUNA_OFF))
            if manager._state.ir.active:
                manager.dispatch(Event(type=EventType.IR_OFF))

    return state_changed, changed_domains


def _probe_fault_label(manager: Any, idx: int) -> str:
    """Banner/bell label locked for C46: idx plus display name."""
    name = device_name(manager._state, idx, "")
    if name:
        return f"{idx} {name}"
    return str(idx)


async def handle_sensor_error(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    """
    C46: one open episode per probe.
    Further failed reads bump ×N and move the timestamp. A good read (SENSOR_FAULT_CLOSED)
    leaves the rows and the next failure starts a new line.
    """
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()

    raw_idx = payload.get("idx")
    try:
        idx = int(raw_idx)
    except (TypeError, ValueError):
        return False, set()

    idx_key = str(idx)
    open_map = manager._state.hardware.sensor_fault_open
    dedupe_id = open_map.get(idx_key)
    if not dedupe_id:
        dedupe_id = str(uuid.uuid4())[:8]
        open_map[idx_key] = dedupe_id
        state_changed = True
        changed_domains.add("hardware")

    label = _probe_fault_label(manager, idx)
    ch, dom = AlertManager.process_alert(
        manager._state,
        f"🔴 Hardware Bus Exception Dropped! {label}",
        dedupe_id=dedupe_id,
    )
    state_changed |= ch
    changed_domains |= dom

    # Sauna SHT probes (ceiling + bench)
    sauna_probe_idxs = {
        manager.resolve_entity_id(ENTITY_SAUNA_HIGH),
        manager.resolve_entity_id(ENTITY_SAUNA_LOW),
    }
    sauna_probe_idxs.discard(None)
    if idx in sauna_probe_idxs and manager._state.sauna.active:
        await manager.logger.critical(
            f"Critical sensor failure on {format_device_ref(manager._state, idx)}. "
            f"Emergency stopping heater elements."
        )
        manager.dispatch(Event(type=EventType.SAUNA_OFF))

    return state_changed, changed_domains


async def handle_sensor_fault_closed(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    """C46: a good read closes the episode. Banner and bell rows stay until restart."""
    payload = event.payload or {}
    raw_idx = payload.get("idx")
    try:
        idx_key = str(int(raw_idx))
    except (TypeError, ValueError):
        return False, set()

    open_map = manager._state.hardware.sensor_fault_open
    if idx_key not in open_map:
        return False, set()
    open_map.pop(idx_key, None)
    return True, {"hardware"}