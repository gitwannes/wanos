# WanOS Codebase, API, and MQTT Reference

This document serves as the master blueprint and reference guide for the directory layouts, inbound/outbound communications, API endpoints, and Event-Driven payload schemas for the WanOS ecosystem.

## 1. Directory & File Structure Blueprint

**Root Directory (`/home/wannes/wanos/`)**
* `config.yaml`: The unified production system configuration file storing the dynamic semantic version string, dynamic runtime limits, sauna/IR/bathroom timing, and manual integration settings. **C47:** `pc_wol.host` / `pc_wol.mac` / `pc_wol.iface` / `pc_wol.off_watts` for the Admin PC WOL modal. (Manual / human-edited; comments preserved.) Automatic domains (`deviceexplorer_hide`, `auto_off_devices`, `automations`) live in `automations.auto.yaml`. Bathroom 1e humidity band (80 / 74) is a Library rule in `automations.auto.yaml`, not `config.yaml`.
* `automations.auto.yaml`: UI/system-owned automatic sections — Explorer soft-hide (`deviceexplorer_hide`), D3 switch read-only (`device_switch_readonly`), auto-off + product-type overrides (`auto_off_devices`, `device_product_types`), automation **rules**, and the `events:` catalog (system + user; bus token = UUID).
* `config_hue.yaml`: PC-owned Hue profile — bridge IP, `device_map`, `group_map`, `scene_map` (provision locally; mirrored to Pi).
* `config_hue_presets.auto.yaml`: Pi-owned **`hue.presets`** (text keys → `{ name, bri, xy|rgb }`; Explorer CRUD on Pi; **StatsRepoPull** into git). Runtime merge in `load_config()`. Explorer/Blocky consume `system.hue_presets`. **B9A:** CRUD via `/api/hue-presets` (add / rename display name / delete-when-unused; unique display names).
* `config_lab.yaml`: Mock architecture state profiles used to seed lab baseline metrics during detachment mode testing.
* `config_hardware.yaml`: Static, layered hardware-pin mapping defining local physical GPIO assignments and communication paths. **Runtime source of truth** for BCM pins and idx wiring on the WanOS Pi. Full BCM inventory (claimed / free / 1-wire notes): [**wanos-pcb** `docs/gpio-map.md`](https://github.com/gitwannes/wanos-pcb/blob/main/docs/gpio-map.md) (stub in this repo: [`gpio-map.md`](gpio-map.md)). KiCad schematic, PCB layout, and JLCPCB ordering are **not** tracked here — see [**wanos-pcb**](https://github.com/gitwannes/wanos-pcb) (`docs/gpio-interface.md` = **wanos-pcb-v1** board map; `docs/gpio-map.md` = WISC production inventory).
* `config_zwave.auto.yaml`: Z-Wave device map (UI/system-owned via `zwaveconfig.html`; not hand-edited as primary workflow). **MirrorExclude** + **StatsRepoPull** (Pi wins into git).
* `config_shelly.auto.yaml`: Shelly include map (include page on the live tree). **MirrorExclude** + **StatsRepoPull** (Pi wins into git).
* `config_homewizard.auto.yaml`: HomeWizard include map (include page on the live tree). **MirrorExclude** + **StatsRepoPull** (Pi wins into git).
* `entity_registry.auto.yaml`: System-owned stable `entity_id` ↔ `idx` registry. Auto-assigned at device birth, frozen across renames; not hand-edited for normal operation. **G29:** include-page untick + Save marks the old row `removed` (and `retired` if that idx is later reused). Re-tick births a new `entity_id`. See `docs/todo/phaseB-blocky.md`.

### Entity ID types (prefixes)

Stable automation identifiers. Pattern is `prefix.<slug>` or `prefix.<kind>.<slug>`. **Phase D** ✅ ([`_archive/phaseD-typing.md`](todo/_archive/phaseD-typing.md)): Z-Wave / RFX actuators use **`zwave.*`** / **`rfx.*`** (vent motors **`zwave.vent.*`**); product **`light`** \| **`switch`** comes from **`device_product_types`** (Timers & types), not the id prefix. **D3:** `device_switch_readonly` bans WanOS outbound switch (Hidden devices RO).

| Prefix / pattern | Used for | Example |
|---|---|---|
| `hue.light.<slug>` | Philips Hue lights | `hue.light.buro_spot` |
| `hue.group.<slug>` | Philips Hue groups | `hue.group.living` |
| `zwave.<slug>` | Z-Wave binary actuators | `zwave.buro_licht` |
| `zwave.vent.<slug>` | Z-Wave vent **motors** | `zwave.vent.badk_1e` |
| `rfx.<slug>` | RFX actuators | `rfx.cinema_schemer` |
| `switch.vent.<slug>` | Wall switch controlling a vent motor | `switch.vent.toilet_ventilatie` |
| `switch.epson` | Epson projector (was `switch.cinema_projector`) | `switch.epson` |
| `switch.lg_tv` | LG webOS TV (G16; idx **62001**) | `switch.lg_tv` |
| `switch.ssr.<slug>` | SSR class | `switch.ssr.sauna` |
| `switch.safety.<slug>` | Safety / critical power class | `switch.safety.wisc` |
| `blinds.<slug>` | Roller shutters / rolluik (display: **shutter**) | `blinds.cinema` |
| `sensor.power.<slug>` | Power meters | `sensor.power.pc` |
| `sensor.temp_hum.<slug>` | Temperature / humidity | `sensor.temp_hum.sauna_high` |
| `sensor.energy.<slug>` | Energy pulse (kWh) | `sensor.energy.kwh_meter` |
| `sensor.*.homewizard.<slug>` | HomeWizard P1 / PV / Energy Socket (G10/G17/G17b include map) | `sensor.power.homewizard.p1_power` |
| `switch.shelly.<slug>` | Shelly Gen2+ relay (G27) | `switch.shelly.plug_1` |
| `sensor.power.shelly.<slug>` | Shelly power W (G27) | `sensor.power.shelly.plug_1` |
| `sensor.energy.shelly.<slug>` | Shelly energy, stored Wh, shown kWh (G27) | `sensor.energy.shelly.plug_1` |
| `sensor.shelly.<slug>` | Shelly voltage / frequency / current / temperature (G27) | `sensor.shelly.plug_1_voltage` |
| `sensor.fluid.waterlink.<slug>` | Water-Link portal meter (G24) | `sensor.fluid.waterlink.digital_meter` |
| `sensor.fluid.<slug>` | Water / fluid pulse | `sensor.fluid.cold` |
| `sensor.door.<slug>` | Door contacts | `sensor.door.sauna` |
| `sensor.generic.<slug>` | Other sensors (motion, system status, etc.) | `sensor.generic.garage_motion` |
| `media_player.<slug>` | Sonos / Onkyo | `media_player.living` |
| `unknown.<slug>` | Tombstones / unclassified | `unknown.idx_71099` |

*(Pre-B10B `scene.<slug>` entity rows for dashboard scenes are **retired**. Explorer buttons come from `dashboard_events` built from `events:` — UUID catalog rows with `show_on_dashboard`, not `scene.*` devices.)*

Birth is automatic; ids freeze after first assignment. Hardware replace keeps `entity_id` and changes `idx`. Orphans keep a registry row with `status: removed`.
* `main.py`: The ASGI web server entry point hosting the FastAPI application instance, lifespan initialization hooks, delta SSE streaming loops, and app-level connection heartbeats.
* `requirements.txt`: Master Python package configuration file locking dependencies for strict type validation and async execution.
* `wanos_boot.sh`: Universal production Bash infrastructure utility script handling process control loops, graceful termination sequences, and multi-file tail debugging routing.
* `wanos-nvram.json`: Atomic Non-Volatile Memory (NVM) store bypassing `log2ram` to persist cumulative hardware metrics (e.g., liters, absolute sauna-circuit Wh on `11001`) and the idle leak baseline (`p_leak_baseline_watts`) across unexpected power losses.
* `helpers/wanos_rsyslog_logcap.sh`: Host rsyslog cap (mirrored). Disables `daemon.log`; rsyslog truncates `/var/log/syslog` at 20 MiB. Siblings: `wanos-syslog-truncate.sh`, `logrotate.rsyslog`. Pi: `sudo bash /home/wannes/wanos/helpers/wanos_rsyslog_logcap.sh`.
* `helpers/smtp_test.py`: Standalone Gmail SMTP probe (`ssl://smtp.gmail.com:465`, AUTH LOGIN). Edit `USER` / `APP_PASSWORD` / `TO` in-file; aborts with WARNING if the password looks like a placeholder (`xxxx xxxx xxxx xxxx`, deny-list, all-same-letter). Plain ASCII console; never prints the password or its base64. **Keep functional parity** with sibling scripts in the **hofmans.be** repo: `smtp_test.php` (primary twin) and `smtp_net_test.php` (net/auth variant — **no** Python twin in WanOS). When changing probe behaviour or the placeholder gate, update both repos.

**core/** (Central Coordination Kernel)
* `__init__.py`: Package initialization contract.
* `config.py`: Strict validation layer powered by Pydantic models to ingest, consolidate, and compile configuration files into type-safe Python data structures. **C47:** optional `pc_wol` (`host`, `mac`, `iface`, `off_watts`).
* `pc_wol.py`: **C47** Admin PC WOL helpers — LAN check, 2× ICMP / 1 s (last reply RTT), `ip -s neigh` on `pc_wol.iface` only (ip may omit `dev` on that filtered row) + readable lines, MAC match, 3× `wakeonlan` to subnet broadcast.
* `logger.py`: Centralized multi-sink logging architecture managing file rotators on RAM drives and custom async MQTT string broadcasters.
* `models.py`: House-wide data structures storing the unified `SystemState`, system administration parameters, sensor arrays, and device matrices.
* `mqtt_transport.py`: Pure, transport-agnostic client wrapper managing network sockets, keep-alives, subscriptions, and automatic hardware retry loops.
* `mqtt_publisher.py`: The domain-scoped MQTT correspondent. Monitors the coordination worker and transforms state updates into target broker topics.
* `nvm_manager.py`: Dedicated I/O engine managing atomic file swaps (`.tmp` to `.json`) for zero-corruption data persistence on the physical SD card.
* `entity_registry.py`: System-owned `entity_id` ↔ idx persistence (`entity_registry.auto.yaml`), birth/freeze, and always-resolve helpers used by `StateManager`. **G29:** include-page re-tick must not reactivate a `removed` row.
* `include_remove.py`: **G29** include-page uncheck blocks, History / actuator-event purge, leftover strip, and boot / full-reload repair.
* `product_type_policy.py`: Resolved product type (`light`|`switch`) — Hue forced light; overrides from `device_product_types`; birth default switch. Stamped onto live `device_metadata` at core rebuild, again after Z-Wave lazy map, and on metadata rewrite (`HUB_STATE_CHANGED`) so Explorer filters stay aligned with Timers & types.
* `switch_readonly_policy.py` / `soft_hide_store.py`: **D3** `device_switch_readonly` map + soft-hide surgical write. Outbound ban stamped as `device_metadata.command_readonly`; silent drop of outbound `HUB_STATE_CHANGED` in `state_manager`.
* `entity_registry_check.py`: Shared cutover / health checks (registry collisions, automation + structured config entity_id refs, Python magic-idx warnings). Used by Admin Debug and the one-off CLI gate.
* `state_manager.py`: The ultra-fast core engine driving the unidirectional event execution loop. It acts as a pure memory router, delegating payload processing to the Strategy Pattern registry. **B10J:** INFO `Event Received […]` uses catalog display name for system/user catalog events (unknown UUID stays raw; internals unchanged). **G29:** boot repairs include-page devices that are already not included.
* `sse_hub.py`: Event-driven SSE fan-out — domain deltas on queue drain + immediate connect **ping** + **5 s** quiet ping (**B10H** / **C23**). On subscribe, **seeds** current domain snapshots (**C38**) so Admin GPIO/SHT11 LIVE/READY is not stuck if one-shot bus-health was missed. `SseClient` is `@dataclass(eq=False)` (hashable in the client `set`). Also pushes `c18_commit` per-idx apply/revert frames (**C18**).
* `command_commit.py`: **C18** ✅ — drain snapshot holds Explorer Control sibling idxs at the pre-command value until outbound **request** success or **0.5 s**, then reveal RAM. Fail before that: do not reveal. Fail after: snap RAM + UI back, error bell, app-log ERROR. Integrations must not await I/O on the event-worker drain (`create_task`).

**core/event_handlers/** (Strategy Pattern Routers)
* `registry.py`: The central dictionary mapping linking string EventTypes to their asynchronous handler functions.
* `integration_handlers.py`: Manages network toggles, including permissive interlocks that reject commands if hardware is offline.
* `hardware_handlers.py`: Processes GPIO, SHT11, and physical bus health state mutations.
* `telemetry_handlers.py`: Handles high-frequency data streams, rolling power buffers, weather synchronization, and NVM buffer flushing loops.
* `timer_handlers.py`: Routes scheduled structural events, expiration boundaries, and time-series automation drops.
* `hub_handlers.py`: Handles generic device state mutations and advanced Hue color payload dictionaries. **Doors:** `handle_door_changed` updates `devices[idx]` and reconciles `state.doors.*_since_unix` on every `DOOR_CHANGED` (seed missing same-mode stamp; clear opposite).
* `sauna_handlers.py`: Dedicated routers for sauna heating activation, setpoints, and element modulation tracking. **C45:** on `SAUNA_ON` freezes PID `session_setpoint_bias` from outside schedule (cleared on `SAUNA_OFF`).
* `system_handlers.py`: Oversees boot lifecycles, configuration hot-reloads, and UI alert routing. **G29:** full `CONFIG_RELOAD` repairs include-page devices that are already not included.

**frontend/** (Dumb Asset Interfaces)
* `app.js`: Master Alpine.js reactive interface store managing SSE channel bindings, connection watchdogs, dynamic client-side uptimes, local UI layout persistence, and JWT role routing. **C47:** Admin **PC WOL** modal (`openPcWolModal` / ping / send); ping RTT row; live-PC WOL skip copy. **C47b:** modal-open validity watch, shared 15 s wait, unread/rail-off/MAC red lines. PC WOL monitors rail uses the Explorer Control switch (`togglePcWolMonitorsRail`). Phone layout (`admin.html`): hide Lab Mode card; WOL label and value on one line, value not right-aligned; detector `width < 768` or landscape `height ≤ 500`; no `html`/`body`/`main` overflow clip; phone layout hides closed `dialog.modal` (`display: none`, no backdrop filter); PC WOL modal width uses `%`, not `100vw`. **S1:** `saunaDoorClosedTooLong()` for WISC/kiosk start gate (`doors.sauna_closed_since_unix` vs `sauna.door_closed_max_mins`). **Admin Site info:** door rows via `formatDoorAdminRow` / ticker; SSE domain **`doors`**. **Admin Sauna/IR:** `formatRthInsulation()` renders **Rth** as `0.00 °C/kW` (stored °C/W ×1000). Session runtime display **HH:MM:SS**. **C27:** `sunriseDisplayText` / `sunsetDisplayText` (local HH:MM + relative) for Admin General Diagnostics and Explorer ℹ popover. **C38 / C25:** `owmLastPollDisplayText` + `gpioOutputArmStatusText` updated on the same 1 Hz ticker (not Alpine getters that skip `Date.now()`). **Admin:** `chronologicalTimeline` + `formatPlannedTimelineLabel()` — **`Scene: {name}`** rows (G15 ship). **C37 ✅:** Page Lifecycle resume (`visibilitychange` / `resume` / bfcache `pageshow`) force-closes zombie EventSource and reconnects; snapshot fetch abort timeout 20 s; offline overlay must not use `x-cloak` (OnePlus 12 smoke **2026-09-09**). **C44:** single-flight `_scheduleSseConnectRetry` (3 s) after snapshot fail, SSE `onerror`, watchdog, or unexpected connect reject — open tab keeps retrying until backend answers (no hard-reload dead-end on Waiting for snapshot); 401/403 → login, no retry loop. **B10L:** `offlineStatusLine` milestones under NOT CONNECTED. **C20:** Clear All = `dismissBellAlert` on every visible bell row. **C21:** Explorer `auto_off_countdown` only when device `isOn`.
* `wanos-shell.js`: Shared offline overlay, app nav, light modal, Admin bell. **B10L:** default offline copy **Re-connecting to WanOS...** + milestone; Timers/Hidden keep `Loading…`. **C20:** Clear All when `bellAlerts.length > 0`. **B10M:** Save Hue preset not blocked by matching active chip colour.
* `include-uncheck.js`: **G29** checkbox-click guard for `/homewizardconfig.html`, `/shellyconfig.html`, and `/zwaveconfig.html`. Calls `POST /api/include/uncheck-preview`. If this script is missing, the include pages allow the uncheck with no block or History modal.
* `dashboard.html`: The Device Explorer panel. Implements search query matrices, type exclusions, and cascading alphanumeric sorting algorithms. (**Shipped UI:** `deviceexplorer.html` — Control + History modes.)
* Explorer History (**C10** / **C12 ✅** / **C19**): omits `type === "scene"` catalog-event rows from the History list; actuator charts use binary ON/OFF (day) + **duration ON** month/year; **Hue + audio** month/year duration ON (no events/min/max); blinds Level min/max + Events; motion hits; duration / utility / host Y-axis **at most 8** tick labels (month±10 / year±1 h for duration); day climate frost when temp &lt; dew; dew off month/year; Planned Automations drops past/done timers (no stale `imminent`). Open detail auto-refreshes every **60s** (tab visible): soft `setOption` `{ notMerge: false, replaceMerge: ['series', 'dataZoom'] }` (+ `yAxis` for duration charts); rebind ECharts if Alpine replaced the DOM node; hard open/switch unchanged.
* Alert UI dismiss log (**C8** / **C12**): `Alert dismissed (banner|bell): level=… produced_at=YYYY-MM-DD HH:MM:SS "…"` (same stamp shape as loguru line time).
* Z-Wave config search (**C12**): multi-term AND + `-term` exclude on name / path / idx (same as Explorer).
* Explorer blinds ui-lock (**C12**): proportional to travel Δ% × `blinds.travel_times` / `default_travel_time_secs` × 1.10 (mirrors hub debounce); travel config on `system.blinds_*`.
* Manage Presets **Hidden** row (**C12**): admin-only (chip + modal).
* `index.html`: Primary operational web interface layout structured around side-by-side grids, 4-column responsive admin panels, and physical action safety interceptors.

**hardware/** (Local Peripherals)
* `actuators.py`: GPIO outputs — safety contactor arming; sauna U/V/W **software PWM** at `config.sauna.pwm_freq` (default **0.5 Hz** so 1% MOD = one full 50 Hz sinus for ZC SSRs); IR **`lgpio.tx_pwm`** with stepped duty/freq (see [sauna-ir.md](sauna-ir.md) §1.1a).
* `sensors.py`: Production worker loop handling physical SHT11 bus scanning and consecutive hardware timeout counters. **C46:** after two failed reads, a critical banner+bell line (`idx` + name, timestamp, **×N** on further failed polls). A good read keeps those lines and closes the episode; the next failure is a new line. Restart clears them.
* `simulator.py`: Lab Mode thermodynamics loop executing 2-second physics iterations, water accretion ticks, and cyclic day/night weather trends.

**logic/** (Pure Business Rules & Background Services)
* `alert_manager.py`: Centralized UI notification engine (timestamping, dedup, severity). Levels: `critical` (red banner + bell), `error` / `warning` / `success` / `info` (bell only). Integration **connection transitions** (health telemetry up/down) use `error`/`success` + `wanos.log` ERROR/INFO — not the banner. **G14:** optional alert fields `integration` + `kind` (`integration_disabled` / `integration_enabled`); auto-kill disables use `ERROR:` (bell-only) and tag `kind=integration_disabled` so Admin bell can show a live green **READY, DISABLED** chip when transport is healthy again. Admin integration rows use status **OFFLINE** / **READY, DISABLED** / **LIVE** (no verb badges). Post-fault re-enable is **manual**; automatic enable only at boot (**G8** / Z-Wave early boot-arm &lt;120s).
* `automation_rules.py`: Dynamically evaluates declarative YAML rules.
* `auxiliary_controller.py`: Computes dynamic thermal color gradients (Blue -> Red) for sauna Hue simulation. LCD screen1 text is composed in `logic/lcd_screen1.py` (MQTT + WISC mirror).
* `lcd_screen1.py`: Shared 16×2 WISC-compatible composer for sauna LCD screen1 (`wanos/lcd/screen1` + `sauna.lcd_line1/2`). **L4 / C38:** pre-arm remaining = duration seconds (not unix); mm:ss only when remaining &lt; 15 min; door-closed duration right-aligned on line2 when closed; door **open** = `plz close sdoor` with **no** duration.
* `environment_scheduler.py`: Daily shutters + morning/evening **lights** windows (clamped shutters vs raw sunset for evening-lights on). **G15:** twilight windows require sunset/sunrise on **today’s local calendar date**; stale `env_*` timers skipped on fire. Catalog / UI labels: Shutters open/close, Morning lights on/off, Evening lights on/off. Admin model + math: [`docs/env-schedule-and-system-events.md`](env-schedule-and-system-events.md). Code keys remain `BLINDS_*` / `MORNING_ON` / `SUNRISE` / `SUNSET` / `EVENING_OFF` until a later key rename.
* `health_monitor.py`: Detached async worker pinging physical TCP/USB sockets, executing auto-kill strike protocols on failed hardware, and natively polling Linux kernel telemetry (CPU, RAM, Disk, Load) via `psutil`. Connection up/down flags ride `SYSTEM_METRICS_UPDATED` (event log silenced); transition UI/log side-effects live in `telemetry_handlers`.
* `history_ids.py`: Shared virtual IDX constants (`20101` sauna calc, **event-UUID** synthetic history `900000+`, `HOST_HISTORY_IDXS` host/mains gauges incl. `22001` CPU temp, `22009` DB size helper; load 5m/15m **not** recorded) and helpers for event-history hashing / numeric state parsing.
* `history_manager.py`: Actuator / motion / **event-UUID** history (`device_history.db`) with retention tiers and insights tallies. **G29:** include-page untick + Save deletes that idx’s actuator event rows.
* `element_power_store.py`: Singleton `element_power_w` row in `sauna_sessions.db` — learned U/V/W/IR W @ 100% mod; `count_learns()` derives Admin learn counts from session audit columns.
* `power_analytics.py`: Sauna/IR session energy accounting (Real vs Calc), NVRAM leak restore (frozen while sauna vent ON), `element_power_w` EMA learning (sauna full-load = contiguous U/V/W ≥95% ≥30 s + Wh while in window; IR segmented plateau C34), session SQLite persistence; owns sauna session sample telemetry flush. Boot: `_init_sqlite()` before `load_row()` so a missing `sauna_sessions.db` does not crash on first-boot schema ALTER. **C38+:** MOD=0 Real W display gate + unexpected meter warning when leak-subtracted load &gt; 1 W (raw &gt; leak + 1 W).
* `sauna_session_telemetry.py`: In-session RAM sample buffer (climate / PID / MOD / hold / pause / 5 s heartbeat) flushed to `sauna_session_samples` + `sessionlog/*.csv` on sauna terminate (see [sauna-ir.md](sauna-ir.md) §5.1a). Sample rows include applied `setpoint_bias`; `kp`/`ki`/`kd`/`fireorder` are session constants on `sauna_sessions` (CSV comment line).
* `sauna_controller.py`: Wear-leveling (fire order frozen at `SAUNA_ON`), probe math, PID compute with **C45** session-frozen setpoint bias from outside (linear 19→−1 … 0→+1; missing→0; autohold+nohold), anti-windup, and PID term diagnostics for session telemetry.
* `sensor_history_manager.py`: Utility / climate / host time-series history (`sensor_history.db`) with hi-res, hourly, and daily rollups. **G29:** include-page untick + Save deletes that idx’s sensor History rows.
* `timers.py`: An absolute timestamp scheduler running asynchronous sleepers that fire expiration events back to the primary central queue.

**integrations/** (Network Hub Gateways)
* `open_weather.py`: OWM loop — climate (temp/humidity) on `weather.poll_interval_mins` (**10** after **G3**; takes effect on cold boot); sunrise/sunset once daily at/after `sun_refresh_hour`:`sun_refresh_minute` (default **≥ 03:30**; plus boot/enable — not at midnight). Climate no longer emits sun events. **C25:** each climate poll also computes **dew likelihood %**, stores `dew%` samples, and broadcasts **`OWM_CLIMATE_SNAPSHOT`** (clouds/wind/weather/score/last poll) for Admin Outside weather; Event Received = DEBUG. Tripwires off on HTTP failure.
* `onkyo.py`: Persistent asynchronous bridge maintaining zero-latency TCP sockets with Onkyo/Pioneer AV receivers, handling legacy hardware protocol variations.
* `rfxcom.py`: Direct asyncio serial protocol driving the 433MHz antenna transceiver, utilizing custom packet generation blocks to protect against library crashes.
* `sonos.py`: Asynchronous network integration tracking UPnP/HTTP topologies for Sonos speakers.
* `zwave.py`: MQTT bridge to Z-Wave JS UI for mesh switch/sensor/power telemetry and command routing.
* `hue.py`: Local Philips Hue Bridge API v2 SSE/HTTP client.
* `epson.py`: TCP control for Epson projectors.
* `lg.py`: LG webOS TV (**G16** ✅; **G20** OFF latch) — WOL + SSAP power poll + commanded-OFF latch (poll ON suppressed while SSAP stays open after WanOS OFF) + fixed app catalog launch. Product: [`docs/integration_lg.md`](integration_lg.md).
* `homewizard.py` + `homewizard_map.py`: HomeWizard Energy (**G10** ✅; include UI **G17** ✅; sockets **G17b** ✅ 2026-12-17; health **G21** ✅; re-enable **G25**; uninclude **G29**) — v2 HTTPS poll (P1/kWh + token) and v1 HTTP `/api/v1/data` (Energy Socket, no token) → `810xx` via `config_homewizard.auto.yaml` (`api: v1|v2` per host). **G29:** untick + Save drops idx and friendly name. Dynamic History meta. Product: [`docs/integration_homewizard.md`](integration_homewizard.md). Scout: `helpers/homewizard_discovery.py`.
* `shelly.py`: Shelly Gen2+ (**G27** ✅ 2026-12-16; uninclude **G29**) — local RPC, inbound `ws://<ip>/rpc`, 60 s `Shelly.GetStatus`. Include page `/shellyconfig.html` writes `config_shelly.auto.yaml` (MirrorExclude + StatsRepoPull). Idx **83000–83999**, one per selected signal. **G29:** untick + Save drops idx and friendly name. Energy stored Wh, UI kWh. Poll-staleness health. HTTP 401 takes that host offline. Product: [`docs/integration_shelly.md`](integration_shelly.md).
* `waterlink.py` / `waterlink_client.py`: Water-Link portal meter (**G24** ✅; re-enable **G25**) — poll every `poll_interval_hours` → idx **82001** fluid; health = **2 consecutive** poll fails; Admin enable stays clickable after auto-kill. **OFFLINE** + switch off shows a tooltip that the portal has not been rechecked. Explorer/History display **m³**. Scout **G23** ✅ (`helpers/waterlink_scout.py`). Product: [`docs/integration_waterlink.md`](integration_waterlink.md).
* Power dashboard bridge (**W2** Done 2026-11-06; **G28** catalog + window samples for Homepower **W4**): `core/bridge_api_key.py` + `core/bridge_sensors.py` + `core/bridge_power.py`; `GET/POST /api/bridge/*` (machine Bearer key, role `bridge`; sensors include `updated_unix`; `/api/bridge/power-meters` + `/samples`); Admin Site info Generate. Product: [`docs/integration_power_bridge.md`](integration_power_bridge.md).

---

## 2. MQTT Topic Architecture
WanOS uses a single MQTT client bound to the local `localhost` Mosquitto broker for UI heartbeats, console logs, metrics, and sauna telemetry.

Summary Outgoing topics:

`wanos/system`                   Boot variables upon startup & heartbeat
`wanos`                          Sauna baseline snapshot upon start, then deltas
`wanos/metrics/pulses`           Cold & hot water: liters & energy: 0.1 kWh
`wanos/lcd/screen1`              Sauna 16×2 LCD lines `{line1,line2}` (LCD Pi + WISC mirror)
`wanos/lcd/screen2`              Control-kast 16×2 LCD lines `{line1,line2}`
`wanos/console/status`           Standard operational engine execution logs
`wanos/console/debug`            High-frequency developmental logging chatter
A dedicated `mqtt_publisher.py`  layer owns all topic routing logic.

WanOS operates on an Event-Driven Delta Architecture. Topic paths are completely separated by structural purpose:

### TOPIC: `wanos/system`
* **Cadence:** Dispatched once on initial startup handshake, and continuously every 60 seconds as a connection heartbeat.
* **Rules:** Injects system parameters and handles live status tracking.
* **Payload Examples:**
  * Process Startup: `{"app_boot_unix": 1782200000, "os_boot_unix": 1782100000, "ip_address": "10.32.251.30"}`
  * Heartbeat Metronome: `{"wanos_mqtt_connected": true}`

### TOPIC: `wanos` (Core Sauna Telemetry)
* **Cadence:** Sends a full baseline definition map when the sauna activates, then fires partial dictionaries (deltas) *only* if values change during execution.
* **Rules:** Isolates heater PID loops and element priority tracking. Ancillary fans or room sensors are strictly excluded.
* **Payload Examples:**
  * Baseline Activation: `{"active": true, "setpoint_temp": 80.0, "modulation_pwm": 0, "phases_pwm": {"U": 0, "V": 0, "W": 0}, "fireorder": "UVW"}`
  * Delta Power Shift: `{"modulation_pwm": 75, "phases_pwm": {"U": 25, "V": 100, "W": 100}}`

### TOPIC: `wanos/metrics/pulses`
* **Cadence:** Suppresses transmission, accumulating counts in memory until absolute whole number increments are crossed.
* **Rules:** Throttles high-frequency pulse meters. Emits updates on a 1 Liter boundary for liquids and a 0.1 kWh step boundary for grid monitors.
* **Payload Examples:**
  * Water Aggregator: `{"total_cold_liters": 154}`
  * Power Grid Step: `{"total_kwh": 12.3}`

### TOPIC: `wanos/console/status` & `wanos/console/debug`
* **Cadence:** Dispatched on demand whenever system modules execute actions or log telemetry diagnostics.
* **Rules:** Standard logs go to `status`; development chatter and duplicate drops are routed to `debug`.
* **Payload Example:**
  ```json
  {
    "timestamp": "2026-06-23 10:45:12",
    "level": "SUCCESS",
    "message": "[Z-Wave] Bridge started. Subscribed to zwave/#."
  }
  ```

---

## 3. Web REST Endpoints & Stream Channels

The backend engine exposes a lightweight HTTP REST and SSE data pipeline layer on port `8000`:

* **`GET /`** | Serves static UI views with aggressive no-cache response headers to bypass browser caching. Redirects to `/login.html` via middleware.
* **`POST /api/auth/login`** | Authenticates PINs/Tokens, implements strike-based IP bans, and issues signed JWT payload objects.
* **`POST /api/auth/logout`** | Nullifies the backend session route (Client is responsible for wiping `localStorage` tab memory).
* **`GET /api/admin/pc-wol`** | Admin. **C47:** PC WOL modal bootstrap — `host` / `mac` / `iface` / `off_watts` from `config.yaml` `pc_wol:`, plus readable `ip -s neigh` lines for that host on `pc_wol.iface` only. Filtered `ip ... dev` output may omit the `dev` token; the modal still shows the configured iface. Configured requires host + MAC + iface.
* **`POST /api/admin/pc-wol/ping`** | Admin. **C47:** 2 ICMP echoes, 1 s timeout each; last reply RTT (`ping_ms` / `ping_ms_display`); then neighbour MAC vs config MAC. PC rail `zwave.pc` must be ON. Mismatch returns the locked error copy. Modal watts read `devices[]` live W (**B33** immediate W; leftover `45.2 W` strings still parse). When the PC is deemed live, the modal shows `no WOL packet is to be sent, PC is live`. After **WOL sent**, the modal waits **15 s**, then runs the same ping check. **C47b:** modal-open not-valid state uses the same 15 s wait and ping check.
* **`POST /api/admin/pc-wol/send`** | Admin. **C47:** 3 `wakeonlan` magic packets to the Pi LAN subnet broadcast, bound to the Pi LAN address. Refused when the PC rail is not ON or the neighbour MAC mismatches.

### Admin PC WOL (C47 / C47b)

Admin **General Diagnostics** **PC WOL** opens a modal. Config is `config.yaml` `pc_wol`: `host`, `mac`, `iface`, `off_watts` (default 10). IP and MAC are display-only. No JS/Python site literals.

On open the modal shows live PC rail `zwave.pc`, PC W `sensor.power.pc_power`, monitors rail `zwave.pc_monitors`, and monitors W `sensor.power.pc_monitors_power`. Monitors rail is the Device Explorer Control switch: status `DEAD` / `SYNC...` / `ON` / `OFF` (or `OFFLINE` when the rail is not readable) plus `toggle-warning`. The switch uses the same `injectLabHubStateChange` path as Explorer. It is disabled while syncing, dead, offline, or `command_readonly`. **B33:** live W is immediate. The parser still accepts a leftover string such as `45.2 W`. History keeps the 10-sample average.

Ping and WOL run only when the PC rail is **ON**. OFF / OFFLINE / SYNCING refuse both (`PC rail is off. Ping and WOL refused.`). If rail is ON and config is valid, open auto-runs the ping check.

**C47b:** while the modal stays open, a not-valid ping/watt state arms one shared **15 s** wait (`Waiting 15 s, then ping.`), then the same ping check. Open still runs the C47 auto-ping first. After that open ping, every PC rail change while the rail is still ON arms the same wait. Valid is only `PC is reachable.` with PC W at/above `off_watts`, or not reachable with low-W / `--`. Missing ping, missing ping reply, and ping error are not valid. After a delayed ping: valid stops; not valid re-arms. Recross of the low-W edge during a transition wait restarts 15 s. The post-WOL 15 s wait does not restart. **Ping now** stays enabled during a transition wait and cancels it; **Send WOL now** is disabled. Post-WOL wait still disables **Ping now**. Modal close, or rail OFF / OFFLINE / SYNCING, cancels the timer, clears ping results, and keeps errors. MAC mismatch uses the same clear list, keeps the MAC error, and does not re-arm. Unread devices show one red line `Not readable: PC rail, PC power, Monitors rail, Monitors power.` listing only the unread ones, in that order. Power unread is `--` / unparseable / `DEAD`. Rail unread is OFFLINE / SYNCING. Rail OFF `0.0 W` is readable. Rail-off, not-readable, and MAC errors are separate red lines. Monitor unread does not change the ping path. C47b watches live `pc_power`, which **B33** stores as immediate W. Watch is PC power and PC rail only.

Ping check: **2** ICMP echoes, **1 s** timeout each; reachable if at least one reply; show last reply RTT. Then read `ip -s neigh` for the config IP on `pc_wol.iface` only. If a neighbour MAC is present and differs from config: error, not deemed ON, refuse WOL. Ping OK copy: `IP answered, but MAC is not the configured PC`. Ping fail copy: `Neighbour MAC is not the configured PC`. If no neighbour MAC, skip compare; ping result stands.

Deemed ON: last ICMP succeeded and neighbour MAC matches, or no MAC to compare. Low watts do **not** override a good ping. Deemed OFF: last ICMP failed, or ping not yet run and PC W `< off_watts`. Missing watts count as low-W. Low-W warning: `PC power is low. The PC is probably off.` **Ping now** stays if the rail is ON.

Neighbour block is info only. Hide kernel `ref` / `probes`. Example shape:

```text
LAN neighbour
IP: <host>
Interface: <iface>
MAC: <lladdr> (matches config)
State: REACHABLE (confirmed just now)
Last used: …
Last confirmed: …
Last updated: …
```

No row: `LAN neighbour: none`. MAC differs: `(does NOT match config)`.

**Send WOL now** shows only when deemed OFF, no MAC mismatch, rail ON, config MAC parses. Send **3** magic packets to the Pi LAN subnet broadcast. After send: `WOL sent`, wait **15 s** (`Waiting 15 s, then ping.`), same ping check. Fail: `PC is still not reachable. Ping now to retry.` **C47b:** if that ping leaves the state not valid, the modal re-arms the 15 s wait. Live PC: `PC is reachable.` plus RTT, and `no WOL packet is to be sent, PC is live`. Ports 135/139/445 are out of v1.

Phone Admin layout when width &lt; 768, or landscape and height ≤ 500: hide the whole Lab Mode card; PC WOL label and value on one line, value not right-aligned; modal width uses `%`, not `100vw`; do not clip overflow on `html`/`body`/`main`; closed `dialog.modal` is `display: none` with no backdrop filter.

* **`GET /api/state`** | Full read-only system snapshot for Alpine bootstrap. **B10H:** returns cached `model_dump` refreshed on state-queue drain (and warmed at boot); handlers use `asyncio.to_thread` so the event loop stays free. **C18:** cached `devices` holds uncommitted outbound idxs at the pre-command value until success or 0.5 s (`hold_pending_on_snapshot` on the copy — live RAM is already new).
* **`GET /api/state/sse`** | Persistent HTTP stream pushing partial domain JSON frames (`system`, `sensors`, `sauna`, `ir`, `metrics`, `hardware`, `devices`, `device_metadata`) on queue drain via event-driven hub (`core/sse_hub.py`). **C23:** `SseClient` is `@dataclass(eq=False)` (identity-hashable in the client `set`). Immediate `domain: ping` on connect; **C38:** then **seed** of current domain snapshots; another ping when quiet for **5 s**. **C18:** also emits `domain: c18_commit` with `{idx: value}` to apply/revert Control rows (Explorer bypasses `uiLocks` for this domain). Hosted as pure ASGI (JWT/RBAC + static no-cache); no `Connection: keep-alive` (HTTP/2). **B10H:** `wanosApp` reconnect skips full REST snapshot when last snapshot is &lt;30 s old; does not flash NOT CONNECTED while snapshot is &lt;60 s old. **B10L:** shared offline overlay copy **Re-connecting to WanOS...** + milestone line; Timers/Hidden-devices keep `Loading…`. **C37 ✅:** client force-reconnects on Android/PWA warm resume (do not trust zombie `EventSource.OPEN`); shared offline overlay has **no** `x-cloak` so NOT CONNECTED is visible before Alpine binds (OnePlus 12 smoke **2026-09-09**). **C44:** after failed `GET /api/state` (or SSE drop / 10 s watchdog), Explorer/`app.js` schedules a single-flight 3 s reconnect and keeps trying until the backend is up — open Chrome tab must self-heal without hard reload (incl. backend reboot); auth failure redirects to login without retry spam.
* **`POST /api/event`** | Universal application entry point. Accepts standard `type` and `payload` properties to inject commands onto the async bus. Protects admin-only payloads via RBAC token inspection.
* **`GET /api/debug/entity-registry-check`** | Admin-only. Runs `run_entity_cutover_checks` (plus live `device_metadata`) and returns JSON including annotated `report_text` for the Admin Debug modal. Blocky also calls this after automation Save/Delete and shows GREEN/RED in-page. **B19:** flags leftover `trigger`+`cases` rows (`re-author on If/Do branches`). **B4/H4 ✅:** zero legacy OR-list expected — GREEN after cutover.
* **`POST /api/include/uncheck-preview`** | Admin. **G29** checkbox-click preview for HomeWizard / Shelly / Z-Wave include pages. Body `{idx, name}`. Returns block text (automation rules, `hardware_links.power_meters`, G28 Homepower pull) or History oldest timestamp. Does not uncheck. Save on those pages does the remove.
* **`GET/PUT /api/soft-hide`** | Admin. Full-list replace of `deviceexplorer_hide` (`entity_ids`) and D3 `device_switch_readonly` (`readonly_entity_ids`) in `automations.auto.yaml`. PUT dispatches `CONFIG_RELOAD_REQUESTED`. Hard-deny `switch.safety.safety_wisc_5v` rejected. Read-only eids must be WanOS-switchable (`switch`/`light`). When RO: outbound `HUB_STATE_CHANGED` is dropped (Explorer, automations, auto-off, timed Set) with no log; Explorer toggle disabled (`title` = `Read Only`); telemetry stays. Admin UI: `hiddendevices.html` (Hide + RO columns).
* **`GET/PUT /api/auto-off-timer`** | Admin. Full-replace of `auto_off_devices` + **`device_product_types`** in `automations.auto.yaml`. PUT validates eligibility / orphans / minutes 1–720; dispatches scoped reload (`auto_off` + metadata). Admin UI: `lightingautooff.html` (nav label **Timers & types**).
* **`GET/POST/PUT/DELETE /api/automations`** | Admin CRUD. **Persists B19 branches** (`branches: [{ when: if\|else_if, conditions, actions \| then }]`, `name`…`id` last; **bare `when: else` rejected** — Else-if only). **B22 ✅:** branch **`actions` xor `then:`** — top **If/Then** wraps nested **If/Do/Else-if/Do** (`then: { branches, leading_actions?, trailing_actions? }`); optional **leading/trailing Sets** before/after inner chain; inner device Compares = **level/time only** (no `is: ANY`, no wake device, no event Compare); **`MAX_NEST_DEPTH = 3`** for `then` + Logic groups. Legacy `trigger`+`cases` **hard-rejected** on write. **B4/H4 ✅:** `conditions` may nest Logic groups `{ op: and\|or\|not, children: [...] }` alongside leaf Compares; top-level branch list = implicit AND. **B14 part 1 ✅ (Pi smoke 2026-09-09):** optional rule **`cooldown`** (`HH:MM:SS`, 1 min…4 h; arm INFO, skip-while-cooling DEBUG/X-RAY); Compare leaf **`for`** (sustained-for / level hold, not edge-cross; incompatible with `is: ANY`); Set action **`timing: for|after`** + **`duration`** + **`end:`** (for = start now + explicit end Set, default OFF; switches/audio end fixed OFF; Hue end OFF | `color_mode: revert` | set color; after = H2 delayed start); same-device timed Set **replaces**; timers **RAM-only** (drop on restart). Engine defers automation **OFF** on `zwave.vent.badk_1e` while hub lock idx **90001** is active (re-eval on `BATH1_VENT_LOCK_EXPIRED`). **B25 / B14b (Library complexity):** GET attaches derived **`complexity_score`** (int) + **`complexity_tier`** (`S`≤6 / `M` 7–14 / `C`≥15) per rule — formula `leaf_compares + 2*top_level_branches + logic_nest_depth_max + then_nest_depth_max + action_count`; **not** written to YAML. Automations Library: tier badge, sort cycle kind→name→complexity, tier S/M/C filter (rules only). Blockly: Set **immediately/for/after**, Compare **sustained duration**, editor **Rule cooldown** (`<not configured>` overlay when empty). Cache `blocky.js?v=58`. Blockly toolbox: **Control · Logic (and/or) · Conditions · Actions** (no Time drawer / no NOT / no bare Else). Device defaults: Hidden OFF → `zwave.buro_licht` ON; Hidden ON → `sensor.door.sauna_deur` opens / `zwave.vent.sauna` ON. System event pickers omit telemetry UUIDs in `NON_PICKABLE_SYSTEM_UUIDS` (Hub/Door/Temp/… — use device Compares or schedule SEs). GET returns branch rows (**SR `name` normalized to companion SE catalog**). **B10H:** GET does **one** YAML round-trip (bind uses in-memory events map — no N+1). Each write dispatches `CONFIG_RELOAD_REQUESTED`. Event Compare / fire-actions store **event UUID** (see `docs/todo/phaseB-blocky.md` § B10B / § B19 / § Ship B4). Pre-B10B schedule families (`SCHEDULE_WINDOW_EDGES`) removed on that cutover. **B10F:** successful CRUD also writes `INFO` lines to `wanos.log` with **quoted** names (`user rule "…" changed`, etc.). System-rule titles always bind to the SE catalog on POST/PUT; boot merge rewrites drifted YAML free-text. **B9C / B19:** Blockly authors `device_state` conditions with `attribute: position` (shutters; UI open %, YAML closed %, inequalities flipped) or `attribute: volume` (Sonos/Onkyo); dual `temp_hum` uses `attribute: temperature` \| `humidity`; motion Compare is wake-only (`is: ON`). Compare labels: **turns/crosses/changes state** on the branch **wake** row; **is / is above** on gate rows and inside **`then:`** (no **changes state** in UI there). **G5 ✅:** operator UE/UR **`Cinema rolluik half`** on dashboard (`show_on_dashboard`) — if cinema open % **> 50** → set **50%** open (detail → [`phaseG-integrations.md`](todo/phaseG-integrations.md) § G5). **B33 ✅:** power Compare (with and without `for:`) uses live immediate W from `devices[]`.
* **`GET /api/events`** | Admin. Read-only list of `events:` catalog rows. **B10H:** no per-request seed merge (seeds merged at boot via `load_config`).
* **`GET /api/automations/fire-status`** | Admin. Today's fire status for the six env-schedule system events + Sauna OFF / IR OFF (`will_fire` / `has_fired` / `doesnt_fire_today` / `not_armed`). Local Pi clock; used by Automations SR editor (**B10F** ✅). **B10H:** cold Automations load fetches this **after** library TTI (deferred). Deadline for Sauna/IR OFF = `session_end_time` when armed (no absolute-cutoff clamp — **B18**).
* **`GET/POST /api/hue-presets`**, **`PUT/DELETE /api/hue-presets/{key}`** | Admin. **B9A** + **B10G Part D** ✅ — CRUD for `hue.presets` in `config_hue_presets.auto.yaml` (text keys; rename = display `name` only; unique display names). Delete **409** when automations still reference `preset: <key>` (usages listed). Create never overwrites an existing key. **B10M:** same bri/xy as an existing preset allowed (new unique display name). Hot-reload: **`hue_presets` scope only** — sync `system.hue_presets` + in-memory `config.hue.presets`; **no** full bridge recycle (**G6** Admin modal still open for other scopes).

---

## 4. Inbound API Event Reference (`POST /api/event`)

To communicate with the system, payloads must align with the exact structural data keys expected by the internal controllers:

### 🧖‍♂️ Wellness & Sauna Controls
* **Sauna Power Execution:**
  ```json
  { "type": "SAUNA_ON", "payload": {} }
  ```
* **Setpoint Manipulation:**
  ```json
  { "type": "SAUNA_SETPOINT_CHANGED", "payload": { "target": 82.5 } }
  ```
* **Session Clock Adjustment:**
  ```json
  { "type": "SAUNA_TIMER_ADJUSTED", "payload": { "minutes": 10 } }
  ```
  ```json
  { "type": "IR_TIMER_ADJUSTED", "payload": { "minutes": 1 } }
  ```
* **IR Array Control with Snapping Frequency:**
  ```json
  { "type": "IR_MODULATION_UPDATED", "payload": { "pwm": 75, "freq": 25 } }
  ```

### 🔌 Physical Peripheral & Sensor Intercepts
* All physical hardware devices, digital probes, switches, relays, and cumulative fluid/power meters are addressed using their unique, raw integer **`idx`** derived from the dashboard hardware map.
* **System Telemetry / Virtual Sensors (IDXs 22001-22009):**
  * Internally reserved block for host machine health. Soft-hidden via `deviceexplorer_hide` in `automations.auto.yaml`.
  * **History allowlist** (`HOST_HISTORY_IDXS`): `22001` CPU temp (°C), `22002`–`22006`, `22009` DB size, plus mains `71046`. **Live only (no series):** `22007` / `22008` load 5m / 15m (**C22**).
  * `22009` = WanOS DB size (MiB): sum of `sensor_history.db`, `device_history.db`, `sauna_sessions.db` plus `-wal`/`-shm` sidecars.
  * E.g., `{ "type": "HUB_STATE_CHANGED", "payload": { "idx": 22001, "state": "70 °C", "origin": "system" } }`
  * E.g., `{ "type": "HUB_STATE_CHANGED", "payload": { "idx": 22002, "state": "20.0 %", "origin": "system" } }`
  * E.g., `{ "type": "HUB_STATE_CHANGED", "payload": { "idx": 22009, "state": "12.4 MB", "origin": "system" } }`
* **Temperature Update:**
  ```json
  { "type": "TEMP_UPDATED", "payload": { "idx": 20001, "value": 24.5 } }
  ```
* **Humidity Update:**
  ```json
  { "type": "HUMIDITY_UPDATED", "payload": { "idx": 20004, "value": 68 } }
  ```
* **Magnetic Door Interlock Change:**
  ```json
  { "type": "DOOR_CHANGED", "payload": { "idx": 10001, "is_open": true } }
  ```
* **Electrical Load Wattage Reading:**
  ```json
  { "type": "POWER_UPDATED", "payload": { "idx": 9, "value": 185.2 } }
  ```
* **Water Meter Analog Pulse Injection (Translates pulses directly to liters via internal math):**
  ```json
  { "type": "WATER_PULSE", "payload": { "idx": 11002, "count": 396, "lab_override": true } }
  ```
* **Cumulative Grid Pulse Injection (1 Pulse = 1 Wh):**
  ```json
  { "type": "KWH_PULSE", "payload": { "idx": 11001 } }
  ```
* **Universal Hardware State Control:**
  ```json
  { "type": "HUB_STATE_CHANGED", "payload": { "idx": 141, "state": "ON" } }
  ```
* **Advanced Hue Color Control:**
  ```json
  { "type": "HUB_STATE_CHANGED", "payload": { "idx": 51005, "state": "ON", "bri": 254, "xy": [0.6915, 0.3083], "force": true } }
  ```
* **Sun cycle / env schedule refresh** (daily ≥ `sun_refresh_hour`:`sun_refresh_minute`, default **03:30**, and on OWM enable/boot — not on climate polls, not at midnight). Bus type **`SUNRISE_SUNSET_UPDATE`** (legacy alias `EXTERNAL_WEATHER_UPDATED` still accepted by the handler until emitters soak; same catalog UUID; display **Sunrise/sunset update**). Schedule windows: [`docs/env-schedule-and-system-events.md`](env-schedule-and-system-events.md).
  ```json
  { "type": "SUNRISE_SUNSET_UPDATE", "payload": { "sunrise": 1782201000, "sunset": 1782256000 } }
  ```

### ⚙️ System Administration Actions
* **Force Maintenance Sweep:**
  ```json
  { "type": "SYSTEM_SWEEP_REQUESTED", "payload": {} }
  ```
* **Trigger Live Configuration Hot-Reload:**
  ```json
  { "type": "CONFIG_RELOAD_REQUESTED", "payload": {} }
  ```
* **General Automation Loop Kill Switch:**
  ```json
  { "type": "AUTOMATIONS_TOGGLED", "payload": { "enabled": false } }
  ```
```st
🟢 Validation Rule: If any outbound or inbound payload structure deviates from these exact parameter properties (e.g. using 'sensor_id' or 'device_id' strings instead of raw integer 'idx' markers), the validation schemas will fail and drop the frame to protect runtime loop operations.
```