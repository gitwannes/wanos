# --- file: docs/integration_homewizard.md ---
# HomeWizard Energy (G10 + G17 + G17b)

Local API poll bridge for **P1 Meter**, **PV / kWh meters**, and **Energy Sockets** (`810xx`). Telemetry-only (no socket switching).

| Ship | Status |
|---|---|
| **G10** bridge | **Done 2026-09-10** — P1 + PV poll / health |
| **G17** include UI | **Done 2026-12-17** — Shelly-style map page + `config_homewizard.auto.yaml` |
| **G17b** sockets | **Done 2026-12-17** — Energy Socket v1 Local API telemetry (no switching) |
| **G29** uninclude | Untick + Save removes the row from Explorer, including Hidden devices ON |

## Config

| Piece | Role |
|---|---|
| `config.yaml` → `homewizard.poll_secs` / `token_file` | Poll interval; optional token path override |
| `config_homewizard.auto.yaml` | UI-owned include map (G17) — hosts + fields + idxs |
| Tokens (v2) | `~/.config/wanos/homewizard_tokens.json` (not in repo; survives `wanos-sync --delete`) |

Sync: **MirrorExclude** + **StatsRepoPull** for `config_homewizard.auto.yaml` (same as Shelly).

**Types:** `power` \| `energy` \| `fluid` \| `sensor`.  
**Field:** plain measurement key (`power_w`) or `external.<type>` (e.g. `external.gas_meter`).

### Include page (G17 ✅ + G17b ✅)

`/homewizardconfig.html` + `/homewizard.js`. System Commands → **HomeWizard** → OPEN.

| Action | Behaviour |
|---|---|
| Scan mDNS | `avahi-browse` for `_homewizard._tcp` + `_hwenergy._tcp` (Shelly pattern; needs `avahi-utils` + daemon). Does not use Python `zeroconf`. |
| Scan subnet | Probes Pi /24 for API **v2** then **v1** (3 s timeout; scout-aligned). |
| Pair (v2) | Button-press on device; `POST /api/user`; pass/fail; token saved |
| Pair (v1) | Energy Socket: HTTP probe `/api` and/or `/api/v1/data` (Local API already on in app). No token. Persist `api: v1` on the device slot. |
| Tick fields | Friendly name required; idxs in **81000–81999**. Untick is staged until Save. |
| Untick + Save | **G29:** drops idx and `entity_id`, clears the friendly name, deletes History, and removes hide / `tracked_entities` / RO / auto-off / product-type / favorites leftovers. Explorer, including Hidden devices ON, no longer lists the row. Re-tick before Save restores. Re-tick after Save gets the lowest free idx and a new `entity_id`. |
| Checkbox blocks | Uncheck is refused while an automation rule (including disabled) uses the device, while it is a key or value in `hardware_links.power_meters`, or while it is an included G28 W meter Homepower may pull. Several reasons share one modal. History modal only after every block is clear; OK stages, Cancel keeps included. |
| Save | Writes auto.yaml, then **full** `CONFIG_RELOAD` (scoped reload → **G6**). Boot and full reload repair an already-unincluded leftover, including leftover History. |

Scan does not save. Includable: P1 (`HWE-P1*`), kWh / PV (`HWE-KWH*`, `SDM230*`, `SDM630*`), Energy Sockets (`HWE-SKT*`, G17b). v2 hosts need a token for measurement fields; v1 hosts use Local API (no token).

CLI scout (still valid; optional `zeroconf` for its own mDNS path — UI does not need it):

```text
cd ~/wanos
source wanos_venv/bin/activate
python helpers/homewizard_discovery.py scan
python helpers/homewizard_discovery.py pair --host <ip>
python helpers/homewizard_discovery.py dump --host <ip>
```

Or without activate: `~/wanos/wanos_venv/bin/python helpers/homewizard_discovery.py scan`

### Legacy migrate

If `config.yaml` still has `homewizard.device_map` and the auto file has no devices, boot migrates into `config_homewizard.auto.yaml` and strips the YAML map. Listed in [`todo/temp_code_to_remove.md`](todo/temp_code_to_remove.md) #1.

## Runtime

- **Bridge start:** whenever `homewizard:` is present in config (empty include map OK — include page can scan/pair).
- **Transport (v2 hosts):** HTTPS `/api/measurement` + bearer token. Shared `ClientSession` (`TCPConnector(limit=1)`), per-host lock, timeout **15 s**.
- **Transport (v1 hosts):** HTTP `/api/v1/data` (no token). Same poll loop / health rules.
- **Admin:** HomeWizard row — enable/disable; enable rejected while OFFLINE. Include page link under System Commands.
- **Health** (`homewizard_connected`): poll-staleness within **`3 × poll_secs`** for any pollable host (v1 or token-backed v2). While off, GET still runs without ingest (**READY, DISABLED**). Host INFO offline after **3** consecutive failures (**G21**).
- **Ingest:** power → `POWER_UPDATED`; energy / fluid / sensor → `HOMEWIZARD_METRIC` (Event Received = DEBUG). **B33:** live power in `devices[]` is immediate W; History samples keep the 10-sample average. Energy stores **Wh** in `devices[]` (API kWh × 1000).
- **History:** kind/unit from include map via **dynamic meta** (Shelly-style). Hi-res **`hires_days` = 7**. Absolute kWh/gas accrue deltas; power and gauges use **60 s** throttle. **B33:** History power samples stay the 10-sample average.
- **Explorer:** read-only analog rows (`origin: homewizard`). **Power** filter includes HomeWizard.
- **Reload:** full config reload remaps the include file (no G6 scoped row yet).

### WLW nginx

Public WLW host needs `location =` for `/homewizardconfig.html`, `/homewizard.js`, and `/include-uncheck.js` in be90 `helpers/bootstrap/wlw.nginx.gw.inc` (same pattern as Shelly). Without `/include-uncheck.js` the page can load and skip the **G29** checkbox guard. Direct `app.wanos.be` does not need these exact locations.

## IDX band

| Band | Notes |
|---|---|
| `81000`–`81999` | HomeWizard include map (P1 / kWh / Energy Sockets). |

Entity prefixes: `sensor.power.homewizard.<slug>`, `sensor.energy.homewizard.<slug>`, `sensor.fluid.homewizard.<slug>`, `sensor.homewizard.<slug>`.

## Related

- Sauna-circuit pulse meter `11001` stays **Sauna kWh meter** — not whole-house. Whole-house → P1.
- Energy Socket **switching** not triaged. History series config → phase **P1**. Scoped reload → **G6**.
- Delivery: [`docs/todo/phaseG-integrations.md`](todo/phaseG-integrations.md) § G17 / G17b (Done) · § G29.
- Playbook: [`docs/integration-playbook.md`](integration-playbook.md).
- Sensor history: [`docs/sensor_history.md`](sensor_history.md) §3 / §17.
