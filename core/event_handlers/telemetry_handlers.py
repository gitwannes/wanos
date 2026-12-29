# --- file: core/event_handlers/telemetry_handlers.py ---
import time
from typing import Any, Set, Tuple
from core.models import Event, EventType
from core.well_known_entities import ENTITY_COLD_WATER, ENTITY_OUTSIDE
from logic.alert_manager import AlertManager
from logic.environment_scheduler import EnvironmentScheduler
from logic.sauna_controller import SaunaController


def _zwave_in_boot_arm_window(manager: Any) -> bool:
    """G14: automatic Z-Wave enable only during early boot (not post-fault)."""
    boot = manager._state.system.app_boot_unix
    if boot is None:
        return False
    return (time.time() - float(boot)) < 120.0


async def handle_power_updated(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()

    idx: int = payload.get("idx")
    raw_val: float = float(payload.get("value", 0.0))
    moving_avg = 10

    if idx not in manager._sensor_history:
        manager._sensor_history[idx] = []

    # History keeps its own 10-sample average. Live RAM does not use this buffer.
    history = manager._sensor_history[idx]

    if raw_val == 0.0:
        # Flush the math buffer so the History average drops to zero instantly
        history.clear()
        history.append(0.0)
    else:
        history.append(raw_val)
        if len(history) > moving_avg:
            history.pop(0)

    # Compute smoothed moving average aggregate for History / G28 samples only
    avg_val = round(sum(history) / len(history), 1)

    # GENERIC CATCH-ALL: Universally store ALL power sensors in the generic registry.
    # B33: live W SoT is the immediate raw sample for Compare, Explorer, C47, G28 catalog.
    prev_power = manager._state.devices.get(idx)
    if "old_value" not in payload:
        payload["old_value"] = prev_power
    if manager._state.devices.get(idx) != raw_val:
        manager._state.devices[idx] = raw_val
        state_changed = True
        changed_domains.add("devices")

    # Shelly NotifyStatus updates RAM on every push. History stays on the 60s poll
    # (note_power_watts accrues Wh from the last accepted sample, so a fast notify
    # would count the same interval again).
    if hasattr(manager, "sensor_history") and idx is not None and not payload.get("skip_history"):
        manager.sensor_history.note_power_watts(idx, float(avg_val))

    return state_changed, changed_domains


async def handle_homewizard_metric(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    """
    Absolute HomeWizard energy / fluid / sensor reading (G10).
    Energy API values are kWh; devices[] stores Wh so summary total/1000 stays kWh.
    """
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()

    idx = payload.get("idx")
    dtype = str(payload.get("device_type") or "sensor").strip().lower()
    try:
        raw = float(payload.get("value", 0.0))
    except (TypeError, ValueError):
        return False, set()

    # Energy meters: store Wh (API kWh * 1000). Fluid/sensor: store API units as-is.
    store_val: float = (raw * 1000.0) if dtype == "energy" else raw

    prev = manager._state.devices.get(idx) if idx is not None else None
    if "old_value" not in payload:
        payload["old_value"] = prev
    if idx is not None and prev != store_val:
        manager._state.devices[idx] = store_val
        state_changed = True
        changed_domains.add("devices")

    if hasattr(manager, "sensor_history") and idx is not None:
        if dtype == "energy":
            manager.sensor_history.note_absolute_energy_kwh(int(idx), raw)
        elif dtype == "fluid":
            manager.sensor_history.note_absolute_fluid(int(idx), raw)
        elif dtype == "sensor":
            manager.sensor_history.note_gauge(int(idx), raw)

    return state_changed, changed_domains


async def handle_shelly_metric(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    """
    Shelly energy or gauge (G27).

    Energy value is already Wh (aenergy.total). devices[] stays Wh.
    note_absolute_energy_kwh multiplies by 1000, so it receives Wh/1000.
    Voltage, frequency, current, and temperature are gauge samples.
    """
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()

    idx = payload.get("idx")
    signal = str(payload.get("signal") or "").strip().lower()
    try:
        raw = float(payload.get("value", 0.0))
    except (TypeError, ValueError):
        return False, set()

    prev = manager._state.devices.get(idx) if idx is not None else None
    if "old_value" not in payload:
        payload["old_value"] = prev
    if idx is not None and prev != raw:
        manager._state.devices[idx] = raw
        state_changed = True
        changed_domains.add("devices")

    if hasattr(manager, "sensor_history") and idx is not None:
        if signal == "energy":
            manager.sensor_history.note_absolute_energy_kwh(int(idx), raw / 1000.0)
        elif signal in ("voltage", "frequency", "current", "temperature"):
            manager.sensor_history.note_gauge(int(idx), raw)

    return state_changed, changed_domains


async def handle_waterlink_metric(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    """Absolute Water-Link cumulative fluid m3 (G24)."""
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()

    idx = payload.get("idx")
    try:
        raw = float(payload.get("value", 0.0))
    except (TypeError, ValueError):
        return False, set()

    prev = manager._state.devices.get(idx) if idx is not None else None
    if "old_value" not in payload:
        payload["old_value"] = prev
    if idx is not None and prev != raw:
        manager._state.devices[idx] = raw
        state_changed = True
        changed_domains.add("devices")

    if hasattr(manager, "sensor_history") and idx is not None:
        manager.sensor_history.note_absolute_fluid(int(idx), raw)

    return state_changed, changed_domains


async def handle_external_weather_updated(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    """Apply sunrise/sunset and recalculate blinds/twilight schedule (sun path only)."""
    payload = event.payload or {}
    manager._state.sensors.sunrise_unix = payload.get("sunrise")
    manager._state.sensors.sunset_unix = payload.get("sunset")

    EnvironmentScheduler.recalculate_schedule(manager._state, manager._config, manager._start_time, manager.dispatch)

    return True, {"sensors"}


async def handle_owm_climate_snapshot(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    """C25: persist last OWM climate-poll fields for Admin Outside weather + /api/state."""
    payload = event.payload or {}
    sns = manager._state.sensors
    if "clouds" in payload:
        sns.owm_clouds = payload.get("clouds")
    if "wind_ms" in payload:
        sns.owm_wind_ms = payload.get("wind_ms")
    if "weather_summary" in payload:
        sns.owm_weather_summary = payload.get("weather_summary")
    if "raining" in payload:
        sns.owm_raining = payload.get("raining")
    if "dew_likelihood" in payload:
        sns.owm_dew_likelihood = payload.get("dew_likelihood")
    if "last_poll_unix" in payload:
        sns.owm_last_poll_unix = payload.get("last_poll_unix")
    # Keep outside T/RH mirrors in sync when snapshot carries them (poll path).
    if payload.get("temp") is not None:
        try:
            sns.outside_temp = float(payload["temp"])
        except (TypeError, ValueError):
            pass
    if payload.get("hum") is not None:
        try:
            sns.outside_hum = int(payload["hum"])
        except (TypeError, ValueError):
            pass
    return True, {"sensors"}


async def _emit_connection_transition(
    manager: Any,
    *,
    down: bool,
    message: str,
) -> Tuple[bool, Set[str]]:
    """
    Integration link up/down: bell-only UI (error / success) + durable app log.
    Disconnect → UI level error + logger ERROR; reconnect → UI success + logger INFO.
    Does not use critical (banner stays reserved for true emergencies).
    """
    if down:
        ch, dom = AlertManager.process_alert(manager._state, f"ERROR: {message}")
        await manager.logger.error(message)
    else:
        ch, dom = AlertManager.process_alert(manager._state, f"🟢 SUCCESS: {message}")
        await manager.logger.info(message)
    return ch, dom


async def handle_system_metrics_updated(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}

    # ⚡ Trap the custom insights trigger to push debounced historical data up the SSE stream
    if payload.get("insights_trigger", False):
        return True, {"metrics"}

    state_changed = False
    changed_domains = set()

    wanos_conn = payload.get("wanos_connected", False)
    rfx_conn = payload.get("rfxcom_connected", False)
    hue_conn = payload.get("hue_connected", False)
    epson_conn = payload.get("epson_connected", False)
    lg_conn = payload.get("lg_connected", False)
    homewizard_conn = payload.get("homewizard_connected", False)
    waterlink_conn = payload.get("waterlink_connected", False)
    shelly_conn = payload.get("shelly_connected", False)
    onkyo_conn = payload.get("onkyo_connected", False)
    sonos_conn = payload.get("sonos_connected", False)
    zwave_hardware_conn = payload.get("zwave_hardware_connected", False)
    zwave_web_alive = payload.get("zwave_web_alive", False)
    zwave_data_alive = payload.get("zwave_data_alive", False)

    ip_addr = payload.get("ip_address", "0.0.0.0")

    prev_wanos = manager._state.system.wanos_mqtt_connected
    prev_rfx = manager._state.system.rfxcom_connected
    prev_hue = manager._state.system.hue_connected
    prev_epson = manager._state.system.epson_connected
    prev_lg = manager._state.system.lg_connected
    prev_homewizard = manager._state.system.homewizard_connected
    prev_waterlink = manager._state.system.waterlink_connected
    prev_shelly = manager._state.system.shelly_connected
    prev_onkyo = manager._state.system.onkyo_connected
    prev_sonos = manager._state.system.sonos_connected
    prev_zwave_hw = manager._state.system.zwave_hardware_connected
    prev_zwave_web = manager._state.system.zwave_web_alive
    prev_zwave_data = manager._state.system.zwave_data_alive

    # --- CONNECTION TRANSITION ALERTS (bell + logs; not banner) ---
    if prev_wanos and not wanos_conn:
        ch, dom = await _emit_connection_transition(
            manager, down=True, message="Local MQTT Broker offline")
        state_changed |= ch
        changed_domains |= dom
    elif not prev_wanos and wanos_conn and manager._state.system.app_boot_unix is not None:
        ch, dom = await _emit_connection_transition(
            manager, down=False, message="Local MQTT Broker back online")
        state_changed |= ch
        changed_domains |= dom

    if prev_rfx and not rfx_conn:
        ch, dom = await _emit_connection_transition(
            manager, down=True, message="Native RFXCOM USB Transceiver offline or disconnected")
        state_changed |= ch
        changed_domains |= dom
    elif not prev_rfx and rfx_conn and manager._state.system.app_boot_unix is not None:
        ch, dom = await _emit_connection_transition(
            manager, down=False, message="Native RFXCOM USB Transceiver mounted")
        state_changed |= ch
        changed_domains |= dom
        # G14: post-fault re-enable is manual (no is_auto_recovery enable)

    if prev_hue and not hue_conn:
        ch, dom = await _emit_connection_transition(
            manager, down=True, message="Local Hue Bridge connection lost")
        state_changed |= ch
        changed_domains |= dom
    elif not prev_hue and hue_conn and manager._state.system.app_boot_unix is not None:
        ch, dom = await _emit_connection_transition(
            manager, down=False, message="Local Hue Bridge connected via API v2")
        state_changed |= ch
        changed_domains |= dom

    if prev_epson and not epson_conn:
        ch, dom = await _emit_connection_transition(
            manager, down=True, message="Epson Projector TCP connection lost (Unplugged?)")
        state_changed |= ch
        changed_domains |= dom
    elif not prev_epson and epson_conn and manager._state.system.app_boot_unix is not None:
        ch, dom = await _emit_connection_transition(
            manager, down=False, message="Epson Projector TCP socket responding")
        state_changed |= ch
        changed_domains |= dom

    if prev_lg and not lg_conn:
        ch, dom = await _emit_connection_transition(
            manager, down=True, message="LG webOS bridge unavailable")
        state_changed |= ch
        changed_domains |= dom
    elif not prev_lg and lg_conn and manager._state.system.app_boot_unix is not None:
        ch, dom = await _emit_connection_transition(
            manager, down=False, message="LG webOS bridge online")
        state_changed |= ch
        changed_domains |= dom

    if prev_homewizard and not homewizard_conn:
        ch, dom = await _emit_connection_transition(
            manager, down=True, message="HomeWizard Energy devices unreachable")
        state_changed |= ch
        changed_domains |= dom
    elif not prev_homewizard and homewizard_conn and manager._state.system.app_boot_unix is not None:
        ch, dom = await _emit_connection_transition(
            manager, down=False, message="HomeWizard Energy devices online")
        state_changed |= ch
        changed_domains |= dom

    if prev_waterlink and not waterlink_conn:
        ch, dom = await _emit_connection_transition(
            manager, down=True, message="Water-Link portal unreachable")
        state_changed |= ch
        changed_domains |= dom
    elif not prev_waterlink and waterlink_conn and manager._state.system.app_boot_unix is not None:
        ch, dom = await _emit_connection_transition(
            manager, down=False, message="Water-Link portal online")
        state_changed |= ch
        changed_domains |= dom

    if prev_shelly and not shelly_conn:
        ch, dom = await _emit_connection_transition(
            manager, down=True, message="Shelly plugs unreachable")
        state_changed |= ch
        changed_domains |= dom
    elif not prev_shelly and shelly_conn and manager._state.system.app_boot_unix is not None:
        ch, dom = await _emit_connection_transition(
            manager, down=False, message="Shelly plugs online")
        state_changed |= ch
        changed_domains |= dom

    if prev_onkyo and not onkyo_conn:
        ch, dom = await _emit_connection_transition(
            manager, down=True, message="Onkyo Receivers unreachable")
        state_changed |= ch
        changed_domains |= dom
    elif not prev_onkyo and onkyo_conn and manager._state.system.app_boot_unix is not None:
        ch, dom = await _emit_connection_transition(
            manager, down=False, message="Onkyo Receivers online")
        state_changed |= ch
        changed_domains |= dom

    if prev_sonos and not sonos_conn:
        ch, dom = await _emit_connection_transition(
            manager, down=True, message="Sonos speakers unreachable")
        state_changed |= ch
        changed_domains |= dom
    elif not prev_sonos and sonos_conn and manager._state.system.app_boot_unix is not None:
        ch, dom = await _emit_connection_transition(
            manager, down=False, message="Sonos speakers online")
        state_changed |= ch
        changed_domains |= dom

    if prev_zwave_hw and not zwave_hardware_conn:
        ch, dom = await _emit_connection_transition(
            manager, down=True, message="Z-Wave USB Stick unplugged from the Pi!")
        state_changed |= ch
        changed_domains |= dom
    elif not prev_zwave_hw and zwave_hardware_conn and manager._state.system.app_boot_unix is not None:
        ch, dom = await _emit_connection_transition(
            manager, down=False, message="Z-Wave USB Stick mounted")
        state_changed |= ch
        changed_domains |= dom

    if prev_zwave_web and not zwave_web_alive:
        ch, dom = await _emit_connection_transition(
            manager, down=True, message="Z-Wave JS Web Panel (8091) unreachable")
        state_changed |= ch
        changed_domains |= dom
    elif not prev_zwave_web and zwave_web_alive and manager._state.system.app_boot_unix is not None:
        ch, dom = await _emit_connection_transition(
            manager, down=False, message="Z-Wave JS Web Panel (8091) online")
        state_changed |= ch
        changed_domains |= dom

    if prev_zwave_data and not zwave_data_alive:
        ch, dom = await _emit_connection_transition(
            manager, down=True, message="Z-Wave MQTT Data stream frozen")
        state_changed |= ch
        changed_domains |= dom
    elif not prev_zwave_data and zwave_data_alive and manager._state.system.app_boot_unix is not None:
        ch, dom = await _emit_connection_transition(
            manager, down=False, message="Z-Wave MQTT Data stream active")
        state_changed |= ch
        changed_domains |= dom

    # G14: post-fault re-enable is always manual. Z-Wave boot defer (G8) still needs
    # one arm when web+data become alive within the early boot window only.
    if (not prev_zwave_web or not prev_zwave_data) and (
            zwave_web_alive and zwave_data_alive) and manager._state.system.app_boot_unix is not None:
        if (
            not manager._state.system.zwave_integration_enabled
            and zwave_hardware_conn
            and _zwave_in_boot_arm_window(manager)
        ):
            manager.dispatch(Event(type=EventType.ZWAVE_TOGGLED, payload={"enabled": True}))

        # GATEWAY FAILSAFE: Only trigger updates if real mutations occurred or boot variables are blank!
    if (prev_wanos != wanos_conn or
            prev_rfx != rfx_conn or
            prev_hue != hue_conn or
            prev_epson != epson_conn or
            prev_lg != lg_conn or
            prev_homewizard != homewizard_conn or
            prev_waterlink != waterlink_conn or
            prev_shelly != shelly_conn or
            prev_onkyo != onkyo_conn or
            prev_sonos != sonos_conn or
            prev_zwave_hw != zwave_hardware_conn or
            prev_zwave_web != zwave_web_alive or
            prev_zwave_data != zwave_data_alive or
            manager._state.system.ip_address != ip_addr or
            manager._state.system.app_boot_unix is None):
        manager._state.system.wanos_mqtt_connected = wanos_conn
        manager._state.system.rfxcom_connected = rfx_conn
        manager._state.system.hue_connected = hue_conn
        manager._state.system.epson_connected = epson_conn
        manager._state.system.lg_connected = lg_conn
        manager._state.system.homewizard_connected = homewizard_conn
        manager._state.system.waterlink_connected = waterlink_conn
        manager._state.system.shelly_connected = shelly_conn
        manager._state.system.onkyo_connected = onkyo_conn
        manager._state.system.sonos_connected = sonos_conn
        manager._state.system.zwave_hardware_connected = zwave_hardware_conn
        manager._state.system.zwave_web_alive = zwave_web_alive
        manager._state.system.zwave_data_alive = zwave_data_alive
        manager._state.system.ip_address = ip_addr

        # Capture static Unix boot times once during host identification
        if manager._state.system.app_boot_unix is None and ip_addr != "0.0.0.0":
            import psutil
            manager._state.system.app_boot_unix = int(manager._start_time)
            manager._state.system.os_boot_unix = int(psutil.boot_time())

        state_changed = True
        changed_domains.add("system")

    return state_changed, changed_domains


async def handle_temp_updated(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()

    idx: int = payload.get("idx")
    val: float = payload.get("value", 0.0)
    sns: Any = manager._state.sensors
    is_manual_lab_action = payload.get("lab_override", False)

    # GENERIC CATCH-ALL
    current = manager._state.devices.get(idx)
    if not isinstance(current, dict):
        current = {}
    # B9A: stamp previous temp for numeric When edge-cross in AutomationEngine.
    if "old_value" not in payload:
        payload["old_value"] = current.get("temp")
    if current.get("temp") != val:
        current["temp"] = val
        manager._state.devices[idx] = current
        state_changed = True
        changed_domains.add("devices")

    # --- CORE ENGINE TARGET ROUTING ---
    outside_idx = manager.resolve_entity_id(ENTITY_OUTSIDE)
    if outside_idx is not None and idx == outside_idx:
        if sns.outside_temp != val:
            sns.outside_temp = val
            state_changed = True
            changed_domains.add("sensors")

        if current.get("temp") != val:
            current["temp"] = val
            manager._state.devices[idx] = current
            state_changed = True
            changed_domains.add("devices")

    if hasattr(manager, "sensor_history") and idx is not None:
        meta = (manager._state.device_metadata or {}).get(idx) or {}
        # temp_hum with RH: history is written on HUMIDITY_UPDATED (paired same ts).
        # Temp-only temp_hum (e.g. Z-Wave air-temperature probes with no %RH):
        # write °C here — otherwise paired-write skip leaves an empty day chart.
        if meta.get("type") != "temp_hum":
            manager.sensor_history.note_climate_temp(idx, float(val))
        elif current.get("hum") is None:
            manager.sensor_history.note_climate_temp(idx, float(val))

    return state_changed, changed_domains


async def handle_humidity_updated(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()

    idx: int = payload.get("idx")
    val: int = payload.get("value", 0)
    sns: Any = manager._state.sensors
    is_manual_lab_action = payload.get("lab_override", False)

    current = manager._state.devices.get(idx)
    if not isinstance(current, dict):
        current = {}
    # B9A: stamp previous hum for numeric When edge-cross.
    if "old_value" not in payload:
        payload["old_value"] = current.get("hum")
    if current.get("hum") != val:
        current["hum"] = val
        manager._state.devices[idx] = current
        state_changed = True
        changed_domains.add("devices")

    # --- CORE ENGINE TARGET ROUTING ---
    outside_idx = manager.resolve_entity_id(ENTITY_OUTSIDE)
    if outside_idx is not None and idx == outside_idx:
        if sns.outside_hum != val:
            sns.outside_hum = val
            state_changed = True
            changed_domains.add("sensors")

        if current.get("hum") != val:
            current["hum"] = val
            manager._state.devices[idx] = current
            state_changed = True
            changed_domains.add("devices")

    if hasattr(manager, "sensor_history") and idx is not None:
        dev = manager._state.devices.get(idx)
        temp = dev.get("temp") if isinstance(dev, dict) else None
        if temp is not None:
            manager.sensor_history.note_climate_reading(
                idx, float(temp), float(val)
            )
        else:
            manager.sensor_history.note_climate_hum(idx, float(val))

    return state_changed, changed_domains


async def handle_water_pulse(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}
    idx = payload.get("idx")
    count = payload.get("count", 1)

    state_changed = False
    changed_domains = set()

    if idx is not None:
        # 1. Fetch current liters from the universal device registry
        current_liters = manager._state.devices.get(idx)
        if not isinstance(current_liters, (float, int)):
            current_liters = 0.0

        # 2. Convert raw hardware pulses to physical units (396 pulses = 1 liter)
        added_liters = count / 396.0
        manager._state.devices[idx] = round(current_liters + added_liters, 3)

        state_changed = True
        changed_domains.add("devices")

        # 3. Maintain legacy Douche logic (Adding pulse ticks to the active session)
        if manager._state.metrics.douche_active:
            manager._state.metrics.douche_water_liters += count
            changed_domains.add("metrics")

        # 4. Forward to MQTT Publisher (Mapping IDX back to fluid type for legacy topics)
        if manager.mqtt_publisher:
            cold_idx = manager.resolve_entity_id(ENTITY_COLD_WATER)
            wtype = "cold" if cold_idx is not None and idx == cold_idx else "hot"
            manager.mqtt_publisher.accumulate_water(wtype, count)

        if hasattr(manager, "sensor_history"):
            manager.sensor_history.note_water_pulse(idx, added_liters)

    return state_changed, changed_domains


async def handle_kwh_pulse(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}
    idx = payload.get("idx")

    state_changed = False
    changed_domains = set()

    if idx is not None:
        # 1. Fetch current accumulated Watt-hours
        current_wh = manager._state.devices.get(idx)
        if not isinstance(current_wh, (float, int)):
            current_wh = 0.0

        # 2. Add raw pulse (1 pulse = 1 Wh)
        manager._state.devices[idx] = current_wh + 1.0

        state_changed = True
        changed_domains.add("devices")

        manager.refresh_meter_total_kwh()
        changed_domains.add("metrics")

        if hasattr(manager, "sensor_history"):
            manager.sensor_history.note_kwh_pulse(idx, wh=1.0)

    # 3. Maintain legacy Kiosk/UI metrics
    manager._state.metrics.kwh_wh_ticks += 1
    changed_domains.add("metrics")

    if manager.mqtt_publisher:
        manager.mqtt_publisher.accumulate_kwh(1)

    return state_changed, changed_domains

async def handle_nvram_flush_trigger(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    """
    Periodic 5-minute heartbeat to flush 11xxx counters + leak baseline to disk.
    """
    import time

    manager.flush_nvram()

    # Reschedule the next heartbeat
    manager._timer_manager.schedule(
        "nvram_flush",
        int(time.time()) + 300,  # every 5 minutes: check if flushing is needed
        EventType.NVRAM_FLUSH_TRIGGER.value
    )

    # Disk I/O does not mutate reactive UI state, so we stay completely silent
    return False, set()