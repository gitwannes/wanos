# --- file: docs/integration_shelly.md ---

# Shelly Gen2+ (G27)

Local RPC for Shelly Gen2 and Gen3 switches. The first devices in view are Plug M Gen3 (`switch:0` plus a meter). Gen1 is not scanned and not included. There is no Shelly Cloud, Matter, MQTT, or device password.

**G27** closed **2026-12-16** (include + reopen History dynamic-meta fix). mDNS still needs `avahi-utils` and a running `avahi-daemon` on the Pi (`avahi-browse` is not part of `avahi-daemon`). Phase 1 installs both. The subnet scan does not need Avahi.

Shelly-app-style History (energy **Wh bars**, power live-W insight tiles) is **not** shipped — WanOS keeps the P1 power pattern and the shared energy Watt-line template until a later triage.

## Config

UI-owned file `config_shelly.auto.yaml` (not `config.yaml`). The include page writes it on the live tree. It is **MirrorExclude** + **StatsRepoPull** in `helpers/wanos-sync.config.txt` (Pi wins into git; clone-to-live must not delete it).

| Piece | Rule |
|---|---|
| Key | Shelly device id (`Shelly.GetDeviceInfo` `id`) + switch id |
| Host | Last scan refreshes the IP. The id does not change |
| Signals | Optional, each with a friendly name: relay (`output`), power (`apower`, W), energy (`aenergy.total`, Wh), voltage, frequency, current, temperature (`tC`) |
| `ret_aenergy` | Not offered |
| Idx | One per signal, band **83000–83999**. **G29:** untick + Save drops the idx and friendly name. Re-tick gets the lowest free idx and a new `entity_id`. |
| `poll_secs` | Default **60**. Status reconcile interval |

Included relays are commandable by default. Mark read-only on **Hidden devices** (`device_switch_readonly`, **D3** Done) to ban WanOS outbound switch; telemetry and inbound button/app status still update. `SHELLY_METRIC` Event Received logs at DEBUG.

## Include page

`/shellyconfig.html` plus `/shelly.js`. Scan does not save. Save writes the YAML, then posts `CONFIG_RELOAD_REQUESTED` (full reload, no G6 scope). **G29:** checkbox click blocks automation use, `hardware_links.power_meters`, and included G28 W meters; History modal stages the uncheck; Save removes the signal from Explorer, including Hidden devices ON.

The banner, in order:

1. **Saving…**
2. **Saved. Config reloading…**
3. **Config reload OK**, or **Config reload failed**, or **Saved (reload status not confirmed — refresh if Explorer looks stale)** after 15 s

`GET /api/state` does not show the reload alert until the reload handler finishes. A full reload often passes that 15 s limit, so the third line is the usual one. The file is already written when line 2 appears.

The public WLW host does not proxy every WanOS path. `/shellyconfig.html`, `/shelly.js`, and `/include-uncheck.js` need their own `location =` in be90webserver `helpers/bootstrap/wlw.nginx.gw.inc`. `/api/` is already a prefix. Without the page locations the portal returns 404. Without `/include-uncheck.js` the page can load and skip the **G29** checkbox guard. Direct `app.wanos.be` does not.

## Transport

| Direction | How |
|---|---|
| Discovery | One-shot `avahi-browse -t -r -p _shelly._tcp`. Second button: sweep the Pi's own IPv4 subnets (wider than /24 is narrowed to the Pi's /24). Short timeout. Keep `gen >= 2` with at least one `switch:N` |
| Status | `GET /rpc/Shelly.GetStatus` every `poll_secs`, including while the Admin switch is off (no ingest, so the row can return to READY, DISABLED) |
| Button / app | Inbound `ws://<ip>/rpc` `NotifyStatus` / `NotifyFullStatus`. Applied with `origin: shelly`. No `Switch.Set` is sent back |
| Command | `POST /rpc/Switch.Set` `{"id":N,"on":true\|false}` only when the requested on/off differs from RAM. A rule with explicit `force: true` still sends. No automatic force |
| Auth | HTTP 401 marks that host offline immediately |

Library is **aiohttp** (live Pi stays Python 3.9 until Ops7). Logs are `[Shelly]`.

## Health

Poll staleness, not a 2 s socket probe. The integration is connected when **any** included host has a good status inside **3 × poll_secs**. One dead plug does not auto-kill the others. That host is offline after **3** missed reads. Enable is rejected when no included host is fresh. An empty map stays OFFLINE.

## Explorer and history

| Signal | `devices[]` | Entity id | History |
|---|---|---|---|
| Relay | `ON` / `OFF` | `switch.shelly.<slug>` | Actuator path (`HUB_STATE_CHANGED`). Not a sensor-history series |
| Power | watts | `sensor.power.shelly.<slug>` | Same History pattern as P1 / Z-Wave power: live W in the header; Today / Month / Year = integrated kWh; day/month/year charts = W (min/max on longer ranges). Live RAM is immediate W on each notify (**B33**); the History watt sample is the 10-sample average on the 60 s poll |
| Energy | Wh | `sensor.energy.shelly.<slug>` | kWh in the UI (`Wh / 1000`). History consumption is counter deltas. The value passed into `note_absolute_energy_kwh` is `Wh / 1000` because that function multiplies by 1000. Day W line appears only after enough Wh accrues for a derived sample (`kwh_step_wh`) |
| Voltage, frequency, current, temperature | native unit | `sensor.shelly.<slug>` | Gauge chart (`kind: host`), same series path as P1 V/A/Hz |

Kind and unit come from the Shelly map via sensor-history **dynamic meta**, not new `SENSOR_META` rows. `list_sensors`, ingest, **`get_summary`**, and **`get_series`** all resolve through `_series_meta` (static table + map). **G29:** untick + Save deletes that idx’s History rows and drops it from tracking. Re-tick starts a new idx, so the old series is not reused.

C18 applies to the selected relay only. Success is HTTP 200 and an RPC body with no error. Fail is non-2xx, RPC error, timeout, 401, unmapped, or disabled.

Blockly uses the existing `HUB_STATE_CHANGED` block. Relays are born `type: switch` (Timers & types / auto-off). Full config reload remaps. There is no G6 row.

## Admin

One enable row: OFFLINE / READY, DISABLED / LIVE. The checkbox stays disabled until health is true. System Commands → Shelly opens `/shellyconfig.html`.
