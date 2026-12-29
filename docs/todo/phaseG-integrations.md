# ⚡ WanOS Phase G — Integrations

Integrations reliability — Hue color/state truth, Epson projector power truth, OWM outside climate / daily forecast (hot-sun cinema blinds), scoped config hot-reload, and integration log tag parity.

**Status:** Spec **LOCKED** (intent). **G3 ✅ Done 2026-08-15** (config **30→10** on cold boot; one code run with **B10K**). **G5 ✅ Done 2026-08-16** — dashboard UE/UR `Cinema rolluik half` (open % > 50 → set 50%; legacy canvas + **B9C**). **G16 ✅ Done 2026-08-27** — LG webOS TV power + Blockly apps. **G20 ✅ Done 2026-09-22** — LG commanded-OFF latch. **G21 ✅ Done 2026-09-22** — HomeWizard health A+B+D (poll-staleness + shared session + 3-fail hysteresis). **G22 ✅ Done 2026-10-01** — Onkyo power-ON / SYNC. **G10 ✅ Done 2026-09-10** — HomeWizard P1 + PV (Pi smoke OK; sockets deferred). **G23 ✅ Done 2026-11-04** — Water-Link scout. **G24 ✅ Done 2026-11-05** — Water-Link WanOS bridge. G2 assess-on-Pi first; G1 analysis-gated; **G4** needs One Call 4.0 (subscribed ✅ 2026-08-10); **G6** scoped reload + Admin modal + Automations deferred Save config (**expanded 2026-08-15**); **G7** log prefixes (**2026-08-11**); **G8** boot autostart timing — **A+B** (**spec locked 2026-08-12**); **G14 ✅ Done 2026-11-14** — READY, DISABLED + manual re-enable + Z-Wave glyph; **G9 / G11–G13** remaining vendor bridges; **G17** ✅ **Done 2026-12-17** HomeWizard map UI; **G17b** ✅ **Done 2026-12-17** Energy Socket v1 telemetry; **G18** vent OFF command; **G19** iwhw ledger assess; **G25** kickoff locked **2026-11-30** (HomeWizard + Water-Link); **G26** cancelled **2026-11-30**; **G27 ✅ Done 2026-12-16** — Shelly Gen2+ (+ reopen dynamic-meta History fix); product [`integration_shelly.md`](../integration_shelly.md); **G28 ✅ Done 2026-12-18** — Power bridge catalog + window samples for Homepower **W4**; product [`integration_power_bridge.md`](../integration_power_bridge.md). **G29** kickoff locked **2026-12-21**. **G30** triaged **2026-12-21** (assess, not kickoff). **G31** triaged **2026-12-21** (assess, not kickoff).

**Related:** Sequence → [`pipeline.md`](pipeline.md). **G9–G13 / G16 how-to** → [`docs/integration-playbook.md`](../integration-playbook.md) (code/config/C18/IDX/logging checklist; not a kickoff). **G16 product:** [`docs/integration_lg.md`](../integration_lg.md). Blocky Hue **editor** bugs stay **B10A** ([`phaseB-blocky.md`](phaseB-blocky.md)); soft-hide picker → **B10C** ✅. **G6** scopes what reload recycles **and** defers Automations reload until Save config (B1/B5 auto-dispatch on every rule save does **not** stay). Explorer Hue **COLOR OUTPUT** text remove → **C10** ✅ (not G2). **C28** LG TV skins cancelled **2026-12-16**. This phase is **runtime** bridge ↔ WanOS state/UI (+ OWM + reload scope + log tags + **G9 / G11 / G13** vendor bridges; **G12** cancelled; **G16** ✅).

**DoD convention:** every G subphase ends with **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## Subphases

| Subphase | Focus |
|---|---|
| **G2 — Hue state** | Boot + live color/bri truth; UI must match bridge |
| **G6 — Scoped reload** | Automations deferred Save config + scoped recycle (hide / auto-off / Admin modal) |
| **G7 — Log prefixes** | `[Onkyo]` (and peer) tag parity with `[HUE]` |
| **G8 — Boot autostart** | ~30s “integrations disabled” after restart — shorten enable + honest Admin UX |
| **G14 — Manual enable UX** | ✅ **Done 2026-11-14** — OFFLINE / READY, DISABLED / LIVE; manual post-fault re-enable; Z-Wave `🔌` |
| **G1 — Epson boot** | `get_power_state` when safe |
| **G3 — OWM poll** | ✅ **Done 2026-08-15** — outside temp/hum every **10′** (was 30′) |
| **G4 — OWM daily + hot sun** | One Call 4.0 once/day; hot+full-sun → cinema opens to **60% open** |
| **G5 — Cinema rolluik half** | ✅ **Done 2026-08-16** — dashboard UE/UR; open % **> 50** → set **50%** open (stored **50**); legacy canvas + **B9C** |
| **G11 — Samsung SmartThings** | Airco climate — **own ship** (1st of 5) — kickoff locked **2026-08-20**; **IDX band TBD** at implement (not `810xx`) |
| **G9 — Honeywell** | Thermostats / Evohome — **own ship** (2nd) |
| **G10 — HomeWizard** | Energy local API — **✅ Done 2026-09-10** (Pi smoke OK; P1 + PV; sockets deferred) — [`integration_homewizard.md`](../integration_homewizard.md) |
| **G17 — HomeWizard map UI** | ✅ **Done 2026-12-17** — Shelly-style include; `config_homewizard.auto.yaml`; product [`integration_homewizard.md`](../integration_homewizard.md) |
| **G17b — HomeWizard socket telemetry** | ✅ **Done 2026-12-17** — Energy Socket v1 telemetry; product [`integration_homewizard.md`](../integration_homewizard.md) |
| **G18 — Z-Wave vent OFF** | bugfix: `zwave.vent.badk_1e` OFF not sent (unmapped/disabled/empty) |
| **G19 — IWHW ledger empty** | assess: empty `wanos_iwhw.log` (Grok claim: `self.iwhw_logger` missing) — hold |
| **G20 — LG OFF bounce** | ✅ **Done 2026-09-22** — commanded-OFF latch; product [`integration_lg.md`](../integration_lg.md) |
| **G21 — HomeWizard health** | ✅ **Done 2026-09-22** — A+B+D poll-staleness health; product [`integration_homewizard.md`](../integration_homewizard.md) |
| **G22 — Onkyo power-ON volume** | ✅ **Done 2026-10-01** — no SYNC wipe on ON; Onkyo Blocky power vs volume split; product [`integration_onkyo.md`](../integration_onkyo.md) |
| **G12 — SMA** | ❌ **Cancelled 2026-12-16** — superseded by Homepower **W1** (Power → WanOS) |
| **G13 — HomeConnect** | BSH appliances — **own ship** (5th) |
| **G23 — Water-Link scout** | ✅ **Done 2026-11-04** — standalone scout; product [`integration_waterlink.md`](../integration_waterlink.md) |
| **G24 — Water-Link WanOS bridge** | ✅ **Done 2026-11-05** — poll → `82001` fluid; product [`integration_waterlink.md`](../integration_waterlink.md) |
| **G25 — Stuck re-enable** | bugfix: HomeWizard + Water-Link Admin switch stays disabled after auto-kill |
| **G26 — Nightly re-enable** | ❌ **Cancelled 2026-11-30** — no 01:30 retry, no badge |
| **G27 — Shelly Gen2+** | ✅ **Done 2026-12-16** — include page + reopen History dynamic meta; product [`integration_shelly.md`](../integration_shelly.md) |
| **G28 — Power bridge catalog** | ✅ **Done 2026-12-18** — typed W catalog + window samples for Homepower **W4**. Product [`integration_power_bridge.md`](../integration_power_bridge.md). |
| **G29 — Uninclude ghost sensor** | bugfix: removed HomeWizard sensor still listed in Explorer |
| **G30 — PC power 0 W link** | assess: is `hardware_links.power_meters` PC → pc_power force 0 W still needed? |
| **G31 — Homepower mapping merge** | assess: merge Homepower `wanos_sensor_mappings` and `wanos_power_mappings` |
| **G16 — LG webOS TV** | ✅ **Done 2026-08-27** — power + Blockly apps; product [`integration_lg.md`](../integration_lg.md) |
| **G15 — Evening twilight cross-day** | ✅ **Done 2026-08-22** — twilight guards + OWM rollover + sweeper/timer hardening; **C27** + Admin timeline in same ship |

Pipeline may run **G2 before G1** if daily color lies hurt more than Epson boot lies. **G6** may jump ahead of **G2/G1** if Blocky-save bridge thrash / timer re-arm pain wins. **G7** anytime (low). **G8** may jump on boot UX pain (separate from **B10G** / **B10H**). **G14** ✅ **Done 2026-11-14**. **G15** ✅ **Done 2026-08-22** (Pi smoke **2026-08-22**). **G16** ✅ **Done 2026-08-27** (Pi smoke **2026-08-27**). **G4** still owns the automatic hot-sun morning open.

**G11 → G9 → G13:** remaining vendor bridges — **one integration per code run**, **never combined**. **G12** cancelled **2026-12-16** (SMA → Homepower **W1**). **G24** ✅ shipped ahead of G11–G13 (**2026-11-05**). Original letter order G11 first (**2026-08-20**); **G10** shipped before G11+G9 (**2026-09-10**). **G16** ✅ shipped **2026-08-27**. **G23** scout ✅ **2026-11-04**. Credentials / IPs / device maps = home-specific → **P**. **Library assessment and choice** (candidates in operator inbox) = **in-scope of each phase at that phase’s kickoff** — **not now**, not this triage. **How to add any new vendor** (files, C18 success/fail, IDX bands, logging, Admin/reload) → [`docs/integration-playbook.md`](../integration-playbook.md). Do not duplicate that checklist into G9–G13 stubs.

**Pipeline reorder 2026-12-16:** Sequence head **G17** → **G17b** → bugfix block → **G19** (assess, after bugfixes). **Ops7** / **L2** → Parallel.

---

## 📋 G2 — Hue color / brightness truth 🔜 TODO

**Locked intent:** WanOS **state and UI must match the Hue bridge** after boot and after bridge-side color/brightness changes (app, dimmer, scene on the Hue side).

### Confirm (assess on Pi first)

* Does boot `_sync_initial_state` actually land `bri`/`xy` in live device state for each light?
* ON-only commands must **not** change color/bri (confirm rich idempotency) — expected.
* When color or brightness is changed **on the Hue bridge** (not via WanOS), does WanOS update? Code has SSE `bri`/`xy` paths — **confirm in practice**; treat gaps as bugs.
* Does the UI show **`#FFD180`** when `xy` is missing? That is a **display fallback** in Explorer (`xyToHex` / defaults) — not proof that WanOS “wrote” warm-white to the bulb. Find why operators see FFD180 at startup and whether state lacks `xy` or UI ignores it.

### Fix (after confirm)

* Close any hole so boot sync and SSE keep `on` + `bri` + `xy` in state.
* UI: show bridge color when present; do not present FFD180 as “known state” when `xy` is unknown (explicit unknown / last-known policy — pick in impl).
* Badkamer red / washed color checks (was ops inbox) fold into this assess pass.

**G2 DoD:** After WanOS restart, Explorer color matches bridge for ON lights with color. After changing color on the Hue app, WanOS state/UI update without a WanOS command. ON-only automation still leaves color unchanged. Pi smoke + no false FFD180-as-truth. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## 📋 G1 — Epson `get_power_state` at boot 🔜 TODO

* Implement Epson **get_power_state** at boot.
* Review when it is correct to call for **reliable** results (warm-up, network, projector ready).

**Also in G1 (moved from B9A 2026-08-11):** review Epson force policy with boot truth. **Today:** RFX always-force; Epson/Sonos/Onkyo force **OFF only** (hub + AutomationEngine). Keep as-is unless G1 analysis says otherwise. Blockly already omits FORCE_* for RFX/Epson.

**No code until analysis** — see Epson integration docs / code when implementing.

**to be checked:** call timing constraints.

**G1 DoD:** Boot path queries power when safe; documented when *not* to call; Pi smoke shows consistent Epson state after restart; force-policy note resolved (keep OFF-only or change). **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## 📋 G3 — OWM outside poll interval ✅ DONE (2026-08-15)

**Shipped summary:** One code run with **B10K**. Pi smoke OK (operator **2026-08-15**). `config.yaml` `weather.poll_interval_mins`: **30 → 10**. Lab `outside_tick` unchanged. No OWM loop rewrite. Interval takes effect on **cold boot** only.

**G3 DoD:**

- [x] `poll_interval_mins: 10`
- [x] After `wanos` restart, `[OWM] … climate every 10m`
- [x] Different polled values show in Explorer + graphs
- [x] Same code run as B10K
- [x] Pi smoke — **2026-08-15**
- [x] **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.** — ✅ **2026-08-15**

#### Locked decisions archive (Q&A 2026-08-15)

Only production outside source: OWM **`30001`** / `sensor.temp_hum.outside_temp_hum`. Running loop captures seconds at task start; CONFIG_RELOAD does not restart it. Unchanged poll values may stay skipped (existing duplicate ignore).

---

## 📋 G4 — OWM One Call daily + hot-sun cinema open 🔜 TODO

**Origin:** operator request **2026-08-10** (assess after One Call by Call 4.0 subscribe).

**Prerequisite:** Account has **One Call API 4.0** (“One Call by Call”) — same `OWM_API_KEY` as Current 2.5; free tier **1,000 calls/day** (home use ≈1 call/day).

### Intent

* **Assess** once daily with the existing sun-refresh window (**≥ `sun_refresh_hour` / 03:00**, or before blinds open): One Call **`/data/4.0/onecall/timeline/1day`** for Borsbeek/Antwerp (**lat/lon**, `units=metric`).
* If **today’s `temp.max` > 25°C** and **full sun** (define threshold — e.g. low `clouds` and/or `weather` Clear / id 800) → set a day flag (e.g. hot-sun cinema).
* On **`BLINDS_OPEN_TRIGGER`** (clamped sunup / 07:00): **cinema** opens only to **60% open** (= stored closed **`state: 40`**); other blinds unchanged (fully open as today).
* Non-hot / non-sun days: cinema fully open as today (`state: 0`).
* Watch interactions: **CINEMA OFF** / other rules that force cinema fully open must not undo the heat rule without intent.

### Not this item

* Current 2.5 climate poll cadence → **G3** ✅ (**2026-08-15**).
* Manual dashboard half → **G5** ✅ (**`Cinema rolluik half`**, **50% open**).
* Paid Weather Startup / `/forecast/daily` — **not required** (One Call 4.0 is enough).

### OWM 10′ poll vs subscription (triage **2026-09-01** — Q&A, no separate phase)

**Operator request (verbatim, 2026-09-01):**

> 2026-08-28 17:24:53.424 | INFO     | Event Received [OWM_CLIMATE_SNAPSHOT]: {'temp': 17.0, 'hum': 92, ...}
> 2026-08-28 17:34:55.926 | INFO     | Event Received [OWM_CLIMATE_SNAPSHOT]: ...
> -> 10min polls - is this ok with subscription?

**Answer (placement, not locked implement):** **Yes — expected.** **G3** ✅ ships Current Weather API 2.5 every **10′** (`weather.poll_interval_mins: 10`). That endpoint is separate from **One Call 4.0** (this phase). Home use ≈ **144 calls/day** for 10′ climate — well inside typical free tiers. **G4** adds **~1 One Call/day** for hot-sun assess; combined still ≪ 1,000/day. No code unless kickoff finds quota errors in logs.

**G4 DoD:** Morning assess stores hot-sun flag from One Call 1-day; Pi smoke on a qualifying forecast day shows cinema at **60% open** after blinds-open (others full open); cool/cloudy day still full-open cinema; Admin Debug clean; ≤ a few One Call calls/day in normal use. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## 📋 G5 — Dashboard `Cinema rolluik half` ✅ DONE (2026-08-16)

**Origin:** operator request **2026-08-10**. Blockly **%** capability via **B9C** (**2026-08-16**). **DoD revised 2026-08-16** (operator): accept live Pi rule as shipped — no B19 re-author, no rename to “rolluik zon half”, no 40%/≠0 condition.

**Shipped summary:** Operator YAML on Pi (legacy `When` + `case` canvas + **B9C** shutter open-%). Dashboard button + rule **`Cinema rolluik half`**. Misnamed Hue-on-OPEN rule **`Rolluik cinema half (zon)`** absent on Pi. No product-code ship for G5 itself.

| Piece | Live |
|---|---|
| UE | `856d0f0d-1f6b-4a1a-ace8-a5856a5ee491` — name **`Cinema rolluik half`**, `origin: user`, `show_on_dashboard: true`, `enabled: true` |
| UR | `0efe3829-625e-4979-a234-1b70dfdc8af6` — trigger that UE |
| Condition | `blinds.cinema` `attribute: position` `op: <` `is: '50'` (YAML closed %; Blockly UI = open % **> 50**) |
| Action | `blinds.cinema` `state: '50'` (**50% open** / stored closed **50**) |
| Canvas | Legacy + **B9C** (not **B19**) |

**% convention (B6C/B9C):** Blockly UI = **open %**; YAML/`state` = **closed %** (`100 − open`); inequalities via `blockyInvertCompareOp`.

#### Locked decisions archive (close **2026-08-16**)

* Label stays **`Cinema rolluik half`** (not “rolluik zon half”).
* Target **50% open** (stored **50**), not 40%/60.
* Gate = open % **> 50** (stored closed **< 50**), not “not fully closed” (≠ 0).
* Authored on **legacy + B9C**; **B19** re-author **out** of G5.
* Prior B19-authoring lock from kickoff **2026-08-16** **superseded** by this close.

**G5 DoD:**

- [x] Dashboard UE visible (`show_on_dashboard`)
- [x] UR: when UE → if cinema open % **> 50** → set **50%** open
- [x] Misnamed Hue-on-OPEN rule gone (not on Pi)
- [x] Pi smoke (operator; B9C session + close confirm)
- [x] **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.** — ✅ **2026-08-16**

---

## 📋 G6 — Admin scoped `CONFIG_RELOAD` modal + API scopes 🔜 TODO

**Origin:** triage **2026-08-11** (Pi log after Blocky automation rule save). **Expanded 2026-08-12** — Admin UX: keep **full** reload; add **scoped** reload with operator-selectable parts. **Automations deferred activation → B23** ✅ **Done 2026-08-22** ([`phaseB-blocky.md`](phaseB-blocky.md) § B23). G6 = Admin modal + handler scopes for non-Automations writers.

**Operator request (verbatim, triage 2026-08-15) — Automations slice moved to B23:**
> when saving presets in the automation page : … maybe don't reload config on every rule change … **Save config** … *(Automations page: see **B23** § Activate changed rules)*

**Problem:** Blocky / soft-hide / auto-off / events / hue-preset CRUD correctly dispatch `CONFIG_RELOAD_REQUESTED`, but `handle_config_reload_requested` almost always runs a **full** recycle: `load_config()` + full `rebuild_core_metadata()` + Hue stop/start + Onkyo TCP bounce + RFX/Sonos map refresh + Z-Wave remap + MQTT re-subscribe + NVRAM re-read + passive post-reload sweep (~2s). Z-Wave listens to **any** reload and forces `_is_mapped` / `_integration_enabled` reset.

**Observed harm (automation-only save):** ~15s Hue outage + init state flood; Onkyo reconnect; Z-Wave discovery flood; brief `DEAD`→live transitions that can **re-arm auto-off timers** (e.g. `berging 2e`).

---

### Today (shipped) — Admin **“Reload Config”** = **full reload**

Admin → **Reload Config** → `CONFIG_RELOAD_REQUESTED` `{ source: "ui_button" }` (no `scope`) → **full path**:

| Step | What runs |
|------|-----------|
| 1 | `load_config()` — **all** YAML profiles from disk (`config.yaml`, `config_hardware.yaml`, `config_hue.yaml`, `config_hue_presets.auto.yaml`, `config_zwave.auto.yaml`, `automations.auto.yaml`) |
| 2 | `AutomationEngine._config = None` |
| 3 | `rebuild_core_metadata()` — full metadata purge/rebuild, orphan eviction, NVRAM re-read, scenes/events extract, soft-hide idxs, `hue_presets`, `sonos_stations`, entity_registry ensure/flush |
| 4 | **Hue bridge recycle** — `stop()` → new config → `_initialize_mappings()` → `start()` (full initial sync) |
| 5 | **RFX** — rebuild in/outbound translation maps |
| 6 | **Sonos** — device/station maps + speaker socket refresh |
| 7 | **Onkyo** — stop/start TCP listeners |
| 8 | **Z-Wave** (async listener) — `_is_mapped = False` → remap + MQTT re-subscribe on next state tick |
| 9 | **Post-reload sweep** scheduled (+2s, passive — skips blinds movement) |

**Partial today:** Timers & types API already sends `scope: "timers_types"` — skips step 4–7 only; still runs full steps 1–3 and 9.

**Not re-read from disk on reload:** `entity_registry.auto.yaml` (runtime-written births; Pi sync pull only). `.env` / auth secrets (process env; service restart if changed).

---

### Target Admin UX (locked intent)

| Control | Behaviour |
|---------|-----------|
| **Full reload** (rename/clarify current **Reload Config** row) | Unchanged semantics — everything in table above. Use after multi-file edits, deploy, or “something feels stale”. |
| **Scoped reload** (new row + modal) | **12** checkboxes (see catalog) — each with a one-line **summary** of what reloads + **when**; **Select all** / **Clear** only (no preset bundles). **Apply** → `{ mode: "scoped", scopes: [...] }`. |
| Automations **Activate changed rules** | → **B23** ✅ **Done 2026-08-22** ([`phaseB-blocky.md`](phaseB-blocky.md) § B23). |
| Other API auto-reload | Soft-hide / events / timers / etc. still auto-dispatch with **minimal** `scopes` (not Admin full) unless kickoff says otherwise. |

**Admin UI home:** [`frontend/admin.html`](../frontend/admin.html) (shell) — detail cross-link → [`phaseC-shell.md`](phaseC-shell.md) when C docs mention Admin maintenance row.

---

### Event payload (kickoff design)

```json
{
  "type": "CONFIG_RELOAD_REQUESTED",
  "payload": {
    "source": "ui_button",
    "mode": "full"
  }
}
```

```json
{
  "type": "CONFIG_RELOAD_REQUESTED",
  "payload": {
    "source": "ui_button",
    "mode": "scoped",
    "scopes": ["automations", "hue_presets"]
  }
}
```

* **`mode: "full"`** — equivalent to today’s Admin button (ignore `scopes`).
* **`mode: "scoped"`** — run only listed scopes; empty `scopes` → reject 400.
* **API callers** use `"source": "api"` + minimal `scopes` (see mapping table below).
* **Legacy:** bare `{ source: "api" }` with no `mode`/`scopes` → treat as **full** until callers migrated.

**Implementation fork (pick at kickoff):**

1. **Explicit scopes** (preferred) — handler + Z-Wave listener branch on `scopes[]`.
2. **Hash skip** — optional add-on: within a scope, skip bridge recycle if YAML mtime unchanged (Admin dumb paths benefit).

---

### Scope catalog — **12** modal checkboxes (locked **2026-08-12**)

**Count: 12.** One checkbox each; no quick-pick bundles. Each row shows **label** + **summary** (what reloads) + **when** (why you'd pick it). Anything **not** listed (GPIO/SHT11 in `config_hardware.yaml`, NVRAM, full metadata orphan pass) → use **Full reload** only.

| # | Scope id | Modal label | Summary (what it reloads) | When you'd reload this | Recycle? |
|---|----------|-------------|---------------------------|-------------------------|----------|
| 1 | `automations` | Automation rules | Re-read `automations:` from `automations.auto.yaml`; clear rules engine cache | After hand-editing rules on disk, restoring from backup, or Blocky save didn't hot-reload and rules behave stale | No |
| 2 | `events` | Events catalog | Re-read `events:`; refresh Library SE rows + Explorer dashboard buttons | After editing event names/UUIDs/show flags, or dashboard/Library buttons don't match `automations.auto.yaml` | No |
| 3 | `soft_hide` | Explorer soft-hide | Re-read `deviceexplorer_hide:`; refresh hidden-device idx list | After editing hide list on disk or hidden devices still visible after Hidden-devices save | No |
| 4 | `timers_types` | Timers & product types | Re-read `auto_off_devices:` + `device_product_types:`; refresh auto-off + type labels | After Timers & types save glitch, hand-editing auto-off minutes/types, or Explorer shows wrong light/switch type | No |
| 5 | `hue_presets` | Hue colour presets | Re-read `config_hue_presets.auto.yaml` → `system.hue_presets` | After `wanos-sync` pulled `.auto` from Pi, hand-editing presets on disk, or colour-wheel chips missing/wrong (no bridge work) | No |
| 6 | `hue_maps` | Hue bridge & maps | Re-read `config_hue.yaml` (bridge, lights, groups, scenes); **Hue bridge stop → remap → sync** | After adding/mapping Hue lights/groups locally (`hue_discovery.py`), changing bridge IP, or Explorer Hue names/idx wrong | **Hue** |
| 7 | `zwave_map` | Z-Wave device map | Re-read `config_zwave.auto.yaml`; **MQTT re-subscribe + endpoint remap** | After Z-Wave config page save, provisioning new nodes, or Z-Wave devices missing/wrong in Explorer | **Z-Wave** |
| 8 | `config_yaml` | Runtime config | Re-read **`config.yaml`** runtime blocks: `sauna`, `ir`, `bathroom1`, `blinds`, `environmental_schedule`, `weather`, `history`, `hardware_links`, `wanos` (non-secret); refresh domain config + OWM idx metadata + schedule clamps | After hand-editing sauna/IR/blinds/schedule/weather/history/power-link settings on PC and syncing, or env-schedule / sauna timing behaves stale — **without** touching integrations (pick 9–12 separately) | No |
| 9 | `sonos` | Sonos | Re-read `sonos:` in `config.yaml`; speaker map + station dictionary | After changing speaker IPs, TuneIn station keys, or Blocky station picker / Explorer Sonos names stale | No |
| 10 | `onkyo` | Onkyo AVR | Re-read `onkyo:` in `config.yaml`; **TCP listeners stop/start** | After receiver IP change, adding/removing a zone, or Onkyo volume/power UI stuck after config edit | **Onkyo** |
| 11 | `rfx_native` | Native RFX (433 MHz) | Re-read `rfxcom:` + `native_rfx:` in `config.yaml`; rebuild RF translation maps | After editing virtual RFX devices or USB path, or 433 MHz switches not responding to mapped idx | No |
| 12 | `epson` | Epson projector | Re-read `epson:` in `config.yaml`; projector idx metadata | After changing projector IP in `config.yaml` or cinema projector switch misnamed/offline in UI | No |

**Modal layout:** numbered list 1–12; checkbox + **bold label** + grey **summary** line + grey **When:** line; ⚠ icon when row 6, 7, or 10 selected (bridge/TCP recycle). **Select all** / **Clear** at top — no bundle shortcuts.

**Note:** Row **8** (`config_yaml`) and rows **9–12** all read from `config.yaml`; handler may re-read the file once if multiple are selected. Row 8 intentionally **excludes** integration blocks covered by 9–12 so operators can reload sauna/schedule without Sonos/Onkyo/RFX/Epson recycle.

**Full reload still includes (not in the 12):** `config_hardware.yaml` (GPIO/SHT11); `wanos-nvram.json`; full `rebuild_core_metadata()` orphan pass; post-reload passive sweep. **`.env` / auth secrets** — service restart. **`entity_registry.auto.yaml`** — never a disk read on reload (runtime births).

**When to use Full reload:** after `wanos-sync` deploy, editing **several** YAML files at once, changing **GPIO/SHT11**, NVRAM/counters, or when you don't know which slice is stale — accepts ~15s Hue outage + integration recycle.

#### Not in modal (operator cannot hot-reload)

| Item | Why |
|------|-----|
| `entity_registry.auto.yaml` | Runtime births / freeze — not a config read path |
| `.env` / JWT secrets | Process environment — **service restart** |
| `config_lab.yaml` | Lab/sim profile — separate from production reload path |

---

### API → minimal scope mapping (after G6)

| Writer | Today | Target `scopes` |
|--------|-------|-----------------|
| `POST/PUT/DELETE /api/automations` | full (every rule save) | **B23** ✅ — defer until **Activate changed rules**; then `automations` |
| Events CRUD | full | **B23** ✅ when from Automations page (pending batch); else G6 `events` |
| `PUT /api/soft-hide` | full | `soft_hide` |
| `PUT /api/auto-off-timer` | `timers_types` | `timers_types` *(keep)* |
| Hue preset CRUD | ✅ B10G Part D | `hue_presets` only |
| Z-Wave config save | full | `zwave_map` |
| Admin **Full reload** | full | `mode: "full"` |

**First implementation:** **`hue_presets` API path** ✅ **B10G Part D** (handler fast-path + Z-Wave ignore + scope alerts). **G6:** Admin 12-checkbox modal + remaining scoped writers (see § Reload alerts follow-up).

---

### Reload alerts — G6 follow-up (after B10G Option A)

**B10G ✅:** writers that still **full-recycle** without `scope` use the **`full`** alert row ([`pipeline.md`](pipeline.md) § B10G). **G6 must migrate each writer atomically:** add `scope` (or `mode`/`scopes`) to dispatch **+** scoped handler branch **+** matching alert row — never intent-specific alerts while handler still full-recycles.

**Additional alert rows (ship with G6 when handler scoped)** — same 3 levels as B10G (`info` / `success` / `error`); exact strings for T4-C suppress:

| Scope key | In-progress (`info`, 🔄) | Complete (`success`, 🟢) | Failed (`error`, `ERROR:`) |
|---|---|---|---|
| **`automations`** | `🔄 Reloading automations…` | `🟢 Automations reloaded.` | `ERROR: Automations reload failed: …` |
| **`events`** | `🔄 Reloading events catalog…` | `🟢 Events catalog reloaded.` | `ERROR: Events catalog reload failed: …` |
| **`soft_hide`** | `🔄 Reloading hidden devices…` | `🟢 Hidden devices reloaded.` | `ERROR: Hidden devices reload failed: …` |
| **`zwave_map`** | `🔄 Reloading Z-Wave map…` | `🟢 Z-Wave map reloaded.` | `ERROR: Z-Wave map reload failed: …` |

*(B10G table already locks **`full`**, **`hue_presets`**, **`timers_types`** — [`pipeline.md`](pipeline.md) § B10G.)*

**G6 API migration (reminder):** when each row above lands, update the writer dispatch from bare `{ source: "api" }` to `{ source: "api", scope: "<id>" }` (or scoped modal `scopes[]`) **in the same PR** as the handler branch and alert row.

---

### Dependencies (enforce in UI + handler)

* `config_yaml` (row 8) reloads runtime `config.yaml` blocks only — **does not** imply Sonos/Onkyo/RFX/Epson recycle (rows 9–12).
* `hue_maps` ⊃ implies Hue bridge recycle; independent of `hue_presets`.
* `zwave_map` ⊃ Z-Wave listener reset — do **not** fire on `automations` / `hue_presets` alone.
* `events` may require `automations` if engine reads cross-linked rule names — handler may auto-add or document order.
* Selecting **only** `hue_presets` must **not** stop Hue bridge (operator expectation after split-file work).

---

### Not this item

* Hue live color/bri truth vs bridge → **G2**.
* Blocky save chrome / Library polish → **B10F** ✅.
* B10G overlay **2** load checklist itself (reuse for Save config; do not respec).
* Explorer Hue preset duplicate-settings → **B10M** ✅ (**2026-09-05**).
* Replacing `wanos-sync` — sync remains file transport; reload applies RAM.

**G6 DoD:** Admin shows **Full reload** (today’s behaviour, labelled) + **Scoped reload** modal with **12** checkboxes (summaries + when per row; no bundles — **count expands** when Shelly/HomeWizard scopes land; re-lock labels at G6 kickoff). **Automations deferred activation → B23** ✅. Hue preset CRUD: scope 5 only (handler + alerts — ✅ **B10G Part D**). Soft-hide / timers saves: scopes 3 / 4 only. Full reload still remaps all integrations + remaining YAML. API callers migrated to minimal scopes **with matching scope-specific reload alerts** (see § Reload alerts — G6 follow-up). Pi smoke + docs. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

### Fold-in from G17 kickoff (verbatim intent, 2026-12-17)

> 7 full reload for now, fold the partly load into G6 (also for  shelly)

| Until G6 | After G6 |
|---|---|
| Shelly include Save → **full** reload (G27 shipped) | Add scoped remap for Shelly map (`shelly_map` or final id at G6 kickoff) |
| HomeWizard include Save → **full** reload (**G17**) | Add scoped remap for HomeWizard map (`homewizard_map` or final id at G6 kickoff) |

Do **not** invent partial reload in G17/G17b. Expand the G6 scope catalog (+ alert rows + writer dispatch) when G6 ships.

---

## 📋 G7 — Integration log tag prefixes 🔜 TODO

**Origin:** inbox **2026-08-11**. Size **low**.

* Hue logs use `[HUE]`; Onkyo lines like `Onkyo Bridge stopped.` lack a bracket tag.
* Normalize integration lifecycle / bridge lines to a consistent `[Onkyo]` (and audit peers for the same gap).

**Not this item:** device-ref shape → **C9** (done); Automations CRUD INFO → **B10F** item 11 ✅.

**G7 DoD:** Onkyo bridge start/stop (and peers audited) use `[Onkyo]`-style tags in `wanos.log`; Pi smoke one reload/start path. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## 📋 G8 — Boot autostart timing (integrations “disabled” ~30s) 🔜 TODO

**Origin:** operator inbox **2026-08-12** + bootlog analysis. Size **mid**. **Separate from B10G** (Automations overlays / NOT CONNECTED) and **B10H** ✅ (Automations cold-load shorten). Pipeline detail → [`pipeline.md`](pipeline.md) § **G8**.

**Problem:** With `WANOS_AUTOSTART=true`, Admin shows integration master switches **DISABLED** for **~26–30s** after HTTP/SSE is online. Bootlog: +5s autostart delay; sync `load_config()` in simulator blocks event loop ~10s; ten separate toggle events → staggered SSE updates (~11s between first and rest). `*_integration_enabled` defaults **false** in `SystemState`; bridges may already be running from `lifespan`.

**Ship:** **Option A + Option B** in one PR. **Out of scope:** persist last-known enabled flags to NVM (separate design decision). **Manual** enable after network-failure disable (yellow DISABLED while switch ON; missing turned-ON bell) → **G14** — do not duplicate here.

### Option A — shorten real enablement (backend)

| Lever | Where |
|---|---|
| Offload `load_config()` | `hardware/simulator.py`, `core/event_handlers/system_handlers.py` — `asyncio.to_thread` |
| Single `MASTER_START` event | `main.py`, new handler — atomic flags, one broadcast |
| Trim / overlap 5s autostart delay | `main.py` `delayed_autostart` |
| Non-blocking Sonos / Onkyo `start()` | `core/event_handlers/integration_handlers.py` — `create_task` |
| Boot timing logs | Master Start → each flag true |

Kickoff: profile `on_state_changed` if gap persists after thread offload.

### Option B — honest Admin UX

| Lever | Where |
|---|---|
| `system.autostart_in_progress` | `core/models.py`, `main.py`, SSE `system` domain |
| Admin **STARTING** / **ARMING** states | `frontend/admin.html`, `app.js` |
| Z-Wave “arming” copy | Match defer-until-MQTT behaviour |

**Note (G14 2026-11-14):** steady-state Admin badges are **OFFLINE** / **READY, DISABLED** / **LIVE**. Option B boot verbs (**STARTING** / **ARMING**) must reconcile with that enum at G8 kickoff/implement — do not reintroduce bare **DISABLED** for healthy+off.

**G8 DoD:**

- [ ] Option A: measurable shorter time from HTTP online to all intended `*_integration_enabled` true on Pi (baseline = bootlog **2026-08-12**).
- [ ] Option B: Admin boot UX honest (not misleading all-disabled); reconcile with G14 **OFFLINE** / **READY, DISABLED** / **LIVE** (Z-Wave early boot-arm already shipped in G14).
- [ ] Pi smoke: full `wanos` restart with `WANOS_AUTOSTART=true`; Admin opened within first 30s — no misleading “all disabled” without starting indicator.
- [ ] **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## Inbox 2026-08-14 — five new bridges (verbatim, all five ships)

> - 5 integrations, each to be done seperately, not in the same code run - but in this order
>
> 🌡️ Honeywell Home Heater (Thermostats & Evohome)
> The Library: somecomfort (for Total Connect Comfort), evohomeclient (for multi-zone Evohome hardware), or aiolyric (for Resideo Lyric lines).
> How it works: These libraries handle login states for Resideo’s developer platform and allow you to read room target setpoints, ambient temperatures, and toggle HVAC firing states over HTTPS.
>
> ⚡ HomeWizard (Energy Monitoring)
> The Library: python-homewizard-energy
> How it works: This is an asynchronous client wrapper built for their Local API v1/v2. It reads metrics directly from your HomeWizard P1 Meter, Wi-Fi kWh meters, or Energy Sockets via rapid local HTTP/JSON hooks without touching the cloud.
>
> ❄️ Samsung Airco (Climate Control)
> The Library: python-smartthings
> How it works: Modern Samsung residential HVAC systems channel telemetry entirely through the SmartThings Cloud API. This library uses a REST client with bearer tokens to manage setpoints, blade adjustments, and power flags. Note: If you have an older generation unit (pre-2018), community libraries like samsungrac can handle direct local token handshakes over TCP port 8888 or 2878.
>
> ☀️ SMA (Solar Inverters)
> The Library: pysma or native pymodbus
> How it works: * pysma communicates asynchronously directly with the built-in Webconnect/WebUI server on modern Sunny Boy and Tripower inverters.
> Alternatively, because SMA natively adheres to the SunSpec Modbus TCP standard (Port 502), you can drop standard pymodbus into a background logic service to fetch live grid production variables directly.
>
> 🍳 HomeConnect (Bosch / Siemens / Neff Appliances)
> The Library: homeconnect or aiohomeconnect
> How it works: This library interfaces with the official BSH Home Connect REST API. It establishes a local Server-Sent Events (SSE) stream connected to their cloud servers, allowing your Python code to listen for real-time oven temperatures, dishwasher states, or laundry cycle updates.

**Locked for remaining vendor bridges:** **one integration per PR / code run**; do not combine. Size **high** each. Letter order was **G11 → G9 → G10 → G12 → G13** (**2026-08-20**); **G10** shipped; **G12** cancelled **2026-12-16** (Homepower **W1**). Remaining: **G11 → G9 → G13**. Config/creds/IPs/device maps → home pack (**P**). **Library pick stays inside each phase** (G9/G11/G13 kickoff) — **not this triage**. Admin enable + Explorer/Blockly surface + G6 reload row: **assess at that ship’s kickoff**. Shared procedure (do not copy into each stub): [`docs/integration-playbook.md`](../integration-playbook.md).

---

## 📋 G9 — Honeywell Home (thermostats / Evohome) 🔜 TODO

**Origin:** operator inbox **2026-08-14**. **2nd of 5.** Own ship. After **G11**.

**Operator request (verbatim):**
> - 5 integrations, each to be done seperately, not in the same code run - but in this order
>
> 🌡️ Honeywell Home Heater (Thermostats & Evohome)
> The Library: somecomfort (for Total Connect Comfort), evohomeclient (for multi-zone Evohome hardware), or aiolyric (for Resideo Lyric lines).
> How it works: These libraries handle login states for Resideo’s developer platform and allow you to read room target setpoints, ambient temperatures, and toggle HVAC firing states over HTTPS.
>
> *(Plus HomeWizard, Samsung, SMA, HomeConnect — full inbox text in § Inbox 2026-08-14.)*

**Intent:** Bridge Resideo / Honeywell Home — read room setpoints, ambient temp, HVAC firing over HTTPS.

**Playbook:** follow [`docs/integration-playbook.md`](../integration-playbook.md); this stub is G9-only (library, devices, C18 row).

**Library:** `somecomfort` | `evohomeclient` | `aiolyric` — **in-scope of G9 kickoff** (not now).

**G9 DoD:** One Honeywell/Evohome path live on Pi; not bundled with G10–G13. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## ✅ G10 — HomeWizard energy — **Done 2026-09-10** (Pi smoke OK; sockets deferred)

**Letter:** **G10**. **Pipeline:** Done. Size **high**. **Pi smoke:** ✅ **2026-09-10** (operator).

**Product reference (canonical):** [`docs/integration_homewizard.md`](../integration_homewizard.md) · [`docs/sensor_history.md`](../sensor_history.md) §3 / §17 · [`docs/reference.md`](../reference.md) (`homewizard.py`).

**Follow-ups (not this ship):** map UI / add-device → **G17**; history series config → **P1**; Energy Socket switching (when API v2). Health TimeoutError flaps → **G21** ✅ **2026-09-22**.

### Operator request (verbatim)

> - 5 integrations, each to be done seperately, not in the same code run - but in this order
>
> ⚡ HomeWizard (Energy Monitoring)
> The Library: python-homewizard-energy
> How it works: This is an asynchronous client wrapper built for their Local API v1/v2. It reads metrics directly from your HomeWizard P1 Meter, Wi-Fi kWh meters, or Energy Sockets via rapid local HTTP/JSON hooks without touching the cloud.
>
> *(Full five-integration inbox text in § Inbox 2026-08-14.)*

**Kickoff excerpts (verbatim 2026-09-10):** Coding G10 before G11+G9; P1 + PV + sockets (sockets deferred); poll 60 s / hi-res 7 d; scout now, z-wave picker → pipeline (**G17**); `11001` = sauna energy.

### Shipped summary

* Bridge `integrations/homewizard.py` (aiohttp Local API v2) + Admin toggle + health/auto-kill + soft enable / per-host status logs.
* Scout `helpers/homewizard_discovery.py` (`scan` / `pair` / `dump`).
* `config.yaml` `homewizard.device_map` for P1 `.56` + PV `.57` (`81001`–`820`, `81030`–`838`); gauges as `kind: host` history.
* Explorer Power filter; `11001` → **Sauna kWh meter**; `HOMEWIZARD_METRIC` Event Received → DEBUG.
* `core/config.py` injects `homewizard:` into compiled runtime config.

### Locked decisions (delivery pointer)

See kickoff table in git history / product doc — key locks: telemetry-only; `810xx`; entity prefixes `sensor.{power|energy|fluid}.homewizard.<slug>` + `sensor.homewizard.<slug>`; full reload only (no G6 row); whole-house = P1 not `11001`.

**Out of scope (G10):** Socket switching; G6 modal row; WebSocket; map UI (**G17**); **P1** history redesign.

### G10 DoD

- [x] Poll @60 s for selected `810xx`; Admin enable; history 7 d hi-res; `11001` Sauna label; scout kept
- [x] Pi smoke — **2026-09-10** (operator)
- [x] **Last DoD:** audit & update ALL `docs/**/*.md` (and root README) against shipped behavior — **2026-09-10**

---

## ✅ G17 — HomeWizard map UI (Shelly-style include) — **Done 2026-12-17**

**Letter:** **G17**. **Pipeline:** Done. Size **high**. **Close:** operator **2026-12-17**.  
**Product reference (canonical):** [`docs/integration_homewizard.md`](../integration_homewizard.md).

**Shipped summary:** Shelly-style include page (`/homewizardconfig.html`) writes `config_homewizard.auto.yaml` (MirrorExclude + StatsRepoPull). One-shot migrate from legacy `config.yaml` `homewizard.device_map`. Bridge starts whenever `homewizard:` exists; poll remaps from include `devices`. P1 + kWh/PV includable (`HWE-P1*`, `HWE-KWH*`, `SDM230*`, `SDM630*`). Scan: avahi-browse + subnet v1/v2 probe. Dynamic History meta. Full reload on save. Energy Sockets → **G17b**.

### Operator request (verbatim, 2026-09-10)

> give it a sequence, put in triage - and add to that same ship the possibility to add homewizard devices without having to hardcode them (or is this the case already?)

**Earlier G10 kickoff (verbatim, 2026-09-10):**
> proposal ok (helpers/homewizard_discovery.py, this is now) - in pipeline = z-wave style picker

### Operator request (verbatim, 2026-12-16)

> G17: Energy Socket switching (turning it on and off - shelly-style): not this phase and don't triage now
> Socket telemetry (power etc): fold into G17b
>
> yes: change triage for G17 and G17b

### Kickoff answers (verbatim, 2026-12-17)

> 1 shelly
> 2 move all automations out of config.yaml, so a new config_homewizard.auto.yaml (also adjust sync-tools)
> 3 on first load: migrate if present in config.yaml + draw up a new temp_code_to_remove.md with this migrator-code as a first item (there will be lots others, triage the searching for unused/temporary code and updatint this md as seperate phase, after G19
> 4 wait for g17b
> 5 in-page inclusion/pair + indication of status/pass/fail
> 6 shelly-style
> 7 full reload for now, fold the partly load into G6 (also for  shelly)
> 8 stay, keep - no reserved
> 9 yes

### Kickoff locks (2026-12-17)

| # | Topic | Lock |
|---|---|---|
| 1 | **Page** | Shelly-style include: `/homewizardconfig.html` + `/homewizard.js` (mirror `/shellyconfig.html` / `/shelly.js`). Scan + per-field include/exclude + friendly names + idxs. |
| 2 | **Persist** | New **`config_homewizard.auto.yaml`** owns the device/field map (UI-owned). Move HomeWizard **device_map** out of `config.yaml` (operator “automations” read as auto-mapped HW entries — **not** `automations.auto.yaml` rules). Sync: **MirrorExclude** + **StatsRepoPull** like `config_shelly.auto.yaml` (`helpers/wanos-sync.config.txt` + docs). |
| 3 | **Migrate** | On first load / first open of include path: if `config.yaml` still has `homewizard.device_map`, migrate into `config_homewizard.auto.yaml` and clear the YAML map from `config.yaml` (one-shot). Create **`docs/todo/temp_code_to_remove.md`** with this migrator as **item #1**. Ongoing hunt for unused/temp code → **P6** (after **G19**). |
| 4 | **Device filter** | **P1 + PV (kWh) only** this ship. Energy Sockets: wait for **G17b** (do not include / do not enable socket telemetry here). |
| 5 | **Pair / status** | In-page include **and** pair (button-press token flow). Clear **status / pass / fail** indication per host and per pair attempt. Tokens stay in `~/.config/wanos/homewizard_tokens.json` (not in repo). |
| 6 | **History** | Shelly-style **dynamic meta** from the include map (`_dynamic_meta` / `_series_meta` path) so History works without hand-editing `SENSOR_META` / waiting for phase **P1**. |
| 7 | **Reload** | Save → **full** `CONFIG_RELOAD` for now (Shelly same). Scoped / partial reload for HomeWizard **and** Shelly → fold into **G6** (see G6 fold-in note). |
| 8 | **IDX** | Band **`810xx`** stays. Next free idx; **untick keeps idx** (Shelly rule). **No** reserved holes for G17b. |
| 9 | **Admin entry** | System Commands → HomeWizard opens `/homewizardconfig.html` (Shelly pattern). |
| — | **WLW nginx** | Add `location =` for `/homewizardconfig.html` and `/homewizard.js` in be90 `wlw.nginx.gw.inc` (same as Shelly) — coordinate / document; product page must not 404 via portal. |
| — | **Bridge** | Keep G10 poll / health; remap from auto.yaml after reload. No bridge rewrite. |

### Out of scope (G17)

* Energy Socket **telemetry** → **G17b**
* Energy Socket **switching** — not triaged
* Scoped reload for HomeWizard/Shelly → **G6** (full reload until then)
* Phase **P1** series-config redesign
* HomeWizard-style power graphs (**C42**)
* Re-implement G10 poll bridge
* Broader unused-code hunt beyond listing the G17 migrator → **P6**

### G17 DoD

- [x] `/homewizardconfig.html` + JS: scan, pair (pass/fail), include fields, save
- [x] `config_homewizard.auto.yaml` + sync MirrorExclude / StatsRepoPull
- [x] One-shot migrate from `config.yaml` `homewizard.device_map`; strip YAML map after success
- [x] `docs/todo/temp_code_to_remove.md` created with migrator as item #1
- [x] Dynamic History meta (Shelly-style); idxs `810xx`; untick keeps idx
- [x] P1/PV only — no Energy Socket include
- [x] Full reload on save; Admin → HomeWizard entry; WLW nginx noted in product doc
- [x] Pi smoke — operator **2026-12-17** (include page live; bridge gate + SDM230 allow-list + avahi/sweep)
- [x] **Last DoD:** audit & update ALL `docs/**/*.md` (and root README) against shipped behavior — **2026-12-17**

**Page versions (close):** `homewizardconfig` **v3** · Admin **v26** · `wanos-shell.js` **v26**.

---

## ✅ G17b — HomeWizard Energy Socket telemetry — **Done 2026-12-17**

**Letter:** **G17b**. **Pipeline:** Done. Size **mid**. **Close:** operator **2026-12-17**.  
**Product reference (canonical):** [`docs/integration_homewizard.md`](../integration_homewizard.md).

**Shipped summary:** Energy Sockets (`HWE-SKT*`) includable on the same HomeWizard page. Pair = HTTP Local API probe (`/api` and/or `/api/v1/data`) — no button, no token. Device slot stores `api: v1`. Bridge polls `http://<host>/api/v1/data`; v1 hosts count in health. All numeric v1 fields offered; idxs stay in `810xx`. Switching still out of scope.

### Operator request (verbatim, 2026-12-16)

> G17: Energy Socket switching (turning it on and off - shelly-style): not this phase and don't triage now
> Socket telemetry (power etc): fold into G17b
>
> yes: change triage for G17 and G17b

### Operator request (verbatim, 2026-12-17)

> Local API is already enabled - when "pair" for a v1 device: run that /api url to "pair" - close G17 and kickoff G17b now

### Kickoff answers (verbatim, 2026-12-17)

> 1: both, whatever works
> 2: all available can be included
> 3: keep
> 4: yes
> 5: yes
> 6: yes

### Verified facts (kickoff)

* Site Energy Sockets (`.20` / `.49` / `.50`) scan as **API v1** (`HWE-SKT`); Local API already enabled in the HomeWizard app.
* V1 has **no bearer token**; button-press `POST /api/user` is v2-only and does not apply.
* G17 include page + `config_homewizard.auto.yaml` + `810xx` band already ship; sockets were intentionally blocked in `product_allowed`.

### Kickoff locks (2026-12-17)

| # | Topic | Lock |
|---|---|---|
| 1 | **API** | **v1** for Energy Sockets this ship (site devices are v1-only today). |
| 2 | **Pair (v1)** | **No button / no token.** Pair = successful Local API probe over HTTP: try **`/api`** and/or **`/api/v1/data`** — whichever works (pass if either succeeds). Pass → mark paired/ready; fail → clear fail status. |
| 3 | **Fields** | Offer **all** keys available from the v1 data payload for include (operator picks which to tick). |
| 4 | **UI** | Same `/homewizardconfig.html` — allow `HWE-SKT*` include; do not invent a second page. |
| 5 | **IDX** | Continue band **`810xx`** (next free; untick keeps idx). |
| 6 | **Persist** | Store **`api: v1`** (or equivalent) on the device slot in `config_homewizard.auto.yaml` so poll knows v1 vs v2. |
| 7 | **Poll / health** | Same `poll_secs` loop with a **v1 HTTP** branch (no token). V1 hosts **count** toward `homewizard_connected` like v2. |
| 8 | **History** | Same **dynamic-meta** path as G17 (power/energy types from include rows). |
| 9 | **Switching** | **Out** — not triaged. |
| — | **Reload** | Full `CONFIG_RELOAD` on save until **G6** scoped HomeWizard row. |

### Out of scope (G17b)

* Energy Socket **switching** (on/off) — not triaged
* Replacing the G17 include page
* Phase **P1** series-config redesign
* HomeWizard-style power graphs (**C42**)
* Forcing v2 firmware / v2 button pair on sockets

### G17b DoD

- [x] `HWE-SKT*` includable on the existing include page
- [x] v1 Pair = Local API `/api` and/or `/api/v1/data` probe (pass/fail); no token file required for sockets
- [x] All numeric v1 data keys offered; curated by tick; `api: v1` persisted on device slot
- [x] Bridge polls included socket fields over v1 HTTP; v1 hosts in health; Explorer/History via dynamic meta
- [x] Idx `810xx`; full reload on save (scoped → **G6**)
- [x] Pi smoke — operator **2026-12-17** (close)
- [x] **Last DoD:** audit & update ALL `docs/**/*.md` (and root README) against shipped behavior — **2026-12-17**

**Page versions (close):** `homewizardconfig` **v4** · Admin / shell **v27**.

---

## 📋 G11 — Samsung SmartThings / Airco 🔜 TODO — kickoff **locked 2026-08-20**

**Origin:** operator inbox **2026-08-14**; kickoff Q&A **2026-08-20**. **1st of 5** (operator moved ahead of G9/G10). Own ship.

**Operator request (verbatim 2026-08-14):**
> - 5 integrations, each to be done seperately, not in the same code run - but in this order
>
> ❄️ Samsung Airco (Climate Control)
> The Library: python-smartthings
> How it works: Modern Samsung residential HVAC systems channel telemetry entirely through the SmartThings Cloud API. This library uses a REST client with bearer tokens to manage setpoints, blade adjustments, and power flags. Note: If you have an older generation unit (pre-2018), community libraries like samsungrac can handle direct local token handshakes over TCP port 8888 or 2878.

**Operator kickoff (verbatim 2026-08-20):**
> kickoff G11 - Samsung Smartthings integration - currently I only have 1 device there: an airco unit
>
> Q1: move G11 before G9
> Q3: power: setpoint, hvac mode, temp & humidity
> Q4: C (ON/OFF + mode + setpoint)
> Q5: 810xx is ok
> Q6: A - is it possible to track power consumption as well? (currently in Watt & total in kWh)?
> Q7: yes, all integrations should have their own checkbox
> Q8: don't have it yet, guide me how to create this

**Playbook:** follow [`docs/integration-playbook.md`](../integration-playbook.md); this stub is G11-only.

### Locked decisions (2026-08-20)

| Topic | Decision |
|---|---|
| **Sequence** | **G11 first** among G9–G13 (operator override **2026-08-20**). Still one ship; not bundled with G9/G10. |
| **Devices in scope** | **1** SmartThings device today: Samsung **airco / climate** unit. |
| **Protocol** | **SmartThings Cloud REST API** only. **`samsungrac` / local TCP — out of scope.** |
| **Library** | **`pysmartthings`** (PyPI; inbox “python-smartthings” = informal name). Pin to **last release compatible with Pi Python** at implement (v4.x requires **3.13+**; v3.7.x requires **3.12+** — confirm Pi venv before pin). **Fallback:** thin **`aiohttp`** client against public REST if no compatible wheel. |
| **Auth — production** | **OAuth 2.0 refresh-token flow** (SmartThings-recommended for ongoing access). Tokens in **`.env`** / home pack — not git. |
| **Auth — discovery** | **PAT** acceptable for **initial device/capability discovery only** (see § PAT guide below). New PATs expire in **24 h** — not a production credential. |
| **IDX band** | **TBD at G11 implement / re-kickoff** — **not** `810xx` (`810xx` = HomeWizard / **G10**; see `config.yaml`). Pick an unused free band then. |
| **Entity prefix** | **`climate.samsung.<slug>`** (from display name via registry birth). |
| **Bridge kind** | **Mixed / commandable climate** — C18 applies to outbound power / mode / setpoint commands. |
| **Commandable** | **Power** on/off · **cooling setpoint** (16–30 °C) · **HVAC mode** (`cool` / `dry` / `wind` / `auto` / `heat`) |
| **Read-only telemetry** | **Current temp** · **humidity** · **instant W** · **cumulative energy (Wh→kWh)** |
| **Power consumption** | **Yes** — `powerConsumptionReport.powerConsumption`: `power` (W) + `energy` / `persistedEnergy` (Wh). Track on the **chosen** climate idx + sensor history. |
| **Explorer Control** | **Option C:** ON/OFF + **HVAC mode selector** + **setpoint** control. Show current temp / humidity as read-only alongside controls. |
| **History** | **Yes** — at minimum **ON/OFF**; plus **setpoint**, **mode**, **temp**, **humidity** when present; plus **W / kWh** if device exposes them. |
| **Blockly** | Existing **`HUB_STATE_CHANGED`** pickers for ON/OFF / level where applicable; **no new block types** in G11 unless implement discovers a gap (assess then — default: metadata-only appearance). |
| **Log tag** | **`[Samsung]`** |
| **G6 scoped reload** | **Yes** — scope id **`samsung`**. Adds **row 13+** to G6 modal catalog when G6 ships (or ships with G11 if G6 lands first). Recycles Samsung bridge (stop → remap → poll restart). Scope alert row: `🔄 Reloading Samsung SmartThings…` / `🟢 Samsung SmartThings reloaded.` / `ERROR: Samsung SmartThings reload failed: …`. Full reload also recycles. |
| **Force policy** | **Ask at implement** — default **no force** until kickoff follow-up; do not copy Epson OFF-only silently. |
| **Product type (D1)** | **`climate`** — intrinsic read-only on Timers & types. |

### C18 success / fail row (locked at kickoff — implement against chosen library)

| Integration | Success | Fail |
|---|---|---|
| **Samsung SmartThings** | REST command **`POST /v1/devices/{id}/commands`** returns **HTTP 2xx** (body not parsed beyond status) | Non-2xx; exception; no device id / no session / empty payload; integration disabled |

Echo `origin: "samsung"` in `_INBOUND_ORIGINS`. Silent skip = fail.

### PAT guide (discovery only — operator **2026-08-20**)

Use a PAT to discover device id + capabilities before OAuth wiring. **Do not** rely on PAT for production WanOS.

1. Open **[https://account.smartthings.com/tokens](https://account.smartthings.com/tokens)** and sign in with your **Samsung account** (same account as the SmartThings app).
2. Click **Generate new token**.
3. **Name:** e.g. `WanOS discovery` (any label).
4. **Authorized scopes** — minimum for discovery:
   - **`r:devices:*`** — list devices + read status
   - **`w:devices:*`** — send test commands (optional for discovery smoke)
   - **`r:locations:*`** — list locations (needed to find device location)
5. Click **Generate Token**.
6. **Copy the token immediately** — it is shown **once only**. Store in Pi `.env` as e.g. `SMARTTHINGS_PAT=…` (never commit).
7. **Expiry:** newly issued PATs are valid **24 hours**. Use for discovery / Pi smoke only; production ship uses **OAuth refresh** (G11 implement).

**Quick discovery curl** (replace `{PAT}` and `{DEVICE_ID}` after listing devices):

```bash
curl -s -H "Authorization: Bearer {PAT}" https://api.smartthings.com/v1/devices
curl -s -H "Authorization: Bearer {PAT}" https://api.smartthings.com/v1/devices/{DEVICE_ID}/status
```

Second call reveals capabilities (temperature, humidity, switch, thermostatMode, thermostatSetpoint, powerMeter, etc.) — locks power-consumption answer for your unit.

### Device discovery (Pi PAT, **2026-08-20** — verified)

**Airco (G11 in-scope):**

| Field | Value |
|---|---|
| **deviceId** | `dc46cc64-2654-06d9-5e06-c4203668aa64` |
| **label** | `buro-cinema` |
| **name** | Samsung Room A/C |
| **type** | OCF · `AirConditioner` · presentation `DA-AC-RAC-000003` |
| **locationId** | `a42f8c0e-c3d4-46da-a82e-62d528aaa226` |
| **executionContext** | `CLOUD` |

**Capabilities relevant to locked G11 scope (main component):**

| Capability | Role |
|---|---|
| `switch` | Power on/off |
| `airConditionerMode` | HVAC mode (Samsung AC — not generic `thermostatMode`) |
| `thermostatCoolingSetpoint` | Target setpoint |
| `temperatureMeasurement` | Current temp |
| `relativeHumidityMeasurement` | Humidity |
| `powerConsumptionReport` | **Power present** — unlocks W / energy history (parse at status poll) |

**Also on device (out of G11 v1 command scope unless operator expands later):** `airConditionerFanMode`, `fanOscillationMode`, air-quality/dust/odor sensors, `audioVolume`, filters, SPI/optional modes, etc.

**Second account device (not G11):** Siemens dishwasher `Afwasmachien` (`deviceId` `e40db3c2-727e-4ce6-8739-844c32798418`) — **G13 / HomeConnect** territory. Do **not** bridge in G11.

**Status poll (Pi PAT, `info.log` **2026-08-20** — verified):**

| Attribute | Live value | Notes |
|---|---|---|
| **Power** | `switch` = **off** | Command: `on` / `off` |
| **Mode** | `airConditionerMode` = **cool** | Supported: **`cool` · `dry` · `wind` · `auto` · `heat`** (`availableAcModes` was null — use `supportedAcModes`) |
| **Setpoint** | `coolingSetpoint` = **23 °C** | Range **16–30 °C** via `custom.thermostatSetpointControl` |
| **Temp** | **23 °C** | `temperatureMeasurement` |
| **Humidity** | **52 %** | `relativeHumidityMeasurement` |
| **Instant power** | **`power` = 0 W** | Expected while OFF |
| **Cumulative energy** | **`energy` = 769530** | SmartThings convention = **Wh** → **769.53 kWh**; also `persistedEnergy` = 769530. Map both W + kWh into WanOS history. |

**Also live (out of G11 v1 command scope unless expanded later):** fan `auto` (modes: auto/low/medium/high/turbo); oscillation `horizontal`; optional mode `off` (incl. windFree / sleep / quiet / …).

**Disabled capabilities** (ignore for ship): air quality / dust / odor sensors, SPI, remote-control status, DRLC, several filter extras — listed under `custom.disabledCapabilities`.

### Open at implement (not blockers for kickoff)

* **IDX band + concrete idx** for `buro-cinema` — lock at implement / re-kickoff (**not** `810xx`).
* Pi Python version → **`pysmartthings` pin** vs aiohttp fallback.
* OAuth client registration (SmartThings developer workspace) — step-by-step in `docs/integration_samsung.md` at ship.
* Confirm energy unit display (Wh → kWh) in Explorer History / Control readouts.
* Poll interval default (propose in config YAML comment at implement).
* Stale cloud reads (CLOUD OCF RAC — monitor on Pi smoke; `reportStateRealtime` is **disabled** on this unit).

**G11 DoD:** One Samsung airco (`buro-cinema`, **idx TBD**) live on Pi via SmartThings Cloud; Explorer ON/mode/setpoint + temp/humidity; history for ON/OFF + climate attrs + **power W + energy kWh from `powerConsumptionReport`**; C18 on commands; Admin enable + `[Samsung]` logs; G6 scope **`samsung`** (handler + alerts; modal row when G6 ships); OAuth refresh for ongoing auth; no `samsungrac`; dishwasher not in this ship. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## ❌ G12 — SMA solar inverters — Cancelled 2026-12-16

**Letter:** **G12**. **Pipeline:** Done (cancelled). Size **high**.

### Operator request (verbatim, 2026-12-16)

> cancel G12, that is W1 in homepower: check & confirm
>
> 1: cancel, indeed superseded by W1

**Assess:** WanOS **G12** was a native SMA bridge (`pysma` / Modbus) in WanOS. Homepower **W1** is Power → WanOS push/display — not the same ship. Operator lock: **no native SMA in WanOS**; solar/production enters via Homepower **W1**.

**Original inbox (verbatim, 2026-08-14):** SMA Sunny Boy / Tripower via `pysma` or `pymodbus` — superseded, not shipping.

**Out of scope forever unless re-triaged:** WanOS-local SMA poll bridge.

---

## 📋 G13 — HomeConnect (Bosch / Siemens / Neff) 🔜 TODO

**Origin:** operator inbox **2026-08-14**. **5th of 5** (G12 cancelled). Own ship. After **G9**.

**Operator request (verbatim):**
> - 5 integrations, each to be done seperately, not in the same code run - but in this order
>
> 🍳 HomeConnect (Bosch / Siemens / Neff Appliances)
> The Library: homeconnect or aiohomeconnect
> How it works: This library interfaces with the official BSH Home Connect REST API. It establishes a local Server-Sent Events (SSE) stream connected to their cloud servers, allowing your Python code to listen for real-time oven temperatures, dishwasher states, or laundry cycle updates.
>
> *(Full five-integration inbox text in § Inbox 2026-08-14.)*

**Intent:** BSH cloud REST + SSE — oven / dishwasher / laundry cycle state (which appliances = **G13 kickoff**, not now).

**Playbook:** follow [`docs/integration-playbook.md`](../integration-playbook.md); this stub is G13-only.

**Library:** `homeconnect` | `aiohomeconnect` — **in-scope of G13 kickoff** (not now).

**G13 DoD:** HomeConnect appliances in WanOS on Pi; own ship. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## ✅ G16 — LG webOS TV power / remote — **Done 2026-08-27**

**Letter:** **G16**. **Pipeline:** Done. Size **high**. **Pi smoke:** ✅ **2026-08-27**. **Not C28** (TV browser skins).

**Product reference:** [`docs/integration_lg.md`](../integration_lg.md) — config, C18, adaptive poll, commanded-OFF latch (**G20**), Blockly catalog, key path, G6 scope `lg`.

**Operator request (verbatim):**
> I have an LG TV - can I integrate this? I want to see when its on and off and turn it on and off remotely - which other options are there? what are the best libraries for this, if needed? triage as G16

### Shipped summary

| Piece | Where |
|---|---|
| Bridge | `integrations/lg.py` — WOL ON, SSAP OFF, app launch, adaptive poll, C18 listener |
| Config / entity | `config.yaml` `lg:`; idx **62001** / `switch.lg_tv` / band **620xx** |
| UI | Admin enable-at-boot; Explorer power only; Blockly ON + `app` (no FORCE_*) |
| Scout | `helpers/lg_webos_power.py`; key `~/.config/wanos/lg_webos_client_keys.json` |
| Deps | `pywebostv`, `wakeonlan` |
| G6 | scope id **`lg`** (handler + alerts); full reload also refreshes |

### Locked (delivery record)

| Topic | Lock |
|---|---|
| **Library** | `pywebostv` + WOL (Pi **3.9**) |
| **Health vs power** | `lg_connected` ≠ TV ON/OFF |
| **App while OFF** | ON+app → WOL then launch; app-only while OFF → fail |
| **App history** | No |
| **Log tag** | `[LG]` |

**Out of scope (unchanged):** **C28**; Explorer app picker; volume/inputs; other brands; HDMI-CEC.

### G16 DoD

- [x] Pi smoke: Admin enable-at-boot + disableable; adaptive poll; remote on/off; Blockly app launch; no app history; `[LG]` logs; C18 as locked
- [x] Last DoD: product docs + playbook/reference/README audited against shipped behavior

---

## ✅ G14 — Manual enable UX + disable-bell READY + Z-Wave glyph — **Done 2026-11-14**

**Letter:** **G14**. **Pipeline:** Done. Size **mid**. **Close-out:** operator **close phase** **2026-11-14**.

**Product reference:** [`reference.md`](../reference.md) (alert_manager / Admin status) · [`integration_zwave.md`](../integration_zwave.md) §7 · [`integration_sonos.md`](../integration_sonos.md) §6 · [`integration-playbook.md`](../integration-playbook.md) checklist · [`integration_waterlink.md`](../integration_waterlink.md) Admin row.

### Shipped summary

| Piece | What |
|---|---|
| **Status** | Admin: **OFFLINE** / **READY, DISABLED** / **LIVE** (all auto-kill integrations + LCD) |
| **Bell** | Disable alerts tagged `integration` + `kind=integration_disabled`; live green **READY, DISABLED** chip; enable → **turned ON** success bell |
| **Policy** | Auto-kill disable stays automatic; post-fault re-enable **manual**; Z-Wave early boot-arm (&lt;120s) only |
| **Glyph** | Z-Wave auto-kill prefix viewable `🔌` |

**Out of scope (unchanged):** G8 boot STARTING/ARMING (reconcile later); G6; NVM persist of enable flags.

**G14 DoD:**

- [x] Locked table shipped
- [x] Pi smoke / operator close **2026-11-14**
- [x] Last DoD docs audit **2026-11-14**

**Admin cache (ship):** page **v22**; `wanos-shell.js?v=23`, `app.js?v=3.58`.

---

## ✅ G15 — Evening twilight cross-day orphan ON — **Done 2026-08-22**

**Letter:** **G15**. **Pipeline:** Done. Size **mid**. **Pi smoke:** ✅ **2026-08-22**.

### Scope expansion (operator **2026-08-22** — one deploy)

G15 letter = env scheduler + OWM + sweeper/timer hardening. **Same ship** also included:

| Item | Letter | What |
|---|---|---|
| Sunrise/sunset chrome | **C27** | Admin General Diagnostics first row; Explorer **ℹ** popover (HH:MM + relative) |
| Planned Automations timeline | *(Admin UX)* | Wider pane; **`Scene: {catalog name}`** rows; env timers store catalog names in `timer_handlers` |

**C27** remains its own phase file for spec/DoD; closed **with** G15 Pi smoke, not a separate deploy.

### Shipped (code)

| # | Change | File(s) |
|---|---|---|
| **1** | Same-day evening window guard (`local_date(sunset) == today`) | `logic/environment_scheduler.py` |
| **2** | OWM `need_sun` on calendar date rollover (any hour) | `integrations/open_weather.py` |
| **3** | Sweeper sunset/sunrise date guard + **INFO** twilight/blinds logs | `core/event_handlers/system_handlers.py` |
| **4** | Same-day morning window guard | `logic/environment_scheduler.py` |
| **5** | Stale `env_*` timer skip + WARNING on fire | `logic/timers.py`, `core/state_manager.py`, `EnvironmentScheduler.env_timer_fire_stale` |
| **6** | `[Automation] Rule "…" fired (trigger: …)` INFO | `logic/automation_rules.py` |
| **7** | Z-Wave Command Sent includes payload `origin` | `integrations/zwave.py` |
| **8** | Flat event-gate branch safety: skip fire when catalog event did not wake | `logic/automation_rules.py` |
| **9** | Planned Automations: catalog scene names + timeline layout | `core/event_handlers/timer_handlers.py`, `frontend/app.js`, `frontend/admin.html` |
| **10** | **C27** — sun cycle Admin + Explorer ℹ popover | `frontend/app.js`, `frontend/admin.html`, `frontend/wanos-shell.js` |

Docs: [`env-schedule-and-system-events.md`](../env-schedule-and-system-events.md) (G15 guards + OWM rollover + sweeper/timer notes). **C27** → [`phaseC-shell.md`](phaseC-shell.md) § C27.

### Retrospective classification (pre-ship Pi logs — unchanged)

| When | Class | Cause |
|---|---|---|
| Aug 20 00:29 tuin ON | **Env bug (A)** | Cross-day evening window + automation path |
| Aug 18 04:29 | **Unconfirmed** | Not explained by cross-day alone — monitor with new audit logs |
| Aug 17 19:15, Aug 18 23:12, Aug 19 17:44/20:39, Aug 20 19:47/00:48, Aug 21 06:47/06:54 | **Manual / side-effect** | Living MANUAL/ZWAVE, MANUAL ALL OFF, or post-off re-ON — not G15 env timer |

Re-grep on Pi after deploy:

```bash
grep -E "72005|zwave\.tuin|SUNSET|EVENING_OFF|SUNRISE|env_twi|\[Sweeper\]|\[Automation\]|\[ACTION\].*Evening|Command Sent.*tuin|\[Timer\] Skipping stale" /var/log/wanos/wanos.log
```

### G15 DoD

- [x] Same-day evening + morning window guards; `/api/state` env schedule fields null/inactive across midnight until today’s sun known
- [x] OWM sun refresh on date rollover (verify log line before 03:00 after midnight on Pi)
- [x] Sweeper INFO logs + no `SUNSET_TRIGGER` when sunset date ≠ today
- [x] Stale env timer skip + WARNING
- [x] `[Automation] Rule … fired` + Z-Wave `origin` on Command Sent
- [x] Pi smoke: normal sunset ON + 23:00 OFF unchanged; no tuin ON in 00:00–03:00 dead zone — **2026-08-22**
- [x] Retrospective grep note in phase doc (table above)
- [x] **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

**Evidence artifacts:** [`docs/capture.log`](../capture.log), [`docs/capture2.log`](../capture2.log) — optional remove from repo; offline archive OK.

---

## 📋 G15 — spec archive (kickoff **2026-08-22**)

### Operator requests (verbatim)

> Tuinlichten (idx **72005** / `zwave.tuin`) — wrong AUTOMATION ON times  
> *(2026-08-22 — IWHW / Pi log investigation)*

> Normal: ON ~sunset via **Evening lights on** (`SUNSET_TRIGGER`); OFF 23:00 via **Evening lights off**.  
> Anomaly examples: 2026-08-18 04:29, 2026-08-20 00:29 ON + 00:48 OFF, 2026-08-21 06:47 ON, etc.

> capture.log + capture2.log in docs — analyse further  
> *(2026-08-22)*

### Verified facts (Pi log — `docs/capture2.log`)

**Grep:** `72005|zwave\.tuin|SUNSET|EVENING_OFF|env_twi|TIMER_|sweeper|Evening lights`

| Pattern | Finding |
|---|---|
| Healthy sunset ON | `[SUNSET_TRIGGER]` → tuin ON within ~2 s (Aug 10–16, 19, 21) |
| Healthy evening OFF | `[EVENING_OFF_TRIGGER]` 23:00:00 → tuin OFF within ~1 s (Aug 13, 18, 19) |
| **Anomaly ON** (no SUNSET/EVENING_OFF in prior 60 s) | Aug 17 19:15, Aug 18 04:29, Aug 18 23:12, Aug 19 17:44, Aug 20 00:29, Aug 20 19:47, Aug 21 06:47 |
| Sweeper | **Zero** lines at INFO (skip path is DEBUG only) |
| `env_twi` TIMER_SCHEDULED | Many Aug 3–7; **none** Aug 19–21 (only `SUNRISE_SUNSET_UPDATE` at 03:00) |
| Aug 17 | Same-day `"Evening lights on"` rule edits (12:23–12:31) before 19:15 ON |

**Strong cross-day case — Aug 20 00:29:**

```text
Aug 19 20:57:16  SUNSET_TRIGGER  →  tuin ON (normal)
Aug 19 23:00:01  EVENING_OFF     →  tuin OFF (normal)
Aug 20 00:29:59  tuin ON         →  NO trigger in log
Aug 20 03:00:01  SUNRISE_SUNSET_UPDATE (Aug 20 sun times)
Aug 20 20:55:14  SUNSET_TRIGGER  →  tuin already ON since 19:47 — no second ON logged
```

Between 23:00 and 03:00, `sns.sunset_unix` still holds **Aug 19** sunset while `evening_off_time` resolves to **Aug 20** 23:00 → evening window spans midnight.

**Aug 18 04:29:** orphan ON with no trigger. Aug 18 03:00 sun refresh **did** run — cross-day window with **fresh Aug 18** sunset (20:59) would **not** include 04:29. **Not fully explained** by cross-day math alone (see open questions).

**Aug 18 23:12:** ON **12 min after** 23:00 EVENING_OFF — re-ON after scheduled off (manual / other rule / not env timer).

**Aug 21 06:47 / 06:54:** 7-minute ON/OFF burst at sunrise — not sunset-related.

### Root cause (code — verified)

**Evening window assembly** — [`logic/environment_scheduler.py`](../logic/environment_scheduler.py):

```python
twi_eve_on = sns.sunset_unix                    # OWM unix — date of last refresh
twi_eve_off = _get_unix_for_today("23:00")      # always TODAY's clock
```

After midnight until OWM daily refresh (`sun_refresh_hour`, default **03:00** — [`integrations/open_weather.py`](../integrations/open_weather.py)):

- `sunset_unix` = **yesterday’s** sunset timestamp
- `twi_eve_off` = **today’s** 23:00
- Stored window `[yesterday sunset, today 23:00)` treats **00:00–~03:00** as “evening”

**Sweeper alignment** — [`core/event_handlers/system_handlers.py`](../core/event_handlers/system_handlers.py) § `handle_system_sweep_requested`:

- If `now` in evening window → dispatch `SUNSET_TRIGGER` (would log at INFO)
- Skipped when uptime &lt; 180 s or passive sweep (`network_recovery`, `config_reload`)

**Past-deadline timers** — [`logic/timers.py`](../logic/timers.py): `sleep_duration = max(0, deadline - now)` → immediate fire.

**OWM sun refresh gate** — [`integrations/open_weather.py`](../integrations/open_weather.py): `need_sun = force_sun or (last_sun_refresh_date != today and hour >= sun_hour)` — **no refresh on calendar rollover before 03:00**.

### Anomaly buckets (kickoff lock **2026-08-22**)

| Bucket | Examples | Assessment |
|---|---|---|
| **A — Cross-day window** | Aug 20 00:29 | **Confirmed.** Stale `sunset_unix` + today `23:00` → false evening 00:00–03:00. [`docs/capture.log`](../capture.log) shows full **Evening lights on** batch (tuin + kerst RFX) at 00:29:59 — automation path, not tuin-only manual. |
| **B — Orphan without adjacent SUNSET line** | Aug 20 00:29, Aug 18 04:29 | **In scope — investigate.** Code: tuin ON is only in **Evening lights on** / **ALL OFF gv** (OFF only) in [`automations.auto.yaml`](../automations.auto.yaml). ON requires `SUNSET_TRIGGER` (UUID `bd0413be-…`). Missing `Event Received [SUNSET_TRIGGER]` in grep slice ≠ proof rule did not run (sweeper/timing/grep gap). **`[ACTION]` automation audit lines not in capture2 grep** — add logging + retrospective Pi grep. |
| **C — Post-off / daytime / morning** | Aug 17 19:15, Aug 18 23:12, Aug 19 17:44/20:39, Aug 20 19:47/00:48, Aug 21 06:47/06:54 | **In scope — investigate** (operator **2026-08-22**). Aug 17 correlates with rule edits; Aug 18 23:12 = re-ON after EVENING_OFF; Aug 21 = 7 min ON/OFF burst ~sunrise. |

**Code constraint (verified):** only **Evening lights on** can command tuin ON. Any tuin ON is either that rule (needs bus sunset event) or **direct** Explorer/API/`HUB_STATE_CHANGED` manual path (logs `[Z-Wave] Command Sent` only).

**capture2 grep caveat:** pattern includes `zwave.tuin` but **not** kerst RFX — Aug 20 00:29 full batch visible only in [`docs/capture.log`](../capture.log).

### Locked decisions (operator **2026-08-22**)

| # | Topic | Lock |
|---|---|---|
| **1** | **Scope** | Ship fixes **1–4** **and** bucket **B** investigation (logging + retrospective grep + stale env-timer hardening). |
| **2** | **Aug 18 23:12 / Aug 21 06:47** | **Investigate in G15** — not dismissed as manual; add audit trail to classify on next occurrence and re-grep Pi around those timestamps. |
| **3** | **Sweeper logs** | **Yes** — INFO when twilight/blinds alignment runs, skips, or dispatches (`[Sweeper] …`). |
| **4** | **Morning window** | Apply **same calendar-day guard** to morning twilight (`twi_morn_on` clock + `twi_morn_off` sunrise) — mirror evening fix. |
| **5** | **Stale env timers** | On `env_twi_*` / `env_blinds_*` fire: if deadline local date ≠ today (or sunset date mismatch for eve_on), **skip fire** + WARNING log. |
| **6** | **Automation audit** | INFO when a schedule-edge rule fires: `[Automation] Rule "{name}" fired (trigger: {legacy_name})` — before actions (uses `automation_logger`). |
| **7** | **Z-Wave log origin** | Extend `[Z-Wave] Command Sent` line with payload `origin` when present (`AUTOMATION` / `MANUAL` / `TIMER` / …). |

### Proposed fix (locked for implement)

| # | Change | File(s) |
|---|---|---|
| **1** | Same-day evening window guard | `environment_scheduler.py` |
| **2** | OWM `need_sun` on calendar rollover (any hour) | `open_weather.py` |
| **3** | Sweeper sunset date guard + **INFO** twilight/blinds alignment logs | `system_handlers.py` |
| **4** | Same-day morning window guard | `environment_scheduler.py` |
| **5** | Stale env timer skip on fire | `logic/timers.py` and/or timer dispatch path |
| **6** | Rule-fired INFO audit | `logic/automation_rules.py` |
| **7** | Z-Wave command origin in log line | `integrations/zwave.py` (and peers if same pattern) |

**Not in G15:** G4 One Call; B15 demote schedule edges; ~~B11 multi-flow merge~~ (**B11** cancelled **2026-08-22**).

*(DoD + shipped summary — see § G15 Done above.)*

---

## 📋 G18 — bugfix: `zwave.vent.badk_1e` OFF not sent 🔜 TODO

**Letter:** **G18**. **Sequence** (see [`pipeline.md`](pipeline.md)). **Affinity:** Integrations (Z-Wave command path). Size **mid**.

**Operator request (verbatim, 2026-09-15):**

> bugfix:
> 2026-09-09 15:45:54.845 | ERROR    | ERROR: Command failed: zwave.vent.badk_1e (badk 1e ventilatie, idx 71034) → OFF not sent (unmapped, disabled, or empty payload)

### Placement notes (not full kickoff)

* **Symptom:** command path rejects OFF for bathroom 1e vent with “unmapped, disabled, or empty payload”.
* **Distinct from:** **B14** part 1 `90001` min-runtime deferral (different message / gate — confirm at kickoff that this is not that path).
* **Surface:** Z-Wave outbound mapping / payload for OFF on `zwave.vent.badk_1e` (idx **71034** per log).

**Out of scope (this triage):** bathroom climate rule redesign (**B5** / **B14b**); other vents unless same root cause.

**G18 DoD (stub):** OFF for `zwave.vent.badk_1e` sends when mapped/enabled; error path honest if truly unmapped; Pi smoke. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## 📋 G19 — assess: empty `wanos_iwhw.log` (Grok claim) 🔜 TODO (hold)

**Letter:** **G19**. **Sequence** (see [`pipeline.md`](pipeline.md)) — **after** the bugfix block (**2026-12-16**); not a confirmed `bugfix:` until assess. **Affinity:** Integrations / core logging (IWHW ledger). Size **mid**. **Status:** **hold** — evaluate only; **do not** implement in this triage.

**Operator request (verbatim, 2026-09-15):**

> ## a question was asked to Grok: "no entries appear in /var/log/wanos/wanos_iwhw.log - find out why"
> ## answer below: don't check this now, put in triage to evaluate this
> **Root cause: `self.iwhw_logger` does not exist.**
> In `core/state_manager.py` the IWHW ledger write uses an instance attribute that was never created:
> ```python
> self.iwhw_logger.bind(prefix=prefix, name=name).info(f"| {new_bin}{origin_str}")
> ```
> `iwhw_logger` is only imported as a module-level global:
> ```python
> from .logger import WanosLogger, iwhw_logger
> ```
> and is never assigned to `self` in `StateManager.__init__` (only `self.logger` is set).
> ### What happens at runtime
> 1. A device state change that should produce an IWHW entry reaches the logging block.
> 2. `AttributeError: 'StateManager' object has no attribute 'iwhw_logger'` is raised.
> 3. The exception is caught by the outer handler in `_process_events`:
> ```python
> except Exception as e:
>     await self.logger.error(f"Error handling event {event.type.value}: {e}")
> ```
> 4. Nothing is written to `/var/log/wanos/wanos_iwhw.log`.
> Scene logging works because it correctly uses the global:
> ```python
> iwhw_logger.bind(prefix="SCENE", name=scene.get("name")).info("")
> ```
> ### Logger setup itself is fine
> In `core/logger.py` the sink is correctly registered:
> ```python
> sys_logger.add(
>     f"{log_dir}/wanos_iwhw.log",
>     ...
>     filter=lambda record: record["extra"].get("iwhw", False)
> )
> ```
> and `iwhw_logger = sys_logger.bind(iwhw=True)` is correct. The problem is purely the call site.
> ### Fix
> Change the device-transition line to use the imported global:
> ```python
> iwhw_logger.bind(prefix=prefix, name=name).info(f"| {new_bin}{origin_str}")
> ```
> (or assign `self.iwhw_logger = iwhw_logger` in `__init__` and keep the existing call).
> ### Secondary issue
> Immediately after the IWHW block the event handler is invoked a **second** time:
> ```python
> handler = EVENT_ROUTERS.get(event_name)
> if handler:
>     ch, dom = await handler(event, self)
>     ...
> ```
> The first invocation already ran a few lines earlier. That duplicate call should be removed; it can cause double side-effects and is unrelated to the missing log entries but worth cleaning up at the same time.

### Placement notes (not full kickoff)

* **Intent:** **evaluate** Grok’s root-cause + secondary duplicate-handler claim against live code/logs — **do not** code until that assess + implement command.
* **Related:** **G7** (log tag prefixes) is separate; do not fold silently.
* **Out of scope (this triage):** implementing the proposed one-liner or removing the duplicate handler.

**G19 DoD (stub):** Written assess: confirm or refute `self.iwhw_logger` / duplicate `EVENT_ROUTERS` claims; recommended fix (or close as already fixed). **No code** until implement. **Last DoD (only if a later ship lands):** audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.

---

## ✅ G20 — bugfix: LG web OFF → hub ON bounce — **Done 2026-09-22**

**Letter:** **G20**. **Pipeline:** Done. Size **mid**. **Close-out:** **2026-09-22** (operator). Post-**G16**.

**Product reference:** [`docs/integration_lg.md`](../integration_lg.md) — commanded-OFF latch; also [`docs/reference.md`](../reference.md) · [`docs/integration-playbook.md`](../integration-playbook.md) C18 LG row.

**Operator request (verbatim, 2026-09-22):**

> yesterday evening LG was ON - I turned it OFF via the web interface but it turned ON back automatically -- see log:
> *(OFF → Rule "TV ON" wake → ON loop)*
>
> triage G-bugfix
> implement C now

### Shipped summary

| Piece | Where |
|---|---|
| Root cause | SSAP TCP open = ON; after `power_off`, fast poll bounced hub ON (Instant On / network standby) |
| Fix **C** | `integrations/lg.py` — commanded-OFF latch: suppress poll→ON while SSAP open; clear on SSAP close or WanOS ON |
| Logs | `[LG] OFF latch armed` / `SSAP still open` / `cleared (…)` |
| Not | `"TV ON"` rule rewrite; **B27**; SSAP `getPowerState` (**D**) |

### Locked (delivery record)

| Topic | Lock |
|---|---|
| **Latch** | After successful WanOS OFF, poll must not flip hub ON while SSAP stays open |
| **Clear** | SSAP ports close, or explicit WanOS ON/WOL |
| **Limit** | Instant On + remote ON while latched not detected until WanOS ON or ports close→reopen |

### G20 DoD

- [x] Commanded-OFF latch in `integrations/lg.py`
- [x] Product docs: `integration_lg.md`, `reference.md`, `integration-playbook.md`
- [x] Last DoD: audit `docs/**/*.md` + root README against shipped behavior (**2026-09-22**)
- [x] Operator close-out **2026-09-22**

---

## ✅ G21 — bugfix: HomeWizard P1 online/offline TimeoutError flaps — **Done 2026-09-22**

**Letter:** **G21**. **Pipeline:** Done. Size **mid**. **Close-out:** **2026-09-22** (operator lock + implement). Post-**G10**.

**Product reference:** [`docs/integration_homewizard.md`](../integration_homewizard.md) · [`docs/reference.md`](../reference.md).

### Operator request (verbatim, 2026-09-22)

> *(P1 `10.32.251.56` INFO flaps `offline (TimeoutError)` / `online` every few seconds; curl timings ~0.8–1.6s with 5s hard timeout)*
>
> proposal for fix: A+B+D
>
> Staleness window: 3×poll_secs (with poll_secs=60 both are 180)
> Hysteresis: 3 failures
> lock & implement

### Locked (delivery record)

| Topic | Lock |
|---|---|
| **A — Health** | No live HTTPS on health tick. Connected iff ≥1 token-backed host has last successful measurement within **`3 × poll_secs`**. Boot seeds last-OK so strikes do not fire before first poll window. |
| **B — Session** | One shared `ClientSession`, `TCPConnector(limit=1)`, per-host lock; measurement timeout **15 s**. |
| **D — Hysteresis** | Host INFO online→offline (or non-online status) only after **3 consecutive** poll failures; earlier misses DEBUG. On trip, clear that host’s last-OK so staleness health agrees. |

### Shipped summary

| Piece | Where |
|---|---|
| Bridge | `integrations/homewizard.py` — A+B+D |
| Health caller | `logic/health_monitor.py` — comment only (still calls `ping()`; ping is now staleness) |
| Product docs | `integration_homewizard.md`, `reference.md`, playbook row |

### G21 DoD

- [x] A+B+D in `integrations/homewizard.py`
- [x] Product docs match shipped health/session/hysteresis
- [x] Last DoD: audit `docs/**/*.md` + root README against shipped behavior (**2026-09-22**)
- [x] Operator lock values: stale **`3×poll_secs`**, hysteresis **3**

---

## ✅ G22 — bugfix: Onkyo power-ON must not force volume / SYNC... — **Done 2026-10-01**

**Letter:** **G22**. **Pipeline:** Done. Size **mid**. **Close-out:** **2026-10-01** (operator). Product: [`integration_onkyo.md`](../integration_onkyo.md).

### Operator request (verbatim, 2026-10-01)

> quite often, tje onkyo in living gets SYNC - find in logs those occurrances and find root cause

> find root cause & kickoff a fix - goal is to implement when ready
> don't force the volume when turning it on

> leave sonos as-is: no changes there
> implement

### Root cause (short)

Power ON deliberately nullled `volume` → Explorer **SYNC...**, then forced `MVLQSTN`. Living legacy delays stretched the window; TV ON hit it often. Wipe used `origin: system` (silent + `int(None)` re-entry).

### Shipped summary

| Piece | Where |
|---|---|
| Bridge | `integrations/onkyo.py` — ON sends PWR only; no volume-null; no post-ON `MVLQSTN`; skip MVL when volume is `None` |
| Explorer | `frontend/app.js` — `toggleSpeakerPower` keeps last volume |
| Engine | `logic/automation_rules.py` — volume-only Sets allowed (ghost-state bypass) |
| Blocky | `frontend/blocky.js` — Onkyo Set **ON/OFF** vs **volume** (separate); **Sonos unchanged** |
| Cache | `app.js?v=3.57`, `blocky.js?v=57` |
| Product doc | [`integration_onkyo.md`](../integration_onkyo.md) §3–4 |

**Locks:** L1–L5 + O1/B + O1b–O1d (Onkyo-only Blocky split; no rule special-cases; no migrator — operator edits Library by hand).

**Not archived:** parent [`phaseG-integrations.md`](phaseG-integrations.md) stays active (other G items open).

### G22 DoD

- [x] Power ON does not null volume / force SYNC... (bridge + Explorer)
- [x] Onkyo Blocky: separate power Set vs volume Set; Sonos unchanged; no rule special-cases
- [x] Engine accepts volume-only actions
- [x] No `int(None)` Onkyo command path on volume key
- [x] Product doc `integration_onkyo.md` matches shipped behaviour
- [x] Operator close **2026-10-01** (manual Library edits + smoke accepted)
- [x] Last DoD: audit `docs/**/*.md` + root README against shipped behavior (**2026-10-01**)

---

## ✅ G23 — Water-Link portal scout — **Done 2026-11-04**

**Letter:** **G23**. **Pipeline:** Done. Size **high**. **Pi smoke:** ✅ **2026-11-04**.  
**Product:** [`docs/integration_waterlink.md`](../integration_waterlink.md). WanOS bridge → **G24** ✅.

### Operator request (verbatim, 2026-11-04)

> … Scout failed to pull data: Could not retrieve meter telemetry: None …

> triage + kickoff - tell me how to check in browser

### Shipped summary

| Piece | Where |
|---|---|
| Scout | `helpers/waterlink_scout.py` — OIDC auth-code+PKCE S256 + SAP `#logOnForm` headless login → `GET /api/meters/{id}` |
| Config | `config.yaml` `waterlink:` (`meter_id`, `poll_interval_hours`, `idx`) |
| Secrets | `.env` `WATERLINK_USER` / `WATERLINK_PASSWORD` (`.env.example`) |
| Parse | Was thousands-comma (wrong). Corrected **2026-11-06**: Belgian decimal `"3,616"` → **3.616** m³ |

**Locks retained:** scout-only this ship; ROPC unsupported; HAR not committed.

### G23 DoD

- [x] Real access_token via auth-code+PKCE headless form; fail clearly otherwise
- [x] Prints cumulative m³ + `latestMeterReading` (Pi smoke **2841.0** m³ / `2026-11-02T00:00:00`)
- [x] Config YAML + `.env` secrets; no secrets committed
- [x] Last DoD: product [`integration_waterlink.md`](../integration_waterlink.md) + playbook row + pipeline Done (**2026-11-04**)
- [x] Operator close **2026-11-04** — bridge triaged as **G24**

---

## ✅ G24 — Water-Link WanOS bridge — **Done 2026-11-05**

**Letter:** **G24**. **Pipeline:** Done. Size **high**. **Pi smoke:** ✅ **2026-11-05** (operator).  
**Product (canonical):** [`docs/integration_waterlink.md`](../integration_waterlink.md).  
**Playbook:** [`docs/integration-playbook.md`](../integration-playbook.md).

### Operator request (verbatim, 2026-11-04)

> worked - can this be used to be incoroprate into wanos? run every 6 hours? (not yet though)

> close phase, triage a new phase for integration into wanos

### Kickoff (verbatim, 2026-11-05)

> using the water-link scout (working!) - kickoff G24 - use all buttons and steps for other integrations and use it for this one as well

> why do you refer to C18?
> 1: ok
> 2: health: if 2 conseq. fails,
> 3: why G13? no, jump ahead
> 4: full reload only

### Shipped summary

| Piece | Where |
|---|---|
| Bridge | `integrations/waterlink.py` — poll every `poll_interval_hours` → `WATERLINK_METRIC` → idx **82001** |
| Client | `integrations/waterlink_client.py` (shared with scout) |
| Admin / health | LIVE/DISABLED/OFFLINE; **2 consecutive** poll fails → offline / auto-kill |
| Entity | Frozen `sensor.fluid.waterlink.digital_meter`; Explorer/History display **m³** (`nl-BE`) |
| Reload | Full reload only (no G6 row) |

**Post-close follow-ups (2026-11-06, still G24):** Belgian decimal parse (`"3,616"` → **3.616** m³ ≈ 3616 L); fluid History month/year consumption bars (no day); auto-purge poisoned deltas when period ≫ face total. Product: [`integration_waterlink.md`](../integration_waterlink.md).

**Locks retained:** telemetry-only (no C18); jump ahead of G11–G13; does not replace pulse `11002`/`11003`.

### G24 DoD

- [x] Kickoff locks written (**2026-11-05**)
- [x] Bridge polls + ingests; Admin/health/reload/Explorer/history/logs per playbook
- [x] Pi smoke — **2026-11-05** (operator); unit/parse + History bars + scale-heal — **2026-11-06**
- [x] Last DoD: audit `docs/**/*.md` + root README — **2026-11-05** / refresh **2026-11-06**
- [x] Operator close **2026-11-05**; reconfirmed **2026-11-06**

---

## 📋 G25 — bugfix: HomeWizard cannot be re-enabled after auto-kill 🔜 TODO

**Letter:** **G25**. **Sequence** #49 (parallel — no Ops7 prereq). **Affinity:** Integrations (poll-health Admin switch). Size **mid**. **bugfix**. **Kickoff locked 2026-11-30.** **Code landed 2026-11-30** — not closed (no Pi smoke).

**Operator request (verbatim, 2026-11-30):**

> I had to manually turn on Zwave again - I can't turn on homewizard again

> add those 2 to the to-do list; triage this as bugfix and kickoff

> G25: same for water-link and all others which don't have this today

The other of “those 2” is **C46** (SHT11 banner).

### Locked 2026-11-30

In scope is every Admin integration whose health **cannot** go true again while the integration is off. Audit of the current switches:

| Integration | Health while disabled | Stuck after auto-kill? |
|---|---|---|
| HomeWizard | Polls stop. `ping()` is last successful measurement within 3 × poll interval. Enable does not wake the poll or re-seed last-OK, so HealthMonitor kills again in ~6 s. | **Yes** |
| Water-Link | Polls stop. `ping()` is fail-streak under hysteresis. After a kill the streak stays high, so the checkbox stays disabled. Enable already clears the streak and forces a poll. The click never happens. | **Yes** |
| Hue | SSE socket stays up. Ingest stops. `is_connected` follows the socket. 27 Nov: bridge “connected” while the integration was still off. | No |
| Epson, Sonos | TCP ping does not read the enable flag. Sonos was turned back on by hand 28 Nov 22:18. | No |
| Onkyo | While disabled, health is a TCP ping. | No |
| Z-Wave | Stick, web :8091, and MQTT heartbeat are checked while disabled. Turned back on by hand 28 Nov 22:18. | No |
| RFXCOM | USB watchdog remounts while disabled. The switch stays off only while the stick is absent. | No |
| LG | `is_connected` is set at bridge start and is not cleared by the enable flag. | No |
| OWM, LCD | Switch follows local MQTT, which is independent of those integrations. | No |

**In G25:** HomeWizard and Water-Link only. The others already become clickable when their transport is back.

**Switch vs label (superseded for HomeWizard the same day — see follow-up):** the checkbox is clickable when the bridge object is loaded, including while the badge still says **OFFLINE**. A good poll moves it to **LIVE**. A failed poll disables it again and says so. No new status word.

**HomeWizard enable (superseded):** wake one poll immediately and hold strikes until that poll returns. Keep **G21** (no HTTPS on the 2 s health tick) and **G14** (no automatic re-enable).

**Water-Link enable:** keep the existing streak clear and forced poll. Remove the checkbox gate that requires `waterlink_connected`.

### Follow-up locked 2026-11-30 (operator, then `implement`)

> for homewizard: add that "is-ready" check, disallow turning it back on if that check says that is not available - for water-link: add that tooltip

**HomeWizard:** while off, every `poll_secs` (default 60) do `GET /api/measurement` per meter and do not ingest. One HTTP 200 → **READY, DISABLED** and the switch can be turned on; that turn-on starts a real poll immediately. Otherwise, including no token, the badge stays **OFFLINE**, the switch stays disabled, and an enable event is rejected (`HomeWizard is offline`). The 2 s health tick still does no HTTPS. **G14** still does not auto-enable.

**Water-Link:** unchanged click-to-poll. Tooltip on the status text only when the badge is **OFFLINE** and the switch is off: "Last portal poll failed. Not rechecked until you turn this on (one login, up to 90 s)."

### Verified facts

* **28 Nov 20:57:** bell shows HomeWizard devices unreachable, then “unreachable after 3 retries. Integration disabled.” No later “HomeWizard Energy devices online” row. Z-Wave and Sonos recovered transport and were turned back on by hand at **22:18**. That manual path is **G14** (post-fault re-enable stays manual). Z-Wave behaving that way is not this bug.
* Admin HomeWizard checkbox is `:disabled="!state.system.homewizard_connected"` (`frontend/admin.html`).
* `homewizard_connected` is poll staleness: `ping()` is true only when a token-backed host has a successful `/api/measurement` within **3 × poll_secs** (default poll **60 s**). HealthMonitor does not open its own HTTPS socket (**G21**).
* The poll loop skips `_poll_once` while the integration is disabled (`integrations/homewizard.py`). After auto-kill, last-OK ages out, `ping()` stays false, the checkbox stays disabled.
* `handle_homewizard_toggled` would accept enable when the bridge object exists, and it sets `homewizard_connected = True`. The UI never sends that event while the box is disabled.
* `set_enabled(True)` does not re-seed `_last_ok_mono` and does not wake the poll. The loop sleeps up to `poll_secs` before the next measurement. HealthMonitor strikes every **2 s** and auto-kills again at **3** strikes while the integration is enabled. A forced enable would be killed again in about **6 s**, before a **60 s** poll returns.
* Water-Link `set_enabled` sets `_force_poll` and the enable handler clears `_fail_streak`. HomeWizard has neither. Water-Link `ping()` stays true while `fail_streak` is under hysteresis, including while disabled. After an auto-kill, streak is already at hysteresis, so that switch can stick disabled the same way. Not seen on 28 Nov.
* Boot path does re-arm: `homewizard_bridge.start()` seeds last-OK and `main.py` dispatches `HOMEWIZARD_TOGGLED` enabled. A process restart is the only current re-arm. If the meters are still dead it auto-kills again after 3 failed polls.
* Distinct from **G17** (map UI), **G21** (staleness health, already shipped — this bug is the hole that health model leaves after disable), **G18** (vent OFF “unmapped/empty”, different error).

**Out of scope:** Hue, Epson, Sonos, Onkyo, Z-Wave, RFXCOM, LG, OWM, LCD (switch already recovers). Changing **G21** steady-state health. **G17** device map. Meter pairing. GPIO / SHT11 (**C46**). **G26** cancelled.

**Open:** none.

**G25 DoD (stub):** HomeWizard, while off, rechecks each meter every `poll_secs` without ingest. The switch stays disabled until one answers; turning it on then ingests. An enable while the check is false is rejected. Water-Link stays clickable while **OFFLINE**, with the "not rechecked" tooltip when the switch is off; one poll decides **LIVE** or disable. Pi smoke both rows. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## ❌ G26 — Nightly re-enable — **Cancelled 2026-11-30**

**Letter:** **G26**. **Pipeline:** Done (cancelled). Not a bugfix. No code.

**Operator request (verbatim, 2026-11-30), then the drop:**

> 3rd todo: what is needed to do a retry every night for all not-manually disabled integrations at, lets say 1:30 AM - your advice - if done, this should be a badge (yellow if re-enabbe at midnight didn't succeeed and green if it does)

> G26: drop entirely

No 01:30 retry. No result badge. **G14** stays as shipped: after an auto-kill, re-enable is manual. The stuck switches that made a manual retry impossible are **G25**.

---

## ✅ G27 — Shelly Plug M Gen3 — **Done 2026-12-16**

**Letter:** **G27**. **Pipeline:** Done. Size **high** (original) + **mid** reopen. **Operator close 2026-12-16** (second close after reopen). Own ship — not bundled with **G9–G13**, **G17**, or **D3**.
**Product (canonical):** [`docs/integration_shelly.md`](../integration_shelly.md).
**Playbook:** [`docs/integration-playbook.md`](../integration-playbook.md) (idx **83000–83999**).
**History series:** [`docs/sensor_history.md`](../sensor_history.md) (dynamic meta / `83000–83999`).

### Operator request (verbatim) — kept for archive

**2026-12-16 (intake):**

> wanos: new integration: Shelly - for starters, I have two plug M gen 3 installed - what is needed for this new integration

**2026-12-16 (triage + kickoff):**

> wannes@wanos:~ $ curl -sS "http://10.32.251.47/rpc/Shelly.GetDeviceInfo"
> {"name":null,"id":"shellyplugmg3-083af2cc8de4","mac":"083AF2CC8DE4","slot":1,"model":"S3PL-30110EU","gen":3,"fw_id":"20261109-150320/2.2.0-g7968dca","ver":"2.2.0","app":"PlugMG3","auth_en":false,"auth_domain":null,"matter":true,"provision":"complete","enhanced_security":false}wannes@wanos:~ $
> wannes@wanos:~ $ curl -sS "http://10.32.251.47/rpc/Switch.GetStatus?id=0"
> {"id":0,"source":"init","tag":null, "output":true, "apower":0.0, "voltage":229.3, "freq":50.1, "current":0.000, "aenergy":{"total":157.927,"by_minute":[0.000,0.000,0.000],"minute_ts":1797403020}, "ret_aenergy":{"total":0.000,"by_minute":[0.000,0.000,0.000],"minute_ts":1797403020},"counts":{"on_time":43260,"on_time_rst_ts":0,"switch_on":1,"switch_on_rst_ts":0,"on_above_thr":0,"on_above_thr_rst_ts":0},"temperature":{"tC":46.5, "tF":115.7}}wannes@wanos:~ $no device password for now - additionaly, I want a page which scans the network and presents me with all plugs so I can choose which to include in wanos (like the zwave page) - also, in a page like "timers & types" - I want to be able to see all switch-type devices and wether they can be switches in device explorer or not (or are just read only) (this needs to be a new page I assume?) - triage into new phase and kickoff -- also, the current power (W) and total consumption (Wh or kWh) needs to be available + graph history - triage now and give me a scope ssummary

The “all switch-type devices / commandable vs read-only” sentence is **D3** ([`_archive/phaseD-typing.md`](_archive/phaseD-typing.md) § D3, Done), not this ship.

**Kickoff answers (verbatim, 2026-12-16):**

> 1: jump ahead
> 2: irrelevant - this will come from the scan-and-inclusion page you need to design
> 3: which is best: mDNS or subnet sweep? - all shelly switches
> 4: included plugs are by default switchable (explorer on/off) - if I turn the "read only" on in this new page, the output (status on/off, W and Wh, Voltage, freq etc) is readable, but wanos explorer cannot switch it
> 5: kWh in the UI
> 6: history: power consumption, so kWh - I also want voltage as a graph -- does this mean several idxs?
> 7: depends, lets answer Q6 first
> 8: ?? if it is switchable (not RO) then explorer can switch the device, yes
> 9: diff?
> 10: D subphase - triage differently than the shelly integration

**Kickoff answers (verbatim, 2026-12-16, continued):**

> 1: exclude gen1
> 2: idx table is ok - in the new Shell inclusion page, have all sensors available but selectable: user can select which sensors to include (eg for plug 1, I want relay & energy, for plug 2, I want relay, energy, power, voltage & freq) - also with friendlyname etc
> 3: ok - volt & freq is also available?
> 4: yes, but by default, force is not used - confirm
> 5: compare, give proposal
> 6: ok
> 7: D3: if device is set as RO, wanos cannot switch it, not manually via explorer, not in automations - if an automation rule exist causing it to switch: bypass that switch command - in this "RO" page: show only devices which can be switched in explorer
> to be sure: when a shelly is switched, either with the physicla button on the device or via the shelly app, wanos gets a msg for this? how?

**Kickoff answers (verbatim, 2026-12-16, close):**

> 1: ok
> 2: ok
> 3: in the RO page, if RO is turned ON it can be turned OFF here, this is the only exception
> 4: D3 after G27

**2026-12-16 (reopen — operator, post-ship screenshots):**

> after building G27: check screenshots - units are not correct in graphs
> for kWh, "today" is ok
> for W, "today" does not mean anything - give insight
> plus graphs for Amps, Voltage and Hertz are empty
> check all

> for power: use the same graphs as the other power graphs which already exist
> any other open items?

> 1: is this a question?
> 2: keep that P1 pattern for Shelly when displaying Watts
> 3: ???
> 4: reopen G27 and kickoff

### Shipped summary

| Piece | Where |
|---|---|
| Bridge | `integrations/shelly.py` — Gen2+ RPC, inbound `ws://<ip>/rpc`, 60 s `Shelly.GetStatus` |
| Include | `/shellyconfig.html` writes `config_shelly.auto.yaml` (live tree, **MirrorExclude**) |
| Idx | **83000–83999**, one per selected signal |
| Portal | be90 `wlw.nginx.gw.inc` exact locations `/shellyconfig.html` and `/shelly.js` |
| History meta | `logic/sensor_history_manager.py` — `_series_meta` for list / ingest / **summary** / **series** / host-gauge check (reopen **2026-12-16**) |

Contract, health, History patterns: [`integration_shelly.md`](../integration_shelly.md). Dynamic idxs: [`sensor_history.md`](../sensor_history.md).

**Reopen (2026-12-16):** Summary/series ignored Shelly `_dynamic_meta` → units showed as `l`, V/A/Hz charts empty. Fixed by routing those APIs through `_series_meta`. Power History stays on the **P1 pattern** (integrated kWh tiles + W charts).

**Not this ship (deferred — triage if wanted):** Shelly-app-style History (W line + live W insight tiles; energy **Wh/kWh bars** + period total). Empty energy day W-line until `kwh_step_wh` accrues is expected under the current energy template.

**Out of scope:** Gen1, Matter, Cloud, MQTT, LED UI, BLE, scripts, device password, `ret_aenergy`, **C42**, full **P1**, a **G6** row, the **D3** page.

### G27 DoD

- [x] Include page: Gen2+ channels, optional signals, friendly names, sticky idx
- [x] Energy kWh in the UI; Wh stored; voltage / frequency / current / temperature are gauge charts when selected
- [x] Inbound WebSocket; no automatic force; Admin enable; C18 on the relay; `[Shelly]` logs
- [x] Operator close **2026-12-16** (include page used on the live Pi; config file written)
- [x] Reopen: `get_summary` / `get_series` / `_is_host_gauge` use `_series_meta` — units + host charts
- [x] Last DoD (second close): product [`integration_shelly.md`](../integration_shelly.md) + [`sensor_history.md`](../sensor_history.md) + this phase + pipeline — **2026-12-16**

---

## G28 — Power bridge: W catalog + window samples (Homepower W4) ✅ Done

**Letter:** **G28**. **Done** 2026-12-18. Size **mid**.  
**Product:** [`docs/integration_power_bridge.md`](../integration_power_bridge.md)  
**Cross-repo:** WanOS **G28** ↔ Homepower **W4** (Done same day). Homepower detail: sibling clone `homepower_dashboard/docs/todo/phaseW-wanos.md` § **W4**.

### Operator request (verbatim, 2026-12-18)

> wanos G28 is ok - make sure cross-repo phase tags are present and that both are linked and will be coded in 1 run
> after full kickoff lock we are going to implement, so top of pipeline

Prior Homepower **W4** verbatim (2026-12-16) lives in Homepower `docs/todo/phaseW-wanos.md` § W4.

### Scope (this repo)

- Typed **instantaneous W** catalog on role `bridge` (not every entity; not admin `/api/history/{idx}`).
- Bridge GET of `(ts, W)` samples for a catalog `entity_id` in `[from, to]`.
- Keep existing W2 water/ambient allowlist rows.
- Product doc `docs/integration_power_bridge.md` on the implement run.
- **Out:** sauna state / W-budget cap write (Homepower **W3**); Homepower residual math / Standby page (Homepower **W4**).

### Kickoff alignment

Homepower **W4** kickoff locks 2026-12-18 (K1–K13) are the contract. **G28** implements the WanOS half of **K1** / **K4**. Residual median, flags, derived store, and `standby.php` stay Homepower.

**Shipped 2026-12-18:** `GET /api/bridge/power-meters` and `GET /api/bridge/power-meters/samples`. Homepower DS723 `-daily` pull `last_pull_ok=1` at 20:32:51. **B33 (2026-12-29):** catalog live W is immediate from `devices[]`; samples stay the History 10-sample average — [`integration_power_bridge.md`](../integration_power_bridge.md).

- [x] Last DoD: product [`integration_power_bridge.md`](../integration_power_bridge.md) + [`reference.md`](../reference.md) + this phase + pipeline — **2026-12-18**

---

## 📋 G29 — bugfix: removed HomeWizard sensor still listed in Explorer 🔜 TODO

**Letter:** **G29**. **Sequence** #9. **Affinity:** Integrations (include-page uncheck ↔ Explorer / soft-hide / History). Size **high**. **bugfix**. **Kickoff locked 2026-12-21.**

Not a reopen of Done **G17** / **G17b**. Distinct from **C11** (Control vs History list membership assess).

### Operator request (verbatim, 2026-12-21)

> I removed sensor "HW airco export_kwh" - still: it still shows up in explorer:

Screenshots in the same message:

1. Energy Socket include page — host `10.32.251.20`, `HWE-SKT · v1`. Field `total_power_export_kwh` is **unticked**; friendly name `HW airco export_kwh` still shown; IDX `81021` still shown. Ticked rows: `active_power_w` / `HW airco power` / `81000`; `total_power_import_kwh` / `HW airco energy` / `81023`; `wifi_strength` / `HW airco wifi_strength` / `81022`. Recheck **2026-12-21**: earlier kickoff note that this box was ticked was wrong.
2. Explorer Control — **Hidden devices** ON, search `power`. One visible row: `Hidden sensor.energy.homewizard.hw_airco_total_power_export_kwh` (operator Q9: spelling is `homewizard`). Footer text: `listing 5 devices`.

### Verified facts (kickoff, repo + screenshots)

* **G17** lock: untick keeps idx. Product: [`integration_homewizard.md`](../integration_homewizard.md) — idxs stick after untick. Untick is not specified there as “delete the Explorer row / hide-list entry”.
* Shelly product (parity candidate, **not** locked for G29): untick stops samples, keeps idx, drops the idx from tracking; SQLite rows stay. [`integration_shelly.md`](../integration_shelly.md).
* `rebuild_core_metadata()` births HomeWizard metadata only from `iter_included()` (`included: true`).
* Soft-hide: if a `deviceexplorer_hide` entity_id resolves and metadata is missing, rebuild writes placeholder name `Hidden {eid}` and keeps that idx in `yaml_idxs` so orphan eviction skips it. `resolve()` returns None when registry `status` is `removed`.
* Explorer Hidden toggle is an **exclusive** view: ON shows only hidden devices. A hidden included sensor is supposed to appear there under its friendly name, not under `Hidden {eid}`.
* Screenshot Explorer label is the placeholder form `Hidden {eid}`, not the friendly name `HW airco export_kwh`. That matches missing live metadata + a still-resolvable hide-list id. **[Likely]** — live Pi YAML / registry not inspected this turn.
* Include screenshot recheck **2026-12-21**: `total_power_export_kwh` is **unticked**. Name `HW airco export_kwh` and IDX `81021` remain on that row. Matches operator: uncheck = not included; **G17** sticky idx.
* Repo birth prefix is `sensor.energy.homewizard`. Operator **2026-12-21** Q9: **`homewizard`**.
* Search `power` matching a row whose visible name has no `power` is **unverified** (entity_id / field slug may be in the search haystack).
* Clone `automations.auto.yaml` hide list has other `sensor.*.homewizard.*` / Shelly rows. It does **not** list `hw_airco_*`. Live Pi hide list was not inspected. Operator Q3: this sensor **was** hidden before the uncheck.
* Existing History helper `purge_idx_consumption()` zeros consumption buckets. It is not a full series delete. No uncheck History modal exists today.
* Shelly product today: untick drops tracking and **keeps** SQLite rows. Operator now wants History removed on confirmed uncheck (see later answers).
* Include UIs with a per-row tick: HomeWizard (`included`), Shelly (`included`), Z-Wave (**Add** / `selected` on `/zwaveconfig.html`). Z-Wave Add also maps switches, shutters, motion, temp/hum, power — not sensors only. Z-Wave untick currently shows IDX `--`.
* Clone `config.yaml` `history.tracked_entities` lists P1/PV/Water-Link ids. Whether live Pi lists `hw_airco_*` was not inspected.

### Kickoff answers (verbatim, 2026-12-21)

> 1: removed means: was included, I clicked OFF that checkbox: not included any more
> 2: yes
> 3 yes
> 4 yes: not included any more means I don't want it any more
> 5 yes
> 6 if there is history when un-checking an included sensor: add modal asking wether to remove or keep history (default: remove)
> 7 yes: reset all to default
> 8 all sensors
> 9 homewizard

### Kickoff answers (verbatim, 2026-12-21, re-assess)

> 1 total_power_export_kwh was NOT ticked: recheck that screenshot
> change: when de-selecting an included sensor which has history: show modal: "history will be removed, and show the first entry in DB for that sensor) then "OK" or cancel: cancel will keep the sensor checked
> 6: homewizard, shelly, zwave - all that have a page where sensors can be included
> 7: remove everywhere
> 8: all that can be included via UI
> 10: if used in automation (blockly): don't allow to de-select: show modal that the sensor must be manually removed forst
> re-assess

### Kickoff answers (verbatim, 2026-12-21, lock pass)

> 1: checkbox clic
> 2 yes
> 3 yes
> 4 oldest, show timestamp, not value
> 5 yes
> 6 yes
> 7 remove all
> 8 individual sensors
> 9 since everything is removed: remove idx too, start on new
> 10 dashboard events? what other config refs - give proposal for modal text
> 11 yes

### Kickoff answers (verbatim, 2026-12-21, close gaps)

> 1 ok
> 2 yes
> 3 clear
> 4 new - there is no old id that is kept
> 5 ok
> 6 ok, list all rules where the sensor is used
> 7 yes
> 8 yes

### Kickoff answers (verbatim, 2026-12-21, save timing)

> 1 on save
> 2 yes, restore: actual delete happens on save

### Kickoff answers (verbatim, 2026-12-21, lock review)

> 2: why exclude Switches, shutters, and Shelly relay ? all sensors that can be included via those pages are in scope
> 3: hardware_links.power_meters: that is the link with homepower? yes, block it if is used there, else: allow remove
> 7: only for homewizard devices obviously

### Kickoff answers (verbatim, 2026-12-21, scope + Homepower)

> 1: all devices which are includable on those pages are in scope
> 2: where is hardware_links.power_meters used? elaborate
> 3: where is the link with homepower: if it is used: block removal
> 4 ok

### Kickoff answers (verbatim, 2026-12-21, links)

> 1 triage an item to check if that link (PC -> pc_power force 0W) is still needed, it should not in the ideal world - 2 for now: keep it and block removal
> homepower link: block all sensors which are allowed to be pulled by homepower for now
> 4 yes

### Kickoff answers (verbatim, 2026-12-21, lock)

> triage as G31: see how we can merge Homepower wanos_sensor_mappings and Homepower wanos_power_mappings
> open 1: yes 
> 2: ok

### Kickoff answers (verbatim, 2026-12-21, remaining-open proposals)

> all ok

The **change** line supersedes the earlier keep-or-remove History choice. Confirmed uncheck removes History. Cancel leaves the sensor included.

**Q9 / close-gap 1+4:** drop idx and `entity_id` on confirmed remove. Re-tick starts a new idx and a new `entity_id`. This replaces earlier sticky-idx yes and shipped **G17** / Shelly “untick keeps idx”.

**Save timing:** checkbox **OK** only stages the uncheck. History, idx, `entity_id`, hide, `tracked_entities`, and name clear happen on **Save**. Re-tick before Save restores the staged row, including History.

Kickoff locked **2026-12-21**. Remaining-open proposals accepted **2026-12-21** (`all ok`).

### Proposed reading of those answers (not locked)

| # | Answer | Reading |
|---|---|---|
| 1 | Untick include checkbox | Remove = not included. Screenshot recheck: `total_power_export_kwh` is unticked; name + `81021` still on the row. |
| 2 | Save + reload finished | Ghost row is post-reload. |
| 3 | Was hidden | Hide-list leftover is in scope. |
| 4 | Gone even with Hidden devices ON | Unincluded sensor must not appear in Explorer. |
| 5 | Idx | Drop idx on confirmed remove. Re-tick allocates a new idx. |
| 6a | History modal | Checkbox click. Only if that sensor has History. Oldest timestamp, no value. **OK** stages the uncheck. **Cancel** keeps checked. No History: skip modal. Keep-History option withdrawn. Gauges included. Actual delete on **Save**. Re-tick before Save restores. |
| 6b / 8 | Scope | HomeWizard, Shelly, Z-Wave **individual sensors**, including Z-Wave motion. |
| 7 | Remove all | Drop the id from every store that still points at it, including History list. Clear include-row friendly name. |
| 9 | `homewizard` | Entity prefix stays `sensor.*.homewizard.*`. |
| 10 | Blockly guard | Refuse uncheck if any automation rule still uses the sensor, including disabled rules. List **all** rule names. |
| 11 | History list | Unincluded sensor leaves Explorer History. |
| 12 | Identity | Re-tick gets a new `entity_id`. No old id is kept. |
| 13 | Q10 proposal | Accepted: ignore dashboard events; block on rules + `hardware_links.power_meters`; auto-remove hide / `tracked_entities` / History; G28 catalog drops with the sensor. |
| 14 | Modal texts | Accepted, with the multi-rule list amendment. |

### Q10 — dashboard events and other config refs

**Dashboard events** are `events:` catalog rows with `show_on_dashboard`. Explorer buttons come from those UUIDs. They do **not** store sensor `entity_id`s. A sensor uncheck cannot orphan a dashboard event.

**Automation rules** do store sensor ids. Clone examples: `sensor.temp_hum.badk_1e`, `sensor.generic.garage_motion`, `sensor.generic.sauna_status`. This is the Blockly guard.

**Other structured `entity_id` refs** (Admin Debug / `entity_registry_check.py`):

| Store | Sensor-relevant? | Proposal |
|---|---|---|
| `automations:` rules | Yes | **Block** uncheck. Operator edits the rule first. |
| `deviceexplorer_hide` | Yes | **Remove** the id. Do not block. |
| `history.tracked_entities` | Yes | **Remove** the id. Do not block. |
| `hardware_links.power_meters` | Yes — maps an actuator to a power sensor (`zwave.pc` → `sensor.power.pc_power` in clone `config.yaml`) | **Block** uncheck if this sensor is a map value. Same class as a live dependency. |
| `device_switch_readonly` / `auto_off_devices` / `device_product_types` / `blinds.travel_times` | Switch / shutter / light | Out of G29 sensor scope. |
| Power bridge `/api/bridge/sensors` allowlist | W2 water/ambient ids | Not HomeWizard/Shelly/Z-Wave include sensors. |
| G28 `/api/bridge/power-meters` | Live catalog of included W meters | Drop with the sensor. Homepower mappings that stored that `entity_id` are outside WanOS. |
| Explorer favorites | Browser `localStorage` | Best-effort on this browser only. |
| Include-page friendly name | Still shown after untick on the screenshot | **Clear** on confirmed remove (close-gap 3). |

### Proposed modal text (not locked)

History, on checkbox click, only if History exists:

```text
History for HW airco export_kwh will be removed.
Oldest entry: 2026-12-17 14:03:11
OK removes the sensor and its history. Cancel keeps the sensor included.
```

Buttons: **OK** · **Cancel**

Automation block:

```text
Cannot remove HW airco export_kwh.
It is still used in automation: Badk 1e ventilatie
Remove it from that rule first.
```

Buttons: **OK** (sensor stays checked)

List **all** automation rule names that use the sensor. If `hardware_links.power_meters` also blocks, add:

```text
It is still linked as a power meter for: zwave.pc
Remove that link first.
```

Check order on click: automation / power-meter block first, then History modal, then uncheck.

### Locked 2026-12-21

| # | Lock |
|---|---|
| 1 | Bug: after untick + Save + reload, unincluded device must leave Explorer, including Hidden devices ON. |
| 2 | Scope: every device includable on the HomeWizard, Shelly, and Z-Wave pages. Includes Z-Wave switches / shutters / motion and Shelly relay. |
| 3 | Checkbox click: block and list **all** automation rule names (including disabled). Also block if the device is a key or value in `hardware_links.power_meters` (**G30** may later retire that link). Also block every included **G28** W meter Homepower is allowed to pull (`sensor.power.shelly.*` / `sensor.power.homewizard.*` / `sensor.power.<slug>`), even if Homepower has not mapped it. Dashboard events ignored. |
| 4 | Else if History exists: modal with oldest timestamp, no value. **OK** stages uncheck. **Cancel** keeps checked. No History: skip modal. Same for actuator event history. |
| 5 | **Save** does the real remove: drop idx + `entity_id`, clear friendly name, delete History, remove hide / `tracked_entities` / History list. Re-tick before Save restores. G28 W meters cannot reach this step while the Homepower pull block stands. |
| 6 | Re-tick after a saved remove: new idx and new `entity_id`. Replaces **G17** / Shelly sticky-idx on untick. |
| 7 | HomeWizard ids keep prefix `homewizard`. Shelly / Z-Wave prefixes unchanged. |
| 8 | History modal + automation / power-link / Homepower block texts as accepted above. List every rule name. |
| 9 | Existing ghost: boot and full `CONFIG_RELOAD` repair already-unincluded include-page devices. Drop Explorer / hide / `tracked_entities` leftovers. If that idx still has History, delete it in the same repair. No second Save and no modal for this one-shot repair. |
| 10 | On Save, also drop the `entity_id` from `device_switch_readonly`, `auto_off_devices`, `device_product_types`, and `blinds.travel_times`. Current browser removes Explorer favorites. Other browsers ignore a missing favorite id. These stores do not block. |
| 11 | Several blocks: one modal listing every reason. No History modal until every block is cleared. |
| 12 | Idx after drop: HomeWizard lowest free `81000–81999`; Shelly lowest free `83000–83999`; Z-Wave next free in that row’s type band. A freed number may be reused. `entity_id` is always new. Untick must not renumber other Z-Wave rows. |
| 13 | Old registry row stays `status: removed`. Re-tick must not reactivate it. Slug collision with a removed id mints a distinct new `entity_id`. |
| 14 | Z-Wave comment clears on Save, same as the friendly name. |
| 15 | Locked modal texts are the staged-Save History text and the G28 block text in the proposals section below. |

### `hardware_links.power_meters` — where it is used

This is a **WanOS-only** actuator→meter link. It is not Homepower.

| Place | Role |
|---|---|
| `config.yaml` `hardware_links.power_meters` | SoT. Clone: `zwave.pc` → `sensor.power.pc_power`; `zwave.pc_monitors` → `sensor.power.pc_monitors_power`. Comment: when the actuator turns OFF, flush that meter to `0.0 W`. |
| `core/config.py` `HardwareLinksConfig` | Loads the map. Keys and values are `entity_id`s. |
| `core/state_manager.py` | On `HUB_STATE_CHANGED` OFF, if the switch `entity_id` is a map key, resolve the meter id and dispatch `POWER_UPDATED` `0.0 W`. |
| `core/entity_registry_check.py` | Admin Debug requires both key and value ids to resolve. |
| G6 scoped reload row `config_yaml` | Re-reads `hardware_links` with other `config.yaml` runtime blocks. |

Clone meters `sensor.power.pc_power` (`74001`) and `sensor.power.pc_monitors_power` (`74003`) are Z-Wave power rows, so they are includable on the Z-Wave page and now in G29 scope.

No Admin UI edits this map. No frontend reads it.

### Homepower link — where it lives

Homepower **pulls** WanOS. WanOS does not store Homepower mappings.

| Side | Store / API | What “used” means |
|---|---|---|
| WanOS | `GET /api/bridge/sensors` | Fixed allowlist: Water-Link, cold/hot water, outside temp. Not HomeWizard / Shelly / Z-Wave include rows. |
| WanOS | `GET /api/bridge/power-meters` (**G28**) | Live catalog of included W meters (`sensor.power.shelly.*`, `sensor.power.homewizard.*`, `sensor.power.<slug>`). Availability is not the same as Homepower having mapped the meter. |
| Homepower | `wanos_sensor_mappings` | W2: operator-mapped allowlisted `entity_id`s. |
| Homepower | `wanos_power_mappings` | W4: operator-mapped G28 `entity_id`, plus `show_dashboard` / `use_standby` / `phase`. |

WanOS has no API today that reads `wanos_sensor_mappings` or `wanos_power_mappings`. A block-if-Homepower-uses-it rule needs a new check path, or the operator must remove the Homepower mapping first.

### Locked remaining-open proposals (2026-12-21, `all ok`)

| # | Topic | Proposal |
|---|---|---|
| 1 | Existing ghost | On boot and full `CONFIG_RELOAD`, repair any include-page device that is already not included: drop Explorer / hide / `tracked_entities` leftovers. If that idx still has History, delete it in the same repair. The operator already removed the device; no second Save and no modal for this one-shot repair. |
| 2 | Remove-all stores | On Save, also drop the `entity_id` from `device_switch_readonly`, `auto_off_devices`, `device_product_types`, and `blinds.travel_times`. Current browser removes it from Explorer favorites `localStorage`. Other browsers ignore a missing favorite id. Do not block on these stores. |
| 3 | G28 block text | See modal texts below. |
| 4 | History modal text | Rewrite so OK stages and Save deletes. See below. |
| 5 | Several blocks | One block modal listing every reason. No History modal until every block is cleared. |
| 6 | Idx after drop | HomeWizard: lowest free in `81000–81999`. Shelly: lowest free in `83000–83999`. Z-Wave: next free in that row’s type band (`71–72x` / `73x` / `74x` / `75x` / `76x`). A freed number may be reused. `entity_id` is always new. Untick must not renumber other Z-Wave rows. |
| 7 | Old registry row | Keep `status: removed`. Re-tick must not reactivate that row. If the new slug equals a removed id, mint a distinct new `entity_id`. |
| 8 | Z-Wave comment | Clear on Save, same as the friendly name. |

History modal:

```text
History for HW airco export_kwh will be removed when you Save.
Oldest entry: 2026-12-17 14:03:11
OK stages removal. Cancel keeps the device included.
```

G28 block:

```text
Cannot remove HW airco power.
Homepower is allowed to pull this power meter.
```

Buttons: **OK** (device stays checked). If several blocks apply, list every reason in that one modal.

### Out of scope (G29)

* Retiring `hardware_links.power_meters` → **G30**
* Merging Homepower `wanos_sensor_mappings` and `wanos_power_mappings` → **G31**
* Homepower reading WanOS mapping tables (WanOS still has no such API)

**G29 DoD:** Untick + Save on HomeWizard / Shelly / Z-Wave include pages removes the device from Explorer Control and History, including Hidden devices ON. Blocks fire on checkbox click for automation rules, `hardware_links.power_meters`, and included G28 W meters; several reasons share one modal. History / actuator-event modal stages the uncheck; Save deletes History, idx, `entity_id`, friendly name, Z-Wave comment, hide, `tracked_entities`, RO, auto-off, product types, shutter travel times, and this browser’s favorites. Re-tick before Save restores. Re-tick after Save gets a free idx in the right band and a new `entity_id`; old registry row stays `removed`. Boot / full reload repairs an already-unincluded leftover, including leftover History. Pi smoke. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## 📋 G30 — assess: PC → pc_power force 0 W link 🔜 TODO

**Letter:** **G30**. **Sequence** #10. **Affinity:** Integrations (Z-Wave PC plugs + linked power meters). Size **low**. **assess**. Not a bugfix. **Not kickoff.**

**Depends on:** none. **G29** keeps this link and blocks include-page removal of linked devices until this assess decides otherwise.

### Operator request (verbatim, 2026-12-21)

> 1 triage an item to check if that link (PC -> pc_power force 0W) is still needed, it should not in the ideal world - 2 for now: keep it and block removal

### Scope (triage only — not designed)

Assess whether `config.yaml` `hardware_links.power_meters` (`zwave.pc` → `sensor.power.pc_power`, `zwave.pc_monitors` → `sensor.power.pc_monitors_power`) and the `state_manager` OFF → `0.0 W` flush are still needed. Operator: ideal world should not need it. No code in this triage.

**G30 DoD (stub):** written assessment: keep / retire / replace, and what G29 should do with the block after that. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## 📋 G31 — assess: merge Homepower WanOS mapping tables 🔜 TODO

**Letter:** **G31**. **Sequence** #11. **Affinity:** Integrations (Homepower ↔ WanOS Power bridge). Size **mid**. **assess**. Not a bugfix. **Not kickoff.**

**Cross-repo:** tables live in Homepower `meter_history.db`. This triage is WanOS `docs/todo` only. Homepower pipeline was not edited this turn.

### Operator request (verbatim, 2026-12-21)

> triage as G31: see how we can merge Homepower wanos_sensor_mappings and Homepower wanos_power_mappings

### Scope (triage only — not designed)

Assess how Homepower `wanos_sensor_mappings` (W2 allowlisted sensors) and `wanos_power_mappings` (W4 / G28 power meters) can be merged. No code in this triage.

**G31 DoD (stub):** written assessment of merge options, store, and whether G29’s Homepower pull-block should change after that. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

