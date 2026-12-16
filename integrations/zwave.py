# --- file: integrations/zwave.py ---
import json
import asyncio
from typing import Any, Dict, List, Optional, Tuple
from core.models import Event, EventType, SystemState, device_name, format_device_ref
from core.event_catalog import legacy_key_for_bus_token
from core.command_commit import claim_and_finish, claim_payload
from core.state_manager import StateManager
from core.logger import WanosComponent


class ZWaveJSUIBridge(WanosComponent):
    def __init__(self, state_manager: StateManager, mqtt_client: Any) -> None:
        super().__init__(state_manager)
        self.mqtt_client = mqtt_client
        self.name_to_idx: dict[str, int] = {}
        self.idx_to_name: dict[int, str] = {}
        # Last *inbound* report only. Outbound commands must not write this, or
        # the mesh arrival (same %) is dropped and shutter % automations never wake.
        self._last_known_states: dict[int, Any] = {}
        self._integration_enabled: bool = False

        # Re-scoped tracking booleans for lazy-boot architecture
        self.is_mqtt_engine_alive: bool = False
        self._is_mapped: bool = False
        self._was_hardware_connected: bool = False
        self._last_config_id: int = 0

        # Debounce Tracker for MQTT Heartbeats
        self._last_heartbeat_processed: float = 0.0

        # Stable temperature/history heartbeat for Z-Wave temp probes.
        # Without this, day charts show islands whenever the Z-Wave JS UI only reports on-change.
        self._temp_heartbeat_task: Optional[asyncio.Task] = None

    @property
    def mqtt_prefix(self) -> str:
        """Dynamically pulls the MQTT prefix from config (defaults to 'zwave')"""
        zwave_conf = getattr(self.state_manager._config, "zwave", None)
        return getattr(zwave_conf, "mqtt_prefix", "zwave") if zwave_conf else "zwave"

    async def start(self) -> None:
        # SILENT STANDBY: Only listen for the Z-Wave JS UI authoritative driver status
        await self.mqtt_client.subscribe(f"{self.mqtt_prefix}/driver/status", self._parse_hardware_status)

        # ⚡ OUT-OF-BAND DATA PLANE WATCHDOG
        # Subscribes to the heartbeat immediately so it bypasses the integration ON/OFF deadlock
        await self.mqtt_client.subscribe(f"{self.mqtt_prefix}/_EVENTS/+/controller/statistics_updated",
                                         self._parse_heartbeat)

        # Listen to internal state changes to detect when the USB stick is plugged in
        self.state_manager.register_listener(self._on_state_changed)

        # Background loop: mimic SHT11 stable read cadence (60s normally, 10s while sauna is active).
        self._temp_heartbeat_task = asyncio.create_task(self._zwave_temp_heartbeat_loop())

        await self.logger.info(
            f"[Z-Wave] Bridge in Silent Standby. Prefix '{self.mqtt_prefix}'. Waiting for hardware detection.")

    async def _parse_heartbeat(self, topic: str, payload: str) -> None:
        """Dedicated out-of-band interceptor for the MQTT Data Plane heartbeat."""
        import time
        now = time.time()

        # Throttle Guard: Ignore duplicate heartbeats arriving within 2 seconds of each other
        if now - self._last_heartbeat_processed > 2.0:
            self._last_heartbeat_processed = now
            self.state_manager.dispatch(Event(type=EventType.ZWAVE_HEARTBEAT, payload={}))

    async def _parse_hardware_status(self, topic: str, payload: str) -> None:
        """
        Parses the driver payload from Z-Wave JS UI to update self.is_mqtt_engine_alive.
        The driver payload is a raw string/boolean: "true" or "false".
        """
        try:
            is_alive = payload.strip().lower() == "true"

            if is_alive and not self.is_mqtt_engine_alive:
                self.is_mqtt_engine_alive = True
                await self.logger.success("[Z-Wave] JS Engine is online.")
            elif not is_alive and self.is_mqtt_engine_alive:
                self.is_mqtt_engine_alive = False
                await self.logger.error("🔴 [Z-Wave] Z-Wave JS Engine reported OFFLINE.")
        except Exception as e:
            await self.logger.error(f"[Z-Wave] Failed to parse hardware driver status: {e}")

    async def stop(self) -> None:
        await self.logger.warning("[Z-Wave] Z-Wave Bridge stopped.")
        if self._temp_heartbeat_task:
            self._temp_heartbeat_task.cancel()
            try:
                await self._temp_heartbeat_task
            except asyncio.CancelledError:
                pass
            self._temp_heartbeat_task = None

    @staticmethod
    def _climate_values_from_device(dev: Any) -> Tuple[Optional[float], Optional[float]]:
        """
        Resolve last known T/RH from RAM.

        Z-Wave temp probes dual-dispatch TEMP_UPDATED (dict) then HUB_STATE_CHANGED
        with a display string like "21.4 °C", which overwrites the dict. Heartbeats
        must accept both shapes. Returns (temp, hum); either may be None.
        """
        if dev is None or dev == "DEAD" or dev == "Sync...":
            return None, None
        if isinstance(dev, dict):
            temp = dev.get("temp")
            hum = dev.get("hum")
            try:
                temp_f: Optional[float] = float(temp) if temp is not None else None
            except (TypeError, ValueError):
                temp_f = None
            try:
                hum_f: Optional[float] = float(hum) if hum is not None else None
            except (TypeError, ValueError):
                hum_f = None
            return temp_f, hum_f
        if isinstance(dev, (int, float)):
            return float(dev), None
        if isinstance(dev, str):
            s = dev.strip()
            if s.upper() in ("DEAD", "SYNC..."):
                return None, None
            # "21.4 °C" / "21.4" — take leading float
            num = ""
            for ch in s.replace(",", "."):
                if ch.isdigit() or ch in ".-":
                    num += ch
                elif num:
                    break
            try:
                return float(num), None
            except (TypeError, ValueError):
                return None, None
        return None, None

    async def _zwave_temp_heartbeat_loop(self) -> None:
        """
        Z-Wave JS UI often emits temperature only on-change (not on a fixed interval).
        To keep WanOS climate day charts continuous, we write history on a stable cadence
        using the *last known* sensor values from RAM, as long as the node is not marked DEAD.
        """
        try:
            while True:
                sm = self.state_manager
                admin = sm._state.system

                # Mimic SHT11: poll faster while sauna is active.
                # Sauna lives on root SystemState, not SystemAdminState.
                try:
                    sauna_active = bool(sm._state.sauna.active)
                except Exception:
                    sauna_active = False
                sleep_cadence: float = 10.0 if sauna_active else 60.0
                await asyncio.sleep(sleep_cadence)

                try:
                    # Skip when Z-Wave data plane is frozen/offline.
                    if not getattr(admin, "zwave_data_alive", False) or not getattr(
                        admin, "zwave_integration_enabled", False
                    ):
                        continue
                    if not hasattr(sm, "sensor_history"):
                        continue

                    # Temperature probes are mapped into 76xxx as temp_hum nodes.
                    for idx, meta in list((sm._state.device_metadata or {}).items()):
                        try:
                            if not isinstance(meta, dict):
                                continue
                            idx_int = int(idx)
                            if meta.get("origin") != "zwave":
                                continue
                            if not (76000 <= idx_int < 77000):
                                continue

                            temp, hum = self._climate_values_from_device(
                                sm._state.devices.get(idx_int)
                            )
                            if temp is None:
                                continue

                            # Paired when RH exists; else temp-only (garage/toilet).
                            if hum is None:
                                sm.sensor_history.note_climate_temp(idx_int, temp)
                            else:
                                sm.sensor_history.note_climate_reading(
                                    idx_int, temp, hum
                                )
                        except Exception:
                            # One bad idx must not kill the heartbeat task.
                            continue
                except Exception:
                    # Keep looping even if a tick fails (e.g. transient state race).
                    continue

        except asyncio.CancelledError:
            return

    async def _parse_inbound(self, topic: str, payload: str) -> None:
        """Parses physical sensor updates coming from the Z-Wave JS UI MQTT Broker"""
        if not self._integration_enabled:
            return

        try:
            data: dict[str, Any] = json.loads(payload)

            # ⚡ DATA TYPE GUARD
            # Z-Wave JS UI sometimes broadcasts raw scalar values (like true/false) on root topics.
            # If it's not a JSON dictionary object, we drop it to prevent attribute errors.
            if not isinstance(data, dict):
                return

            prefix = self.mqtt_prefix

            # 1. Strip the prefix to match internal routing logic
            if topic.startswith(f"{prefix}/"):
                mapped_path = topic[len(prefix) + 1:]
            else:
                return

            # 2. Dead Node Interceptor (Topics ending in /status)
            parts = mapped_path.split('/')
            if len(parts) == 2 and parts[1] == "status":
                node_name = parts[0]
                status_val = data.get("status", "").lower()

                if status_val == "dead":
                    for cfg_path, idx in self.name_to_idx.items():
                        if cfg_path.startswith(f"{node_name}/"):
                            if self._last_known_states.get(idx) == "DEAD":
                                continue
                            self._last_known_states[idx] = "DEAD"

                            # Fetch the custom name we pre-seeded during boot
                            custom_name = device_name(
                                self.state_manager._state, idx, f"Z-Wave Node {node_name}"
                            )

                            # Push explicit DEAD intent to the frontend
                            self.state_manager.dispatch(Event(
                                type=EventType.HUB_STATE_CHANGED,
                                payload={
                                    "idx": idx,
                                    "state": "DEAD",
                                    "name": custom_name,
                                    "device_type": "switch",
                                    "origin": "zwave",
                                    "is_initialization": False
                                }
                            ))
                return

            # 3. Intent vs State: Ensure the payload contains a valid state object
            raw_val = data.get("value")
            if raw_val is None:
                return

            # Normalize path tracking strings to securely strip leaf node identifiers
            if mapped_path.endswith("/currentValue"):
                base_path = mapped_path[:-13]
            elif mapped_path.endswith("/value"):
                base_path = mapped_path[:-6]
            else:
                base_path = mapped_path

            # Isolate network routing arrays
            parts = base_path.split('/')
            if len(parts) < 2:
                return
            node_name = parts[0]
            command_class = parts[1]

            # Suppress high-volume kWh history counters and accumulator resets from CC 50
            if command_class == "50" and ("65537" in base_path or "66049" in base_path or "reset" in base_path):
                return

            target_idx = self.name_to_idx.get(base_path)

            if not target_idx:
                # ⚡ INBOX INTERCEPTOR ⚡
                # Filter out Node 1 (Controller) and metadata/object configuration noise completely
                if node_name == "1" or "duration" in mapped_path or "targetValue" in mapped_path:
                    return

                # Forward unmapped actionable classes (Switches, Shutters, Motion, Multilevel Sensors, Meters)
                if command_class in ["25", "37", "38", "48", "49", "50"]:
                    # Clean up the display value if it arrives encapsulated inside a dictionary object
                    display_val = raw_val.get("value") if isinstance(raw_val, dict) else raw_val

                    self.state_manager.dispatch(Event(
                        type=EventType.ZWAVE_DISCOVERY,
                        payload={
                            "path": base_path,
                            "node": node_name,
                            "command_class": command_class,
                            "value": display_val
                        }
                    ))
                return

            # Safely extract routing info for logging and logic
            # Fetch the custom name we pre-seeded, or fallback
            custom_name = device_name(
                self.state_manager._state, target_idx, f"Z-Wave Node {node_name}"
            )

            if raw_val is None:
                return

            # 4. Route Command Classes
            # CC 37: Binary Switches
            if command_class == "37":
                state_str = "ON" if raw_val in [True, 1, "ON", "true"] else "OFF"

                if self._last_known_states.get(target_idx) == state_str:
                    return
                self._last_known_states[target_idx] = state_str

                self.state_manager.dispatch(Event(
                    type=EventType.HUB_STATE_CHANGED,
                    payload={
                        "idx": target_idx,
                        "state": state_str,
                        "name": custom_name,
                        "device_type": "switch",
                        "origin": "zwave",
                        "is_initialization": False
                    }
                ))

            # CC 38: Multilevel Switches (Blinds / Dimmers)
            elif command_class == "38":
                try:
                    state_val = int(raw_val)
                    # ⚡ INBOUND CLAMP: Map hardware limit (99) back to clean UI metric (100)
                    if state_val == 99:
                        state_val = 100
                except ValueError:
                    state_val = 0

                old_reported = self._last_known_states.get(target_idx)
                if old_reported == state_val:
                    return
                self._last_known_states[target_idx] = state_val

                self.state_manager.dispatch(Event(
                    type=EventType.HUB_STATE_CHANGED,
                    payload={
                        "idx": target_idx,
                        "state": state_val,
                        "old_value": old_reported,
                        "name": custom_name,
                        "device_type": "blinds",
                        "origin": "zwave",
                        "is_initialization": False
                    }
                ))

            # CC 50: Power Meters, Electric Meters, and Line Voltage Monitors
            elif command_class == "50":
                try:
                    val_float = float(raw_val)

                    # ⚡ LINE VOLTAGE INTERCEPTOR: Node 50 Endpoint 0 Value 66561 reports AC Mains Voltage
                    if "66561" in base_path:
                        voltage_rounded: int = int(round(val_float))
                        self.state_manager.dispatch(Event(
                            type=EventType.HUB_STATE_CHANGED,
                            payload={
                                "idx": target_idx,
                                "state": f"{voltage_rounded} V",
                                "name": custom_name,
                                "device_type": "sensor",
                                "origin": "zwave",
                                "is_initialization": False
                            }
                        ))
                    else:
                        self.state_manager.dispatch(Event(
                            type=EventType.POWER_UPDATED,
                            payload={
                                "idx": target_idx,
                                "value": val_float,
                                "device_type": "power",
                                "origin": "zwave",
                                "name": custom_name
                            }
                        ))
                        # ⚡ DUAL-DISPATCH: Push formatted string directly to the Device Explorer UI
                        self.state_manager.dispatch(Event(
                            type=EventType.HUB_STATE_CHANGED,
                            payload={
                                "idx": target_idx,
                                "state": f"{val_float} W",
                                "name": custom_name,
                                "device_type": "power",
                                "origin": "zwave",
                                "is_initialization": False
                            }
                        ))
                except (ValueError, TypeError):
                    pass

            # CC 48: Binary Sensors (Physical Motion Transceivers / Tamper Flags)
            elif command_class == "48":
                state_str = "ON" if raw_val in [True, 1, "ON", "true", "Motion"] else "OFF"
                if self._last_known_states.get(target_idx) == state_str:
                    return
                self._last_known_states[target_idx] = state_str

                self.state_manager.dispatch(Event(
                    type=EventType.HUB_STATE_CHANGED,
                    payload={
                        "idx": target_idx,
                        "state": state_str,
                        "name": custom_name,
                        "device_type": "motion",
                        "origin": "zwave",
                        "is_initialization": False
                    }
                ))

            # CC 49: Multilevel Sensors (Live Wattage Power, Air Temperature, Illuminance Lux)
            elif command_class == "49":
                try:
                    val_float = float(raw_val)
                    lower_path = base_path.lower()

                    if "power" in lower_path:
                        self.state_manager.dispatch(Event(
                            type=EventType.POWER_UPDATED,
                            payload={
                                "idx": target_idx,
                                "value": val_float,
                                "device_type": "power",
                                "origin": "zwave",
                                "name": custom_name
                            }
                        ))
                        # ⚡ DUAL-DISPATCH: Push formatted string directly to the Device Explorer UI
                        self.state_manager.dispatch(Event(
                            type=EventType.HUB_STATE_CHANGED,
                            payload={
                                "idx": target_idx,
                                "state": f"{val_float} W",
                                "name": custom_name,
                                "device_type": "power",
                                "origin": "zwave",
                                "is_initialization": False
                            }
                        ))
                    elif "temp" in lower_path or "air" in lower_path:
                        self.state_manager.dispatch(Event(
                            type=EventType.TEMP_UPDATED,
                            payload={
                                "idx": target_idx,
                                "value": val_float,
                                "name": custom_name
                            }
                        ))
                        # ⚡ DUAL-DISPATCH: Push formatted string directly to the Device Explorer UI
                        self.state_manager.dispatch(Event(
                            type=EventType.HUB_STATE_CHANGED,
                            payload={
                                "idx": target_idx,
                                "state": f"{val_float} °C",
                                "name": custom_name,
                                "device_type": "sensor",
                                "origin": "zwave",
                                "is_initialization": False
                            }
                        ))
                    elif "humid" in lower_path:
                        self.state_manager.dispatch(Event(
                            type=EventType.HUMIDITY_UPDATED,
                            payload={
                                "idx": target_idx,
                                "value": int(val_float),
                                "name": custom_name
                            }
                        ))
                        # ⚡ DUAL-DISPATCH: Push formatted string directly to the Device Explorer UI
                        self.state_manager.dispatch(Event(
                            type=EventType.HUB_STATE_CHANGED,
                            payload={
                                "idx": target_idx,
                                "state": f"{int(val_float)} %",
                                "name": custom_name,
                                "device_type": "sensor",
                                "origin": "zwave",
                                "is_initialization": False
                            }
                        ))
                    elif "illuminance" in lower_path:
                        # ⚡ DUAL-DISPATCH: Push formatted string directly to the Device Explorer UI
                        self.state_manager.dispatch(Event(
                            type=EventType.HUB_STATE_CHANGED,
                            payload={
                                "idx": target_idx,
                                "state": f"{int(val_float)} Lux",
                                "name": custom_name,
                                "device_type": "sensor",
                                "origin": "zwave",
                                "is_initialization": False
                            }
                        ))
                except (ValueError, TypeError):
                    pass

        except Exception as e:
            await self.logger.error(f"[Z-Wave] Parser error on topic {topic}: {e}")

    async def _on_state_changed(self, state: SystemState, events: List[Event] = None) -> None:
        """Acts as the Lazy-Boot Gateway and handles OUTBOUND commands to the ZBT-2"""

        # --- HARDWARE DETECTION LOGGING ---
        if state.system.zwave_hardware_connected and not self._was_hardware_connected:
            self._was_hardware_connected = True
            await self.logger.success("[Z-Wave] Physical USB stick detected.")
        elif not state.system.zwave_hardware_connected and self._was_hardware_connected:
            self._was_hardware_connected = False
            await self.logger.error("🔴 [Z-Wave] Physical USB stick unplugged.")

        # --- HOT-RELOAD DETECTOR ---
        # Natively inspects the event batch for an explicit reload request to eliminate fragile memory address hacks
        is_config_reload = False
        if events:
            for event in events:
                if event.type == EventType.CONFIG_RELOAD_REQUESTED:
                    # Ignore preset-only reloads; they must not force Z-Wave re-mapping.
                    scope = str((event.payload or {}).get("scope") or "").strip().lower()
                    scopes_raw = (event.payload or {}).get("scopes")
                    skip_scopes = frozenset(
                        {"hue_presets", "automations", "events", "timers_types", "auto_off_metadata", "product_types"}
                    )
                    if scope in skip_scopes:
                        continue
                    if isinstance(scopes_raw, list):
                        normalized = {
                            str(s or "").strip().lower()
                            for s in scopes_raw
                            if str(s or "").strip()
                        }
                        if normalized and normalized <= skip_scopes:
                            continue
                    is_config_reload = True
                    break

        if is_config_reload and self._is_mapped:
            self._is_mapped = False
            self._integration_enabled = False  # Reset to force a clean, synchronous MQTT re-subscription cycle
            await self.logger.info("🔄 [Z-Wave] Core config reload detected. Rebuilding endpoint translations...")

        # --- LAZY BOOT & HARDWARE MAPPING ---
        # Only wake up and map nodes if Tier 1 (USB) and Tier 2 (MQTT LWT) are both verified
        if state.system.zwave_hardware_connected and self.is_mqtt_engine_alive and not self._is_mapped:
            zwave_conf = getattr(self.state_manager._config, "zwave", None)

            if zwave_conf and zwave_conf.device_map:
                # Expose raw configuration mapping to the frontend's PERMANENT memory
                self.state_manager._state.system.zwave_mapped = zwave_conf.device_map
                self.state_manager._state.system.zwave_usb_path = getattr(zwave_conf, "usb_path", "")

                # ⚡ PURGE ORPHANED NODES
                # Identify IDXs that were mapped previously but are absent from the new config.
                new_idxs = [int(k) for k in zwave_conf.device_map.keys()]
                for old_idx in list(self.idx_to_name.keys()):
                    if old_idx not in new_idxs:
                        # Explicitly nullify the state in RAM
                        if old_idx in self.state_manager._state.device_metadata:
                            self.state_manager._state.device_metadata[old_idx] = None
                        if old_idx in self.state_manager._state.devices:
                            self.state_manager._state.devices[old_idx] = None
                        self.state_manager.entity_registry.mark_removed(old_idx)

                        # Dispatch a dummy event to guarantee the SSE stream pushes the 'null' payloads to the UI
                        self.state_manager.dispatch(Event(
                            type=EventType.HUB_STATE_CHANGED,
                            payload={"idx": old_idx, "state": None, "device_type": "unknown", "origin": "zwave",
                                     "is_initialization": False}
                        ))
                        await self.logger.warning(
                            f"[Z-Wave] Orphaned node "
                            f"({format_device_ref(self.state_manager._state, old_idx)}) purged from RAM."
                        )

                # Soft-hide baseline from deviceexplorer_hide (+ motion auto-hide below)
                hidden_list: list[int] = list(self.state_manager._state.system.hidden_explorer_idxs)

                self.idx_to_name.clear()
                self.name_to_idx.clear()

                for idx, mapping_str in zwave_conf.device_map.items():
                    # Automatically append motion sensor block keys to the hidden collection
                    if 75000 <= idx < 76000 and idx not in hidden_list:
                        hidden_list.append(idx)

                    # Parse the Pipe delimiter
                    if "|" in mapping_str:
                        parts = [s.strip() for s in mapping_str.split("|")]
                        clean_path = parts[0]
                        custom_name = parts[1] if len(parts) > 1 else f"Z-Wave Node {clean_path.split('/')[0]}"
                    else:
                        clean_path = mapping_str.strip()
                        custom_name = f"Z-Wave Node {clean_path.split('/')[0]}"

                    self.idx_to_name[idx] = clean_path
                    self.name_to_idx[clean_path] = idx

                    # ATOMIC METADATA SEEDING: Ruthlessly overwrite existing metadata to guarantee parity on hot-reloads
                    hw_type = "sensor"
                    # Explicit path check prevents voltage monitors under index 71xxx from being misclassified as switches
                    if "66561" in clean_path:
                        hw_type = "sensor"
                    elif 71000 <= idx < 73000:
                        hw_type = "switch"
                    elif 73000 <= idx < 74000:
                        hw_type = "blinds"
                    elif 74000 <= idx < 75000:
                        hw_type = "power"
                    elif 75000 <= idx < 76000:
                        hw_type = "motion"
                    elif 76000 <= idx < 77000:
                        hw_type = "temp_hum"

                    self.state_manager._state.device_metadata[idx] = {
                        "name": custom_name,
                        "type": hw_type,
                        "origin": "zwave",
                    }
                    self.state_manager.ensure_entity_id(idx)

                    # STATE SEEDING: Force the frontend to draw newly mapped devices instantly
                    if idx not in self.state_manager._state.devices:
                        self.state_manager.dispatch(Event(
                            type=EventType.HUB_STATE_CHANGED,
                            payload={
                                "idx": idx,
                                "state": "Sync...",
                                "name": custom_name,
                                "device_type": hw_type,
                                "origin": "zwave",
                                "is_initialization": True
                            }
                        ))

                # This assignment perfectly bypasses the system_handlers.py list wipeout race condition
                self.state_manager._state.system.hidden_explorer_idxs = hidden_list
                self.state_manager.sync_hidden_metadata()
                self.state_manager.flush_entity_registry()
                # Lazy map runs after boot rebuild — restamp so device_product_types
                # (Timers & types light overrides) apply to Z-Wave binary actuators.
                self.state_manager._stamp_resolved_product_types()
                # D3: atomic metadata seed drops command_readonly — restamp outbound ban
                self.state_manager.sync_switch_readonly_metadata()

            self._is_mapped = True
            await self.logger.info(
                f"[Z-Wave] Engine Online. Mapped {len(self.idx_to_name)} dedicated Z-Wave nodes. Waiting for UI arming...")

        # --- OUTBOUND COMMAND ROUTING & LAZY SUBSCRIPTION ---
        current_enabled = state.system.zwave_integration_enabled
        if current_enabled and not self._integration_enabled:
            self._integration_enabled = True
            await self.logger.success("[Z-Wave] Integration ENABLED via UI.")

            # Subscribe to telemetry ONLY at the exact moment the integration is armed.
            # This prevents Mosquitto from flushing its retained messages into the void before WanOS is ready.
            if self._is_mapped:
                await self.mqtt_client.subscribe(f"{self.mqtt_prefix}/#", self._parse_inbound)
                await self.logger.info(f"[Z-Wave] Telemetry stream opened for {len(self.idx_to_name)} nodes.")

        elif not current_enabled and self._integration_enabled:
            self._integration_enabled = False
            await self.logger.info("[Z-Wave] Integration DISABLED via UI.")

        if not self._integration_enabled or not events or not getattr(self.mqtt_client, 'is_connected', False):
            return

        for event in events:
            # B10B: catalog events arrive as UUID bus tokens; compare via legacy key.
            if legacy_key_for_bus_token(event.type) != "HUB_STATE_CHANGED":
                continue

            payload = event.payload or {}
            idx = payload.get("idx")
            try:
                if idx is not None:
                    idx = int(idx)
                    payload["idx"] = idx
            except (TypeError, ValueError):
                pass
            new_state = payload.get("state")
            origin = payload.get("origin")
            is_force = payload.get("force", False)

            # Prevent infinite loops: Don't echo commands back to Z-Wave if Z-Wave sent them
            if origin == "zwave" and not is_force:
                continue

            # ⚡ READ-ONLY HARD-DENY INTERLOCK: Pi power relay only (71040).
            # SSR 71036 is commandable; soft-hidden via deviceexplorer_hide.
            if idx == 71040:
                await self.logger.warning(
                    f"🛡️ Z-Wave Bridge intercepted and dropped an unauthorized outbound command to "
                    f"Pi safety relay ({format_device_ref(self.state_manager._state, idx)})."
                )
                claim_and_finish(self.state_manager, payload, False, "[Z-Wave] Pi safety relay deny")
                continue

            # D3: soft switch read-only — silent drop (no log); matches state_manager gate
            if idx is not None and self.state_manager.is_switch_readonly_idx(idx):
                continue

            prop_path = self.idx_to_name.get(idx)
            if not prop_path:
                continue

            # Binary / other CCs: cache outbound so the mesh echo is not re-dispatched.
            # Blinds: leave last-known as the last *inbound* % so arrival + travel
            # reports still reach automations (optimistic RAM already holds the target).
            meta = self.state_manager._state.device_metadata.get(idx) or {}
            dtype = str(meta.get("type") or "").lower()
            if dtype not in ("blinds", "shutter"):
                self._last_known_states[idx] = new_state

            # Format the target topic for Z-Wave JS UI
            # Z-Wave JS UI uses /targetValue/set to receive intent payloads
            target_topic = f"{self.mqtt_prefix}/{prop_path}/targetValue/set"

            # ⚡ MULTILEVEL INTENT PARSING (100% Clamping)
            # Safely route payload translation based on data type (blinds vs switches).
            # We explicitly clamp '100' down to '99' to respect the Z-Wave CC 38 byte limit.
            if isinstance(new_state, int):
                zwave_payload = {"value": 99 if new_state == 100 else new_state}
            elif isinstance(new_state, str) and new_state.isdigit():
                num_val = int(new_state)
                zwave_payload = {"value": 99 if num_val == 100 else num_val}
            else:
                zwave_payload = {"value": True if new_state == "ON" else False}

            claim_payload(self.state_manager, payload)
            asyncio.create_task(
                self._publish_and_report(payload, target_topic, zwave_payload, idx, new_state, is_force)
            )

    async def _publish_and_report(
        self,
        payload: Dict[str, Any],
        target_topic: str,
        zwave_payload: Dict[str, Any],
        idx: int,
        new_state: Any,
        is_force: bool,
    ) -> None:
        """MQTT publish off the drain path; C18 success = publish() True."""
        ok = await self.mqtt_client.publish(target_topic, zwave_payload)
        if ok:
            if is_force:
                await self.logger.warning(
                    f"⚡ [FORCED] Z-Wave Command Sent: "
                    f"{format_device_ref(self.state_manager._state, idx)} -> {new_state}"
                )
            else:
                origin = str((payload or {}).get("origin") or "").strip()
                origin_suffix = f" origin={origin}" if origin else ""
                await self.logger.info(
                    f"[Z-Wave] Command Sent: "
                    f"{format_device_ref(self.state_manager._state, idx)} -> {new_state}{origin_suffix}"
                )
            claim_and_finish(self.state_manager, payload, True, "")
        else:
            claim_and_finish(self.state_manager, payload, False, "[Z-Wave] MQTT publish failed")
