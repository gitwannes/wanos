# --- file: core/event_handlers/system_handlers.py ---
import time
from datetime import datetime
from typing import Any, Set, Tuple
from loguru import logger
from core.models import Event, EventType
from core.config import load_config
from core.reload_alerts import (
    reload_alert_complete,
    reload_alert_failed,
    reload_alert_in_progress,
    resolve_reload_alert_scope,
)
from logic.alert_manager import AlertManager
from logic.environment_scheduler import EnvironmentScheduler


async def handle_system_ready(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    manager._state.hardware.sht11_enabled = False
    manager._state.hardware.gpio_input_enabled = False
    manager._state.hardware.gpio_output_enabled = False
    manager._set_hardware_safety_gate(False)
    manager._set_hardware_safety_gate(False)
    # Push hardware so Admin LIVE/DISABLED/READY tracks bus claim at boot.
    return True, {"hardware"}


async def handle_alert_dismissed(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}
    if AlertManager.dismiss_alert(manager._state, payload.get("id")):
        return True, {"system"}
    return False, set()


async def handle_alert_ui_dismissed(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    """
    C8: log-only UI dismiss (banner or bell). Does not remove the alert from shared state
    (C2 dual-dismiss stays FE-local).
    """
    payload = event.payload or {}
    surface = str(payload.get("surface") or "unknown").strip().lower()
    if surface not in ("banner", "bell"):
        surface = "unknown"
    level = str(payload.get("level") or "info").strip() or "info"
    text = str(payload.get("message") or "").strip()
    # C12: human-readable produced_at for dismiss logs — YYYY-MM-DD HH:MM:SS (matches loguru line)
    produced_at = str(payload.get("produced_at") or "").strip()
    if produced_at:
        logger.info(
            f'Alert dismissed ({surface}): level={level} produced_at={produced_at} "{text}"'
        )
    else:
        logger.info(f'Alert dismissed ({surface}): level={level} "{text}"')
    return False, set()


async def handle_alert_clear_non_critical(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    if AlertManager.clear_non_critical(manager._state):
        return True, {"system"}
    return False, set()


async def handle_alert_injected(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}
    errmsg_to_send = payload.get("msg_text", "")
    ch, dom = AlertManager.process_alert(manager._state, errmsg_to_send)
    return ch, dom


async def handle_config_reload_requested(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    # Distinguish Admin "Reload" button from surgical API writes (Blocky save, soft-hide, …).
    payload = event.payload or {}
    source = str(payload.get("source") or "").strip().lower()
    scope = str(payload.get("scope") or "").strip().lower()
    alert_scope = resolve_reload_alert_scope(payload)
    if not source and str(payload.get("origin") or "").upper() == "MANUAL":
        source = "ui_button"
    if source in ("ui_button", "ui", "manual", "button"):
        await manager.logger.info("🔄 Configuration hot-reload requested via UI button.")
    elif scope in ("auto_off_metadata", "timers_types", "product_types"):
        await manager.logger.info("🔄 Scoped reload (auto-off + product types + metadata).")
    else:
        await manager.logger.info("🔄 Configuration hot-reload (auto — after config write).")

    state_changed = False
    changed_domains: Set[str] = set()

    ch_start, dom_start = AlertManager.process_alert(
        manager._state, reload_alert_in_progress(alert_scope)
    )
    state_changed |= ch_start
    changed_domains |= dom_start

    try:
        scopes_raw = payload.get("scopes")
        scope_set: Set[str] = set()
        if isinstance(scopes_raw, list):
            scope_set = {
                str(s or "").strip().lower()
                for s in scopes_raw
                if str(s or "").strip()
            }
        if scope:
            scope_set.add(scope)

        # B23: automations / events — YAML-only reload (no integration recycle).
        if scope_set and scope_set <= frozenset({"automations", "events"}):
            from core.rules_activation_pending import clear_pending_on_manager
            from core.scoped_config_reload import reload_automations_scope, reload_events_scope

            if "automations" in scope_set:
                reload_automations_scope(manager)
            if "events" in scope_set:
                reload_events_scope(manager)
            clear_pending_on_manager(manager)
            changed_domains.add("system")
            ch_done, dom_done = AlertManager.process_alert(
                manager._state, reload_alert_complete(alert_scope)
            )
            state_changed |= ch_done
            changed_domains |= dom_done
            return state_changed, changed_domains

        # B9A / B10G: Hue preset CRUD must be lightning fast.
        # Avoid full load_config() + rebuild_core_metadata() (which triggers NVRAM + all integration reloads).
        if scope == "hue_presets":
            try:
                from core.hue_presets_store import read_presets
                from core.config import HuePresetConfig
                from logic.automation_rules import AutomationEngine

                raw_presets = read_presets()
                new_presets: dict[str, HuePresetConfig] = {}
                for key, raw in raw_presets.items():
                    if not isinstance(raw, dict):
                        continue
                    xy = raw.get("xy")
                    xy_val = xy if isinstance(xy, list) and len(xy) >= 2 else None
                    rgb_val = raw.get("rgb")
                    new_presets[str(key)] = HuePresetConfig(
                        name=str(raw.get("name") or key),
                        bri=int(raw.get("bri") or 0),
                        xy=xy_val,
                        rgb=rgb_val,
                    )

                # Update in-memory config (used by automation rules at runtime)
                if getattr(manager._config, "hue", None) is not None:
                    manager._config.hue.presets = new_presets

                # Update UI-facing state only (no metadata rebuild, no NVRAM reload)
                manager._state.system.hue_presets = {k: v.model_dump() for k, v in new_presets.items()}

                # Reset any cached config reference in rules engine
                AutomationEngine._config = None

                ch_done, dom_done = AlertManager.process_alert(
                    manager._state, reload_alert_complete(alert_scope)
                )
                state_changed |= ch_done
                changed_domains |= dom_done
                changed_domains.add("system")
                return state_changed, changed_domains
            except Exception as e:
                await manager.logger.error(f"Fast hue_presets reload failed; falling back to full reload: {e}")
                alert_scope = "full"

        # G16: scoped `lg` — refresh LG maps/apps without Hue/Onkyo/Z-Wave recycle
        if scope == "lg":
            try:
                new_config = load_config()
                manager._config.lg = getattr(new_config, "lg", None)
                if getattr(manager, "lg_bridge", None):
                    await manager.lg_bridge.reload_config(new_config)
                # UI catalog for Blockly
                lg_cfg = getattr(manager._config, "lg", None)
                if lg_cfg and getattr(lg_cfg, "apps", None):
                    manager._state.system.lg_apps = {
                        str(k): (getattr(v, "label", None) or str(k))
                        for k, v in lg_cfg.apps.items()
                    }
                else:
                    manager._state.system.lg_apps = {}
                manager.rebuild_core_metadata()
                ch_done, dom_done = AlertManager.process_alert(
                    manager._state, reload_alert_complete(alert_scope)
                )
                state_changed |= ch_done
                changed_domains |= dom_done
                changed_domains.update({"system", "devices", "device_metadata"})
                return state_changed, changed_domains
            except Exception as e:
                await manager.logger.error(f"Fast lg reload failed; falling back to full reload: {e}")
                alert_scope = "full"

        from logic.automation_rules import AutomationEngine
        new_config = load_config()
        manager._config = new_config
        # G29: full reload repairs include-page devices that are already not included.
        from core.include_remove import repair_unincluded_include_devices
        if repair_unincluded_include_devices(manager):
            new_config = load_config()
            manager._config = new_config
            manager.entity_registry.reload()
        AutomationEngine._config = None  # Reset rules engine cached reference copy
        # Keep WISC start-gate UI in sync with sauna.door_closed_max_mins after reload.
        if getattr(manager._config, "sauna", None) is not None:
            manager._state.sauna.door_closed_max_mins = int(
                getattr(manager._config.sauna, "door_closed_max_mins", 5) or 5
            )

        # Delegate metadata assembly to the atomic rebuilder
        manager.rebuild_core_metadata()

        # D1: scoped reload — skip bridge recycle for Timers & types saves.
        full_recycle = scope not in ("auto_off_metadata", "timers_types", "product_types", "hue_presets", "lg")
        if full_recycle:
            # RECYCLE HUE INTEGRATION MAPPINGS & CONNECTIONS
            if manager.hue_bridge:
                await manager.hue_bridge.stop()
                manager.hue_bridge._config = new_config
                manager.hue_bridge._initialize_mappings()
                await manager.hue_bridge.start()

            # Rebuild RFX hex translation maps from the new native_rfx list
            if getattr(manager, "rfxcom_bridge", None):
                manager.rfxcom_bridge._outbound_map.clear()
                manager.rfxcom_bridge._inbound_map.clear()
                manager.rfxcom_bridge._last_known_states.clear()
                manager.rfxcom_bridge._build_translation_maps()

            # Refresh Sonos device/station maps and speaker sockets
            if getattr(manager, "sonos_bridge", None):
                import soco
                bridge = manager.sonos_bridge
                sonos_cfg = new_config.sonos
                bridge.device_map = sonos_cfg.device_map if sonos_cfg else {}
                bridge.stations = sonos_cfg.stations if sonos_cfg else {}
                bridge.max_vol = sonos_cfg.max_volume if sonos_cfg else 70
                new_speakers = {}
                for idx, node in bridge.device_map.items():
                    existing = bridge.speakers.get(idx)
                    new_speakers[idx] = existing if existing is not None else soco.SoCo(node.ip)
                bridge.speakers = new_speakers

            # Recycle Onkyo TCP listeners against the new device map
            if getattr(manager, "onkyo_bridge", None):
                was_running = getattr(manager.onkyo_bridge, "_running", False)
                if was_running:
                    await manager.onkyo_bridge.stop()
                manager.onkyo_bridge.config = new_config.onkyo
                manager.onkyo_bridge.device_map = (
                    new_config.onkyo.device_map if new_config.onkyo else {}
                )
                manager.onkyo_bridge.max_vol = (
                    new_config.onkyo.max_volume if new_config.onkyo else 60
                )
                if was_running and manager._state.system.onkyo_integration_enabled:
                    await manager.onkyo_bridge.start()

            # Refresh LG maps / host (G16); keep poll running
            if getattr(manager, "lg_bridge", None):
                await manager.lg_bridge.reload_config(new_config)

            # Refresh HomeWizard metric map (G10); keep poll running
            if getattr(manager, "homewizard_bridge", None):
                manager.homewizard_bridge.apply_reload(new_config)

            # Refresh Water-Link meter / poll settings (G24); keep poll running
            if getattr(manager, "waterlink_bridge", None):
                manager.waterlink_bridge.apply_reload(new_config)

            # Refresh Shelly include map (G27); keep poll and sockets running
            if getattr(manager, "shelly_bridge", None):
                manager.shelly_bridge.apply_reload(new_config)

        state_changed = True
        changed_domains.update({"system", "devices", "device_metadata"})

        ch_done, dom_done = AlertManager.process_alert(
            manager._state, reload_alert_complete(alert_scope)
        )
        state_changed |= ch_done
        changed_domains |= dom_done

        # Automatically trigger a system sweep 2 seconds after a full config reload
        if full_recycle:
            manager._timer_manager.schedule("post_reload_sweep", int(time.time()) + 2, "SYSTEM_SWEEP_REQUESTED",
                                            {"reason": "config_reload"})
    except Exception as e:
        ch_fail, dom_fail = AlertManager.process_alert(
            manager._state, reload_alert_failed(alert_scope, str(e))
        )
        state_changed |= ch_fail
        changed_domains |= dom_fail

    return state_changed, changed_domains


async def handle_system_sweep_requested(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    payload = event.payload or {}
    state_changed = False
    changed_domains = set()

    EnvironmentScheduler.recalculate_schedule(manager._state, manager._config, manager._start_time, manager.dispatch)

    sns = manager._state.sensors
    now = int(time.time())

    # ENHANCED RECOVERY GUARD
    reason = payload.get("reason")
    is_passive_sweep = reason in ["network_recovery", "config_reload", None]
    uptime = int(time.time() - manager._start_time)

    if is_passive_sweep or uptime < 180:
        logger.info(
            f"[Sweeper] Skipping time-series alignment "
            f"(reason={reason!r}, uptime={uptime}s, passive={is_passive_sweep})."
        )
    else:
        today = datetime.fromtimestamp(now).date()

        if sns.env_schedule_blinds_open_unix and sns.env_schedule_blinds_close_unix:
            if sns.env_schedule_blinds_open_unix <= now < sns.env_schedule_blinds_close_unix:
                logger.info("[Sweeper] Blinds window active — dispatch BLINDS_OPEN_TRIGGER.")
                manager.dispatch(Event(type=EventType.BLINDS_OPEN_TRIGGER))
            else:
                logger.info("[Sweeper] Blinds window inactive — dispatch BLINDS_CLOSE_TRIGGER.")
                manager.dispatch(Event(type=EventType.BLINDS_CLOSE_TRIGGER))

        if sns.env_schedule_twilight_morning_on_unix and sns.env_schedule_twilight_morning_off_unix:
            sunrise_today = (
                sns.sunrise_unix
                and datetime.fromtimestamp(sns.sunrise_unix).date() == today
            )
            if not sunrise_today:
                logger.info("[Sweeper] Morning twilight skipped — sunrise date ≠ today.")
            elif sns.env_schedule_twilight_morning_on_unix <= now < sns.env_schedule_twilight_morning_off_unix:
                logger.info("[Sweeper] Morning twilight active — dispatch MORNING_ON_TRIGGER.")
                manager.dispatch(Event(type=EventType.MORNING_ON_TRIGGER))
            else:
                logger.info("[Sweeper] Morning twilight inactive — dispatch SUNRISE_TRIGGER.")
                manager.dispatch(Event(type=EventType.SUNRISE_TRIGGER))

        if sns.env_schedule_twilight_evening_on_unix and sns.env_schedule_twilight_evening_off_unix:
            sunset_today = (
                sns.sunset_unix
                and datetime.fromtimestamp(sns.sunset_unix).date() == today
            )
            if not sunset_today:
                logger.info("[Sweeper] Evening twilight skipped — sunset date ≠ today.")
            elif sns.env_schedule_twilight_evening_on_unix <= now < sns.env_schedule_twilight_evening_off_unix:
                logger.info("[Sweeper] Evening twilight active — dispatch SUNSET_TRIGGER.")
                manager.dispatch(Event(type=EventType.SUNSET_TRIGGER))
            else:
                logger.info("[Sweeper] Evening twilight inactive — dispatch EVENING_OFF_TRIGGER.")
                manager.dispatch(Event(type=EventType.EVENING_OFF_TRIGGER))

    ch, dom = AlertManager.process_alert(manager._state,
                                         "🟢 System Sweeper complete. Suntime-based events synchronized.")
    state_changed |= ch
    changed_domains |= dom

    return state_changed, changed_domains


async def handle_zwave_discovery(event: Event, manager: Any) -> Tuple[bool, Set[str]]:
    """Places newly discovered Z-Wave endpoints into the Inbox for UI provisioning."""
    payload = event.payload or {}
    path = payload.get("path")
    if not path:
        return False, set()

    # Use the path as the unique key to deduplicate noise and instantly overwrite old values
    manager._state.system.zwave_inbox[path] = {
        "node_name": payload.get("node_name"),
        "command_class": payload.get("command_class"),
        "value": payload.get("value"),
        "last_seen": int(time.time())
    }
    return True, {"system"}

