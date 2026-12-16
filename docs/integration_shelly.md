# --- file: docs/integration_shelly.md ---

# Shelly Gen2+ (G27)

Local RPC for Shelly Gen2 and Gen3 switches. The first devices in view are Plug M Gen3 (`switch:0` plus a meter). Gen1 is not scanned and not included. There is no Shelly Cloud, Matter, MQTT, or device password.

**G27** closed **2026-12-16**. mDNS still needs `avahi-utils` and a running `avahi-daemon` on the Pi (`avahi-browse` is not part of `avahi-daemon`). Phase 1 installs both. The subnet scan does not need Avahi.

## Config

UI-owned file `config_shelly.auto.yaml` (not `config.yaml`). The include page writes it on the live tree. It is **MirrorExclude** in `helpers/wanos-sync.config.txt`, so clone-to-live does not delete it. It is not pulled back into git.

| Piece | Rule |
|---|---|
| Key | Shelly device id (`Shelly.GetDeviceInfo` `id`) + switch id |
| Host | Last scan refreshes the IP. The id does not change |
| Signals | Optional, each with a friendly name: relay (`output`), power (`apower`, W), energy (`aenergy.total`, Wh), voltage, frequency, current, temperature (`tC`) |
| `ret_aenergy` | Not offered |
| Idx | One per signal, band **83000–83999**. Untick stops samples and keeps the idx. A new idx only when that signal has never been included |
| `poll_secs` | Default **60**. Status reconcile interval |

Included relays are commandable. The read-only page is **D3** (still open). Until that page exists, relays stay commandable.

## Include page

`/shellyconfig.html` plus `/shelly.js`. Scan does not save. Save writes the YAML, then posts `CONFIG_RELOAD_REQUESTED` (full reload, no G6 scope).

The banner, in order:

1. **Saving…**
2. **Saved. Config reloading…**
3. **Config reload OK**, or **Config reload failed**, or **Saved (reload status not confirmed — refresh if Explorer looks stale)** after 15 s

`GET /api/state` does not show the reload alert until the reload handler finishes. A full reload often passes that 15 s limit, so the third line is the usual one. The file is already written when line 2 appears.

The public WLW host does not proxy every WanOS path. `/shellyconfig.html` and `/shelly.js` need their own `location =` in be90webserver `helpers/bootstrap/wlw.nginx.gw.inc`. `/api/` is already a prefix. Without those two locations the portal returns 404. Direct `app.wanos.be` does not.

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
| Power | watts | `sensor.power.shelly.<slug>` | Watt chart. Summary tiles also integrate Wh, same as HomeWizard power. Live RAM updates on each notify; the watt sample is the 60 s poll |
| Energy | Wh | `sensor.energy.shelly.<slug>` | kWh in the UI (`Wh / 1000`). History consumption is counter deltas. The value passed into `note_absolute_energy_kwh` is `Wh / 1000` because that function multiplies by 1000 |
| Voltage, frequency, current, temperature | native unit | `sensor.shelly.<slug>` | Gauge chart (`kind: host`) |

Kind and unit come from the Shelly map, not new `SENSOR_META` rows. Untick drops the idx from tracking. SQLite rows stay. Tick again reuses the idx and seeds the counter so the gap is not written as one hour of consumption.

C18 applies to the selected relay only. Success is HTTP 200 and an RPC body with no error. Fail is non-2xx, RPC error, timeout, 401, unmapped, or disabled.

Blockly uses the existing `HUB_STATE_CHANGED` block. Relays are born `type: switch` (Timers & types / auto-off). Full config reload remaps. There is no G6 row.

## Admin

One enable row: OFFLINE / READY, DISABLED / LIVE. The checkbox stays disabled until health is true. System Commands → Shelly opens `/shellyconfig.html`.
