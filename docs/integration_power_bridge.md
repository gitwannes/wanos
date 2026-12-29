# --- file: docs/integration_power_bridge.md ---
# Power dashboard bridge (W2 + G28)

**Status:** **W2** shipped **2026-11-06**. **G28** catalog + window samples shipped **2026-12-18** (Homepower **W4**).

Machine-to-machine link so **homepower_dashboard** can read selected WanOS sensors (display only). API key design is shared with future **W1** (Power → WanOS).

## Auth

| Piece | Detail |
|---|---|
| Key | 32 random bytes → **64 hex** chars |
| Store | SHA-256 hex in `~/.config/wanos/power_bridge_api_key.json` (override: `WANOS_POWER_BRIDGE_KEY_FILE`) |
| Generate | Admin → Site info → **Generate** (plaintext shown once) |
| Call | `Authorization: Bearer <api_key>` over **HTTPS** (nginx 301s HTTP→HTTPS; clients should not start on `http://`) |
| Role | `bridge` — **only** `/api/bridge/*` |

Smoke on the Pi (nginx `server_name` is **app.wanos.be**, not localhost):

```bash
curl -sk -H "Authorization: Bearer <key>" https://app.wanos.be/api/bridge/probe
curl -sk -H "Authorization: Bearer <key>" https://app.wanos.be/api/bridge/sensors
# or bypass nginx:
curl -s -H "Authorization: Bearer <key>" http://127.0.0.1:8080/api/bridge/probe
```

Do not use Admin PIN for Power.

## Endpoints

| Method | Path | Role | Purpose |
|---|---|---|---|
| GET | `/api/bridge/probe` | bridge, admin | Connectivity |
| GET | `/api/bridge/sensors` | bridge, admin | Allowlist + live values + `updated_unix` |
| GET | `/api/bridge/power-meters` | bridge, admin | **G28** typed instantaneous-W catalog |
| GET | `/api/bridge/power-meters/samples` | bridge, admin | **G28** hi-res W samples (`entity_id`, `from_unix`, `to_unix`) |
| GET | `/api/bridge/api-key/status` | admin | Hash configured? |
| POST | `/api/bridge/api-key/generate` | admin | New key (plaintext once) |

### `/api/bridge/sensors` row shape

Each allowlisted sensor that is present:

| Field | Meaning |
|---|---|
| `entity_id` | Stable FK for Power mappings |
| `kind` | `water_official` / `water_cold` / `water_hot` / `ambient` |
| `unit` | `m3` / `L` / `C` |
| `name` | WanOS display name |
| `value` | Live numeric (or null) |
| `available` | true when value is non-null |
| `updated_unix` | Last update epoch: waters = `sensor_history` last ingest; ambient = `owm_last_poll_unix` (may be null until first sample) |

### G28 power-meter catalog

`GET /api/bridge/power-meters` returns `{ok, meters:[...]}`. Each row:

| Field | Meaning |
|---|---|
| `entity_id` | Stable FK (`sensor.power.shelly.*`, `sensor.power.homewizard.*`, `sensor.power.<slug>`) |
| `kind` | `power_shelly` / `power_homewizard` / `power_zwave` |
| `unit` | `W` |
| `name` | WanOS display name |
| `value` | Live W: **B33** immediate W from `devices[]` (or null). History samples stay on the 10-sample average |
| `available` | true when value is non-null |
| `updated_unix` | Last history ingest for that idx |

Excluded: water, host gauges, energy counters, sauna pulse `11001`. The catalog is the live mapped W set. **G29:** untick + Save on the HomeWizard, Shelly, or Z-Wave include page drops that meter from Explorer, so it also leaves this catalog. Checkbox click still blocks removal while Homepower may pull an included W meter.

### G28 window samples

`GET /api/bridge/power-meters/samples?entity_id=&from_unix=&to_unix=`

- Window is Unix seconds, **inclusive start, exclusive end**.
- Max span **8 days** (covers the 7-day hi-res buffer).
- Reads `sensor_samples` only (not hourly/daily rollups).
- Response: `{ok, entity_id, idx, from_unix, to_unix, samples:[{ts, w}], truncated}`.
- Homepower computes the night median; WanOS does not own standby math.

## Allowlist (entity_id)

| entity_id | kind | unit |
|---|---|---|
| `sensor.fluid.waterlink.digital_meter` | water_official | m³ |
| `sensor.fluid.koud_water` | water_cold | L |
| `sensor.fluid.warm_water` | water_hot | L |
| `sensor.temp_hum.outside_temp_hum` | ambient | °C (from `sensors.outside_temp`) |

## Code

- `core/bridge_api_key.py`
- `core/bridge_sensors.py`
- `core/bridge_power.py` (G28 catalog + samples)
- `logic/sensor_history_manager.py` (`last_seen_unix`, `samples_in_range`)
- `main.py` (middleware + routes)
- Admin UI: `frontend/admin.html` / `app.js`
